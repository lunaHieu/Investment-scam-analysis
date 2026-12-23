"""PostgreSQL owner checks and checkpoint CAS; never holds a transaction during providers."""
import json
from functools import cached_property

from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from eng01.application import CoreConflict, CoreMissing, CoreUnavailable


def checked(value):
    if not isinstance(value, dict):
        raise CoreUnavailable()
    if value.get("error") == "NOT_FOUND":
        raise CoreMissing()
    if value.get("error") == "CONFLICT":
        raise CoreConflict()
    if "error" in value:
        raise CoreUnavailable()
    return value


class PostgresCoreSessionStore:
    def __init__(self, engine):
        self._engine = engine

    @cached_property
    def engine(self):
        return self._engine() if callable(self._engine) else self._engine

    def _query(self, statement, params, *, pilot_epoch=None):
        try:
            with self.engine.begin() as c:
                c.exec_driver_sql("SET LOCAL statement_timeout='5s'")
                if pilot_epoch is not None:
                    c.execute(text("SELECT set_config('eng01.pilot_epoch',:epoch,true)"),{"epoch":str(pilot_epoch)})
                value = c.execute(text(statement), params).scalar_one()
                return checked(value)
        except ValueError:
            raise CoreUnavailable() from None
        except SQLAlchemyError as exc:
            if getattr(exc.orig, "sqlstate", None) == "P0002":
                raise CoreMissing() from None
            raise CoreUnavailable() from None

    def load(self, request_id, credential, key=None):
        return self._query("SELECT public.eng01_core_read(:credential,:request,:key)",
                           {"credential": credential, "request": request_id, "key": key})

    def commit(self, request_id, credential, key, payload_hash, expected, snapshot, receipt):
        return self._query("""SELECT public.eng01_core_commit(:credential,:request,:key,:hash,:expected,
                              CAST(:snapshot AS jsonb),CAST(:receipt AS jsonb))""",
            {"credential": credential, "request": request_id, "key": key, "hash": payload_hash,
             "expected": expected, "snapshot": json.dumps(snapshot, ensure_ascii=False, allow_nan=False),
             "receipt": json.dumps(receipt, ensure_ascii=False, allow_nan=False)})

    def admit(self):
        try:
            with self.engine.begin() as c:
                c.exec_driver_sql("SET LOCAL statement_timeout='500ms'")
                if c.exec_driver_sql("SELECT to_regprocedure('public.eng01_pilot_admit()')").scalar_one() is None:return None
                return c.exec_driver_sql('SELECT eng01_pilot_admit()').scalar_one()
        except SQLAlchemyError:raise CoreUnavailable() from None

    def commit_guarded(self,epoch,request_id,credential,key,payload_hash,expected,snapshot,receipt):
        return self._query("SELECT public.eng01_core_commit(:credential,:request,:key,:hash,:expected,CAST(:snapshot AS jsonb),CAST(:receipt AS jsonb))",
            {'credential':credential,'request':request_id,'key':key,'hash':payload_hash,'expected':expected,
             'snapshot':json.dumps(snapshot,ensure_ascii=False,allow_nan=False),'receipt':json.dumps(receipt,ensure_ascii=False,allow_nan=False)},pilot_epoch=epoch)
