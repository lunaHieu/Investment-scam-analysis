"""Persist a server profile before mutation; incompatible replay fails closed."""
import json
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from eng01.application import CoreConflict,CoreMissing,CoreUnavailable
class ReleaseBoundCoreStore:
    def __init__(self,store,release,*,managed_knowledge=False,allow_unmanaged=False):
        self.store=store;self.binding={'release_id':release.release_id,'release_sha256':release.review_digest(),'profile':release.scope}
        if managed_knowledge:self.binding['managed_knowledge']=True
        if allow_unmanaged:self.binding['allow_unmanaged_knowledge']=True
    def _pin(self,request,credential,write):
        try:
            with self.store.engine.begin() as c:
                c.exec_driver_sql("SET LOCAL statement_timeout='500ms'")
                row=c.execute(text('SELECT eng01_runtime_pin(:credential,:request,CAST(:binding AS jsonb),:write)'),
                    {'credential':credential,'request':request,'binding':json.dumps(self.binding),'write':write}).scalar_one()
                if row.get('error')=='CONFLICT':raise CoreConflict()
                if row.get('error'):raise CoreMissing()
        except SQLAlchemyError:raise CoreUnavailable() from None
    def load(self,request,credential,key=None):
        row=self.store.load(request,credential,key);self._pin(request,credential,key is not None);return row
    def commit(self,request,credential,key,payload_hash,expected,snapshot,receipt):
        return self.store._query('SELECT eng01_runtime_core_commit(:credential,:request,:key,:hash,:expected,CAST(:snapshot AS jsonb),CAST(:receipt AS jsonb),CAST(:binding AS jsonb))',
            {'credential':credential,'request':request,'key':key,'hash':payload_hash,'expected':expected,
             'snapshot':json.dumps(snapshot,ensure_ascii=False,allow_nan=False),'receipt':json.dumps(receipt,ensure_ascii=False,allow_nan=False),'binding':json.dumps(self.binding)})

    def admit(self):return self.store.admit()
    def commit_guarded(self,epoch,request,credential,key,payload_hash,expected,snapshot,receipt):
        return self.store._query('SELECT eng01_runtime_core_commit(:credential,:request,:key,:hash,:expected,CAST(:snapshot AS jsonb),CAST(:receipt AS jsonb),CAST(:binding AS jsonb))',
            {'credential':credential,'request':request,'key':key,'hash':payload_hash,'expected':expected,
             'snapshot':json.dumps(snapshot,ensure_ascii=False,allow_nan=False),'receipt':json.dumps(receipt,ensure_ascii=False,allow_nan=False),'binding':json.dumps(self.binding)},pilot_epoch=epoch)
