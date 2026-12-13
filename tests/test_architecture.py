import subprocess
import sys
from pathlib import Path

import pytest

from eng01.architecture_check import check_project, check_source, check_frontend_import, load_rules, validate_rule_graph

ROOT = Path(__file__).parents[1]
RULES = load_rules(ROOT)


def test_actual_project_obeys_boundaries():
    assert check_project(ROOT) == []


@pytest.mark.parametrize("source,target", [
    ("eng01.interfaces.http.app", "eng01.infrastructure.postgres"),
    ("eng01.domain.decision", "fastapi"),
    ("eng01.domain.decision", "sqlalchemy"),
    ("eng01.application.services", "eng01.mlops"),
    ("eng01.infrastructure.postgres", "eng01.mlops"),
    ("eng01.mlops.acquisition", "eng01.api"),
    ("eng01.agent", "eng01.infrastructure.postgres"),
    ("eng01.knowledge", "httpx"),
    ("eng01.interfaces.http.app", "eng01.application.services"),
    ("eng01.domain.decision", "urllib.request"),
])
def test_regressions_are_rejected(source, target):
    assert check_source(f"import {target}", source, False, RULES)


@pytest.mark.parametrize("source,target", [
    ("eng01.interfaces.http.app", "eng01.application"),
    ("eng01.application.services", "eng01.domain"),
    ("eng01.domain.decision", "eng01.rulebase"),
    ("eng01.mlops.acquisition", "eng01.contracts"),
    ("eng01.infrastructure.inference", "sklearn"),
])
def test_valid_direction_and_inference_dependencies_are_allowed(source, target):
    assert check_source(f"import {target}", source, False, RULES) == []


def test_relative_escape_and_dynamic_import_cannot_hide_a_dependency():
    assert check_source("from ...infrastructure import postgres", "eng01.interfaces.http.app", False, RULES)
    assert check_source("import importlib\nimportlib.import_module('eng01.mlops')", "eng01.application.services", False, RULES)
    assert check_source("from importlib import import_module as load\nload('eng01.mlops')", "eng01.application.services", False, RULES)


def test_dependency_matrix_cannot_introduce_a_cycle():
    from copy import deepcopy
    rules = deepcopy(RULES)
    rules["components"]["domain"]["depends_on"].append("application")
    assert validate_rule_graph(rules)


def test_frontend_cannot_reach_python_or_training_files():
    path = ROOT / "frontend/src/main.tsx"
    assert check_frontend_import(path, "../../src/eng01/contracts", ROOT / "frontend")
    assert check_frontend_import(path, "./style.css", ROOT / "frontend") is None


def test_application_health_does_not_require_postgres_or_http():
    from eng01.application import HealthService
    service = HealthService(database_probe=lambda: {"ready": True}, engine_version="synthetic-test")
    assert service.execute()["database_ready"]


def test_api_startup_does_not_import_offline_mlops():
    code = """
import builtins
original = builtins.__import__
def guarded(name, *args, **kwargs):
    if name.startswith('eng01.mlops'):
        raise RuntimeError('Offline module imported during API startup')
    return original(name, *args, **kwargs)
builtins.__import__ = guarded
from eng01.api import app
assert app.openapi()['openapi'] == '3.1.0'
"""
    subprocess.run([sys.executable, "-c", code], cwd=ROOT, check=True, capture_output=True, text=True)
