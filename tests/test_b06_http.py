"""Internal facts API validates commands before any state mutation."""
from fastapi.testclient import TestClient
from tests.test_core_021_http_confirmation import app_for
from tests.test_core_021_service import Store
from tests.test_b06_session import service
from tests.test_core_020_b2_b3 import _c01_case
from hashlib import sha256
TOKEN="a"*43
class HttpStore(Store):
    def load(self,request_id,credential,key=None):
        if credential==sha256(TOKEN.encode()).hexdigest():credential=sha256(b"token").hexdigest()
        return super().load(request_id,credential,key)
def headers(key=None,token=TOKEN):
    h={"Authorization":"Bearer "+token}
    if key:h["Idempotency-Key"]=key
    return h
def test_fact_api_owner_validation_replay_and_no_score_fields():
    store=HttpStore()
    with TestClient(app_for(service(store))) as c:
        url="/internal/v1/core/cases/req/session"
        first=c.post(url,headers=headers("start"),json={"expected_version":0,"case_input":_c01_case().model_dump(mode="json")})
        assert first.status_code==200,first.text
        target=first.json()["result"]["targets"][0]["target_id"]
        payload={"expected_version":1,"operations":[{"target_id":target,"field":"fee","action":"ASSERT","value":False}]}
        assert c.get(url+"/facts",headers=headers(token="b"*43)).status_code==404
        assert c.get(url+"/facts").status_code==401
        rejected={**payload,"operations":[{**payload["operations"][0],"verification_status":"VERIFIED"}]}
        assert c.post(url+"/facts",headers=headers("bad"),json=rejected).status_code==422
        result=c.post(url+"/facts",headers=headers("fact"),json=payload)
        assert result.status_code==200,result.text
        assert c.post(url+"/facts",headers=headers("fact"),json=payload).json()==result.json()
        assert c.post(url+"/facts",headers=headers("stale"),json=payload).status_code==409
        facts=c.get(url+"/facts",headers=headers()).json()
        assert facts["facts"][0]["verification_status"]=="UNVERIFIED"
        assert result.json()["result"]["targets"][0]["risk_level"]=="HIGH"
