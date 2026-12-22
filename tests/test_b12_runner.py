"""Every integration stage must actually provision its owned PostgreSQL."""
from pathlib import Path
import pytest
from scripts.check_b12 import stage_command,DATABASE_STAGES

@pytest.mark.parametrize('name',sorted(DATABASE_STAGES))
def test_integration_stage_uses_real_database_runner(name):
    command=stage_command(['python'],name,['-q'],Path('private'))
    assert command[1]=='scripts/check_core021.py'
    assert command[command.index('--log-dir')+1]==str(Path('private')/(name+'-db'))
    assert command[command.index('--')+1:]==['-q']

def test_unit_stage_uses_pytest_without_database():
    assert stage_command(['python'],'unit',['-q'],Path('private'))==['python','-m','pytest','-q']

def test_unknown_stage_rejected():
    with pytest.raises(ValueError):stage_command(['python'],'new_unclassified_stage',[],Path('private'))


def test_entrypoint_uses_own_checkout_with_competing_pythonpath(tmp_path):
    import os,subprocess,sys
    fake=tmp_path/'eng01';fake.mkdir()
    (fake/'__init__.py').write_text("raise RuntimeError('OTHER_CHECKOUT_IMPORTED')")
    root=Path(__file__).resolve().parents[1]
    result=subprocess.run([sys.executable,str(root/'scripts/check_b12.py'),'--help'],cwd=tmp_path,
        env={**os.environ,'PYTHONPATH':str(tmp_path)},capture_output=True,text=True,timeout=20)
    assert result.returncode==0,result.stderr
    assert '--output' in result.stdout
