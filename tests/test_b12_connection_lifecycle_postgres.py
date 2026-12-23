"""Repeated local applications must not exhaust PostgreSQL idle connections."""
import os
import pytest
from tests.test_core_021_postgres import db
from eng01.infrastructure.postgres import make_engine
from eng01.infrastructure.config import Settings
pytestmark=[pytest.mark.integration,pytest.mark.skipif(not os.getenv('ENG01_CORE_TEST_RUNTIME_URL'),reason='Dedicated connection lifecycle DB')]

def test_short_lived_engine_factories_release_idle_connections(db):
    u=db[1].url
    cfg=Settings(_env_file=None,db_host=u.host,db_port=u.port,db_name=u.database,db_user=u.username,db_password=u.password)
    engines=[]
    def idle():
        with db[0].connect() as c:return c.exec_driver_sql("SELECT count(*) FROM pg_stat_activity WHERE usename='eng01_app' AND state='idle'").scalar_one()
    before=idle()
    try:
        for _ in range(25):
            engine=make_engine(cfg);engines.append(engine)
            with engine.connect() as c:assert c.exec_driver_sql('SELECT 1').scalar_one()==1
        assert idle()<=before+1
    finally:
        for engine in engines:engine.dispose()
