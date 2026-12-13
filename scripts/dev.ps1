param(
    [Parameter(Position=0)]
    [ValidateSet('setup','up','down','status','check','db-up','migrate')]
    [string]$Action = 'status',
    [switch]$SkipDatabase,
    [switch]$DatabaseTests,
    [string]$PythonExecutable = ''
)
$ErrorActionPreference = 'Stop'
$projectRoot = [System.IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..'))
$pythonPath = Join-Path $projectRoot '.venv\Scripts\python.exe'
$frontendRoot = Join-Path $projectRoot 'frontend'
$localRoot = Join-Path $projectRoot 'reports\local'
$statePath = Join-Path $localRoot 'service-pids.json'
$dockerClientRoot = Join-Path $localRoot 'docker-client'
$dockerEndpoint = 'npipe:////./pipe/dockerDesktopLinuxEngine'

function Assert-NativeExit([string]$Message) {
    if ($LASTEXITCODE -ne 0) { throw $Message }
}

function Invoke-Compose([string[]]$ComposeArguments) {
    New-Item -ItemType Directory -Path $dockerClientRoot -Force | Out-Null
    if (-not (Test-Path -LiteralPath (Join-Path $dockerClientRoot 'config.json'))) {
        [System.IO.File]::WriteAllText((Join-Path $dockerClientRoot 'config.json'), '{"auths":{}}')
    }
    & docker --config $dockerClientRoot --host $dockerEndpoint compose --project-directory $projectRoot --env-file (Join-Path $projectRoot '.env.db-admin') -f (Join-Path $projectRoot 'compose.yaml') @ComposeArguments
    Assert-NativeExit 'Docker Compose failed. Start Docker Desktop and check its Linux engine.'
}

function Start-Database {
    & $pythonPath (Join-Path $PSScriptRoot 'init_env.py')
    Assert-NativeExit 'Credential preparation failed.'
    & docker --host $dockerEndpoint info --format '{{.ServerVersion}}' 2>$null | Out-Null
    if ($LASTEXITCODE -ne 0) { throw 'Docker engine is unavailable. Open Docker Desktop first, then retry db-up. No existing PostgreSQL service is modified.' }
    Invoke-Compose @('up','-d','--wait','--wait-timeout','90','postgres')
}

function Invoke-Migrations {
    & $pythonPath (Join-Path $PSScriptRoot 'init_env.py')
    Assert-NativeExit 'Credential preparation failed.'
    & $pythonPath (Join-Path $PSScriptRoot 'provision_db.py')
    Assert-NativeExit 'Local database provisioning failed.'
    & $pythonPath -m alembic -c (Join-Path $projectRoot 'alembic.ini') upgrade head
    Assert-NativeExit 'Migration failed; existing data/volumes were preserved.'
}

function Read-State {
    if (Test-Path -LiteralPath $statePath) { return Get-Content -LiteralPath $statePath -Raw | ConvertFrom-Json }
    return [PSCustomObject]@{api=$null;web=$null;retention=$null}
}

function Test-ManagedProcess($Entry, [string]$Marker) {
    if ($null -eq $Entry) { return $false }
    $process = Get-CimInstance Win32_Process -Filter ('ProcessId=' + [int]$Entry.pid) -ErrorAction SilentlyContinue
    if ($null -eq $process) { return $false }
    return ($process.CommandLine -like ('*' + $projectRoot + '*')) -and ($process.CommandLine -like ('*' + $Marker + '*')) -and ([string]$process.CreationDate.ToUniversalTime().ToString('o') -eq [string]$Entry.created_utc)
}

function Start-Managed([string]$Name, [string]$Executable, [string[]]$Arguments, [string]$WorkDir, [string]$Marker, [int]$Port, $Existing) {
    if (Test-ManagedProcess $Existing $Marker) { return $Existing }
    $listener = $null
    if ($Port -gt 0) { $listener = Get-NetTCPConnection -State Listen -LocalPort $Port -ErrorAction SilentlyContinue }
    if ($listener) { throw ('Port ' + $Port + ' is already in use; no unrelated process will be stopped.') }
    $process = Start-Process -FilePath $Executable -ArgumentList $Arguments -WorkingDirectory $WorkDir -WindowStyle Hidden -PassThru -RedirectStandardOutput (Join-Path $localRoot ($Name + '.stdout.log')) -RedirectStandardError (Join-Path $localRoot ($Name + '.stderr.log'))
    Start-Sleep -Milliseconds 700
    if ($process.HasExited) { throw ($Name + ' exited. See reports/local/' + $Name + '.stderr.log') }
    $live = Get-CimInstance Win32_Process -Filter ('ProcessId=' + $process.Id)
    return [PSCustomObject]@{pid=$process.Id;created_utc=$live.CreationDate.ToUniversalTime().ToString('o')}
}

Push-Location $projectRoot
try {
    if ($Action -eq 'setup') {
        if (-not (Test-Path -LiteralPath $pythonPath)) {
            if ($PythonExecutable) { & $PythonExecutable -m venv (Join-Path $projectRoot '.venv') }
            else { & py -3.12 -m venv (Join-Path $projectRoot '.venv') }
            Assert-NativeExit 'Python 3.12 is required. Pass -PythonExecutable with its full path.'
        }
        & $pythonPath -m pip install -r (Join-Path $projectRoot 'requirements.lock.txt') --disable-pip-version-check
        Assert-NativeExit 'Python dependency installation failed.'
        & $pythonPath -m pip install --no-deps --no-build-isolation -e $projectRoot --disable-pip-version-check
        Assert-NativeExit 'Editable package installation failed.'
        & $pythonPath (Join-Path $PSScriptRoot 'init_env.py')
        Assert-NativeExit 'Local configuration initialization failed.'
        Push-Location $frontendRoot
        try { & npm.cmd ci --no-fund --no-audit; Assert-NativeExit 'Frontend dependency installation failed.' }
        finally { Pop-Location }
        Write-Output 'Setup complete. Use db-up/migrate, then up; Docker engine must be running.'
    }
    elseif ($Action -eq 'db-up') { Start-Database }
    elseif ($Action -eq 'migrate') { Invoke-Migrations }
    elseif ($Action -eq 'up') {
        if (-not $SkipDatabase) { Start-Database; Invoke-Migrations }
        New-Item -ItemType Directory -Path $localRoot -Force | Out-Null
        $state = Read-State
        if (-not $state.PSObject.Properties['retention']) { $state | Add-Member -NotePropertyName retention -NotePropertyValue $null }
        try {
            $state.api = Start-Managed 'api' $pythonPath @('-m','uvicorn','eng01.api:app','--app-dir',('"' + (Join-Path $projectRoot 'src') + '"'),'--host','127.0.0.1','--port','8001','--no-access-log') $projectRoot 'eng01.api:app' 8001 $state.api
            $state | ConvertTo-Json -Depth 3 | Set-Content -LiteralPath $statePath -Encoding UTF8
            $vitePath = Join-Path $frontendRoot 'node_modules\vite\bin\vite.js'
            $state.web = Start-Managed 'web' (Get-Command node.exe).Source @(('"' + $vitePath + '"'),'--host','127.0.0.1','--port','5173','--strictPort') $frontendRoot 'vite' 5173 $state.web
            if (-not $SkipDatabase) { $state.retention = Start-Managed 'retention' $pythonPath @('-m','eng01.infrastructure.retention','--interval','5') $projectRoot 'eng01.infrastructure.retention' 0 $state.retention }
        }
        finally { $state | ConvertTo-Json -Depth 3 | Set-Content -LiteralPath $statePath -Encoding UTF8 }
        Write-Output 'Workbench: http://127.0.0.1:5173'
        Write-Output 'API docs: http://127.0.0.1:8001/docs'
    }
    elseif ($Action -eq 'down') {
        $state = Read-State
        if (-not $state.PSObject.Properties['retention']) { $state | Add-Member -NotePropertyName retention -NotePropertyValue $null }
        foreach ($item in @(@('api','eng01.api:app'),@('web','vite'),@('retention','eng01.infrastructure.retention'))) {
            $entry = $state.($item[0])
            if (Test-ManagedProcess $entry $item[1]) { Stop-Process -Id ([int]$entry.pid) }
            $state.($item[0]) = $null
        }
        if (Test-Path -LiteralPath $localRoot) { $state | ConvertTo-Json -Depth 3 | Set-Content -LiteralPath $statePath -Encoding UTF8 }
        if (-not $SkipDatabase) { Invoke-Compose @('stop','postgres') }
        Write-Output 'Project services stopped. Database volume preserved.'
    }
    elseif ($Action -eq 'check') {
        & $pythonPath -m eng01.architecture_check; Assert-NativeExit 'Architecture boundary check failed.'
        & $pythonPath -m pip check; Assert-NativeExit 'Python dependency conflict.'
        $previousDatabaseTests = $env:ENG01_TEST_DATABASE
        try {
            if ($DatabaseTests) { $env:ENG01_TEST_DATABASE = '1' }
            & $pythonPath -m pytest -q; Assert-NativeExit 'Backend tests failed.'
        }
        finally {
            if ($null -eq $previousDatabaseTests) { Remove-Item Env:\ENG01_TEST_DATABASE -ErrorAction SilentlyContinue }
            else { $env:ENG01_TEST_DATABASE = $previousDatabaseTests }
        }
        & $pythonPath -m eng01.export_contracts; Assert-NativeExit 'Contract export failed.'
        Push-Location $frontendRoot
        try { & npm.cmd run build; Assert-NativeExit 'Frontend typecheck/build failed.' }
        finally { Pop-Location }
        & $pythonPath -m eng01.doctor
    }
    else {
        $state = Read-State
        Write-Output ('API running: ' + (Test-ManagedProcess $state.api 'eng01.api:app'))
        Write-Output ('Web running: ' + (Test-ManagedProcess $state.web 'vite'))
        Write-Output ('Retention running: ' + (Test-ManagedProcess $state.retention 'eng01.infrastructure.retention'))
        & $pythonPath -m eng01.doctor
    }
}
finally { Pop-Location }
