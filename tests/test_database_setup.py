from importlib.util import spec_from_file_location, module_from_spec
from pathlib import Path

from sqlalchemy import text

from eng01.infrastructure.postgres import check_database, APPLICATION_TABLES
from eng01.infrastructure.config import Settings


def test_password_is_redacted_and_missing_configuration_is_honest():
    settings=Settings(_env_file=None,db_password='private-test-value')
    assert 'private-test-value' not in repr(settings)
    assert 'private-test-value' not in str(settings.database_url())
    assert check_database(Settings(_env_file=None, db_password=None))['ready'] is False


def test_migration_declares_all_11_tables_and_p1_protection():
    path=Path(__file__).parents[1]/'migrations/versions/0001_foundation.py'
    spec=spec_from_file_location('migration',path)
    module=module_from_spec(spec);spec.loader.exec_module(module)
    sql='\n'.join(module.STATEMENTS)+Path('migrations/versions/0002_db_integrity.sql').read_text(encoding='utf-8')
    assert all('CREATE TABLE '+name+' (' in sql for name in APPLICATION_TABLES)
    assert 'CREATE EXTENSION IF NOT EXISTS vector' in sql
    assert 'BEFORE UPDATE ON p1_assessments' in sql
    assert 'GENERATED ALWAYS AS' in sql
    assert 'CHECK(p2_shadow_score >= p1_score_ref)' in sql
