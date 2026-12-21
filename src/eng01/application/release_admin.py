"""Canonical documents and rights checks before authenticated DB governance."""
from datetime import datetime,timezone
from hashlib import sha256
import json
from eng01.contracts import ProductReleaseManifest,ReleaseMutation,KnowledgeReleaseDraft
from .backend_errors import BackendError,checked

class ReleaseAdminService:
    def __init__(self,store):self.store=store
    def replayable(self,key):
        return ReleaseAdminService(self.store.replayable(key))
    def execute(self,action,credential,kind,subject_id,payload=None):
        if action=='READ':return checked(self.store.execute(action,credential,kind,subject_id,{}))
        mutation=ReleaseMutation.model_validate(payload)
        values=mutation.model_dump(mode='json')
        if action in ('CREATE','EDIT'):
            if kind=='PRODUCT':
                doc=ProductReleaseManifest.model_validate(mutation.document)
                if doc.release_id!=subject_id or doc.scope!='SOFTWARE_INTERNAL' or doc.approvals or doc.activation_record_id:raise BackendError('INVALID')
                values['document']=doc.model_dump(mode='json')
            elif kind=='KN':
                doc=KnowledgeReleaseDraft.model_validate(mutation.document)
                if doc.rights_until<=datetime.now(timezone.utc):raise BackendError('RIGHTS_EXPIRED')
                values['document']=doc.model_dump(mode='json')
                for row in values['document']['documents']:row['text_sha256']=sha256(row['text'].encode()).hexdigest()
            else:raise BackendError('INVALID')
            values['document_digest']=sha256(json.dumps(values['document'],sort_keys=True,ensure_ascii=False,separators=(',',':')).encode()).hexdigest()
        elif mutation.document is not None:raise BackendError('INVALID')
        return checked(self.store.execute(action,credential,kind,subject_id,values))
