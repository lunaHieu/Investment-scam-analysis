"""Owner-authenticated ledger operations; no transaction spans outbound IO."""
import json
from datetime import datetime,timezone,timedelta
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from eng01.contracts import GenerationAttempt
class GenerationStoreError(RuntimeError):pass
class PostgresGenerationStore:
    def __init__(self,engine,request_id,credential_hash):
        self.engine,self.request_id,self.credential_hash=engine,request_id,credential_hash
    def _query(self,sql,**params):
        try:
            with self.engine.begin() as connection:
                connection.exec_driver_sql("SET LOCAL statement_timeout='1s'")
                return connection.execute(text(sql),{"credential":self.credential_hash,"request":self.request_id,**params}).scalar_one()
        except SQLAlchemyError:
            raise GenerationStoreError("GENERATION_STORE_UNAVAILABLE") from None
    def authorized(self,request):
        try:
            return self._query("SELECT public.eng01_llm_scope(:credential,:request,CAST(:scope AS jsonb))",
                scope=request.model_dump_json()) is True
        except GenerationStoreError:return False
    def reserve_generation(self,request,prompt_hash,provider,model,reserve_microusd,*,deadline_at=None):
        deadline_at=deadline_at or datetime.now(timezone.utc)+timedelta(seconds=3)
        row=self._query("""SELECT public.eng01_llm_reserve(:credential,:request,CAST(:scope AS jsonb),
             :hash,:provider,:model,:reserve,:deadline)""",scope=request.model_dump_json(),hash=prompt_hash,
             provider=provider,model=model,reserve=reserve_microusd,deadline=deadline_at)
        if not isinstance(row,dict) or row.get("error"):raise GenerationStoreError("GENERATION_RESERVE_REJECTED")
        return GenerationAttempt.model_validate(row)
    def lookup_generation(self,request,prompt_hash,provider,model):
        row=self._query('SELECT public.eng01_llm_lookup(:credential,:request,CAST(:scope AS jsonb),:hash,:provider,:model)',
            scope=request.model_dump_json(),hash=prompt_hash,provider=provider,model=model)
        if isinstance(row,dict) and row.get('error')=='MISSING':return None
        if not isinstance(row,dict) or row.get('error'):raise GenerationStoreError('GENERATION_LOOKUP_REJECTED')
        result=GenerationAttempt.model_validate(row)
        if result.dispatch_token is not None:raise GenerationStoreError('LOOKUP_CANNOT_DISPATCH')
        return result
    def _transition(self,attempt_id,dispatch_token,action,result=None,usage=None):
        return self._query("""SELECT public.eng01_llm_transition(:credential,:request,
            CAST(:attempt AS uuid),CAST(:token AS uuid),:action,CAST(:result AS jsonb),CAST(:usage AS jsonb))""",
            attempt=attempt_id,token=dispatch_token,action=action,
            result=json.dumps(result,ensure_ascii=False) if result is not None else None,
            usage=json.dumps(usage or {})) is True
    def claim_count(self,attempt_id,dispatch_token):return self._transition(attempt_id,dispatch_token,"COUNT")
    def mark_sent(self,attempt_id,dispatch_token):return self._transition(attempt_id,dispatch_token,"SENT")
    def complete(self,attempt_id,dispatch_token,status,result,usage):
        if status not in ("SUCCEEDED","FAILED","SENT_UNCONFIRMED"):raise ValueError("Invalid terminal state")
        return self._transition(attempt_id,dispatch_token,status,result,usage)
