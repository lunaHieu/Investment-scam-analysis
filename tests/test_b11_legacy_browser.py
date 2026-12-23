"""Retain the four existing mocked-wire UI regressions against archived frontend source."""
import os
from pathlib import Path
import shutil
import socket
import subprocess
import time
import urllib.request
from uuid import uuid4
import pytest
from scripts.check_b11 import environment

pytestmark=[pytest.mark.integration,pytest.mark.skipif(not os.getenv('ENG01_CORE_TEST_RUNTIME_URL'),reason='B11 prepared local browser runner')]


@pytest.mark.parametrize('suite',['agent','history','assessment','core'])
def test_legacy_browser(suite):
    root=Path.cwd();node=shutil.which('node');assert node
    output=root/'reports/local/b11-legacy'/uuid4().hex;output.mkdir(parents=True)
    with socket.socket() as sock:sock.bind(('127.0.0.1',0));port=sock.getsockname()[1]
    env=environment();env.update(ENG01_WORKBENCH_URL=f'http://127.0.0.1:{port}/',
        ENG01_BROWSER_ARTIFACTS=str(output),ENG01_VITE_CACHE=str(output/'vite-cache'))
    with (output/'vite.log').open('w',encoding='utf8') as log:
        server=subprocess.Popen([node,'node_modules/vite/bin/vite.js','--host','127.0.0.1','--port',str(port),'--strictPort','--configLoader','native'],cwd=root/'frontend',env=env,stdout=log,stderr=log)
        try:
            for _ in range(100):
                try:
                    with urllib.request.urlopen(env['ENG01_WORKBENCH_URL'],timeout=.3):break
                except OSError:
                    assert server.poll() is None,'Vite failed; inspect private local log'
                    time.sleep(.05)
            else:raise AssertionError('Vite did not become ready')
            run=subprocess.run([node,f'tests/{suite}-browser.mjs'],cwd=root/'frontend',env=env,capture_output=True,text=True,encoding='utf8',timeout=100)
            (output/'browser.log').write_text(run.stdout+run.stderr,encoding='utf8')
            assert run.returncode==0,run.stdout+run.stderr
        finally:server.terminate();server.wait(timeout=10)
