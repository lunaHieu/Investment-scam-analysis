"""Bind the existing assessment use case to a private leased batch origin."""
import json
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from eng01.application import VerifyUnavailable
class BatchAssessmentStore:
    def __init__(self,base,claim):
        self.base=base
        self.origin={k:claim[k] for k in ('job_id','row_id','lease_token')}
    def assessment(self,**values):
        for name in ('input','output','sources'):values[name]=json.dumps(values[name])
        values['origin']=json.dumps(self.origin)
        try:
            with self.base.engine.begin() as c:
                c.exec_driver_sql("SET LOCAL statement_timeout='5s'")
                return c.execute(text('''SELECT eng01_batch_assessment(:credential,:operation,:requested,:key_hash,:payload_hash,
                    :parent,:expected,:proposed,CAST(:input AS jsonb),CAST(:output AS jsonb),CAST(:sources AS jsonb),CAST(:origin AS jsonb))'''),values).scalar_one()
        except SQLAlchemyError:raise VerifyUnavailable() from None
