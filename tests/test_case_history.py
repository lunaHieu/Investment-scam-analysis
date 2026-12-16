"""Owner history pagination, expiry and data isolation on real PostgreSQL."""
from uuid import uuid4
import pytest
from sqlalchemy import text

from tests.test_verification_api import backend, db_test, headers, provision, make_principal
from tests.test_case_feedback import create, assign, resolve

pytestmark=[pytest.mark.integration, db_test]


def test_history_and_feedback_pagination(backend):
    admin,client=backend
    row,_=provision(admin,client)
    auth=headers(row["owner"][1])
    other,_=provision(admin,client)
    result=client.get("/api/v1/scam/cases",headers=auth)
    assert result.status_code==200,result.text
    assert [x["request_id"] for x in result.json()["items"]]==[row["request_id"]]
    assert result.json()["items"][0]["p1"]["calibrated_risk_score"]==.6
    for n in range(21):
        response=create(client,row,row["owner"][1],key=f"feedback{n}")
        assert response.status_code==200,response.text
    route=f"/api/v1/scam/cases/{row['request_id']}/feedback"
    first=client.get(route,headers=auth).json()
    assert len(first["items"])==20 and first["next_cursor"]
    second=client.get(route,headers=auth,params={"cursor":first["next_cursor"]}).json()
    assert len(second["items"])==1 and second["next_cursor"] is None
    assert len({f["feedback_id"] for f in first["items"]+second["items"]})==21
    assert client.get(route,headers=headers(other["owner"][1])).status_code==404
    assert client.get(route,headers=auth,params={"cursor":str(uuid4())}).status_code==404
    for role in ("OPS_ADMIN","CASE_REVIEWER"):
        _,token=make_principal(admin,role)
        assert client.get("/api/v1/scam/cases",headers=headers(token)).status_code==401


def test_history_keyset_and_expired_metadata(backend):
    admin,client=backend
    base,_=provision(admin,client)
    owner=base["owner"]
    rows=[]
    for _ in range(21):
        row,_=provision(admin,client)
        with admin.begin() as c:
            c.execute(text("DELETE FROM case_verify_tokens WHERE request_id=:r"), {"r":row["request_id"]})
            c.execute(text("UPDATE case_owners SET principal_id=:p WHERE request_id=:r"),
                      {"p":owner[0],"r":row["request_id"]})
        rows.append(row)
    auth=headers(owner[1])
    first=client.get("/api/v1/scam/cases",headers=auth).json()
    assert len(first["items"])==20 and first["next_cursor"]
    second=client.get("/api/v1/scam/cases",headers=auth,params={"cursor":first["next_cursor"]}).json()
    ids=[x["request_id"] for x in first["items"]+second["items"]]
    assert len(ids)==len(set(ids))==22
    outsider,_=provision(admin,client)
    assert client.get("/api/v1/scam/cases",headers=auth,
                      params={"cursor":outsider["request_id"]}).status_code==404
    expiring,_=provision(admin,client,ttl=2)
    with admin.connect() as c:c.exec_driver_sql("SELECT pg_sleep(2)")
    view=client.get("/api/v1/scam/cases",headers=headers(expiring["owner"][1])).json()["items"][0]
    assert view["expired"] and view["p1"] is None
    assert client.get(f"/api/v1/scam/cases/{expiring['request_id']}/feedback",
                      headers=headers(expiring["owner"][1])).status_code==404
