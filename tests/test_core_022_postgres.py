"""Real owner-scoped timeline projection through PostgreSQL + HTTP."""
import os
import pytest
from sqlalchemy import text

from eng01.contracts import CoreEvaluate
from tests.test_core_021_postgres import db, owner_case, client, headers, PATH

pytestmark=[pytest.mark.integration,
    pytest.mark.skipif(not os.getenv("ENG01_CORE_TEST_RUNTIME_URL"),reason="Dedicated CORE PostgreSQL runner")]


def test_timeline_http_exact_quotes_and_owner_no_write(db):
    from tests.test_core_020_b2_b3 import _c01_case
    admin,runtime=db
    row,token,owner=owner_case(admin)
    other,wrong_token,other_owner=owner_case(admin)
    case=_c01_case().model_dump(mode="json")
    case["sources"][0]["source"]["content"]="😀 "+case["sources"][0]["source"]["content"]
    url=f"{PATH}/{row['request_id']}/session"
    with client(runtime) as c:
        assert c.get(url+"/timeline",headers=headers(token)).status_code==404
        first=c.post(url,headers=headers(token),json=CoreEvaluate(expected_version=0,case_input=case).model_dump(mode="json"))
        assert first.status_code==200
        with admin.connect() as con:
            before=con.execute(text("SELECT expires_at FROM analysis_requests WHERE request_id=:r"),{"r":row["request_id"]}).scalar_one()
        for _ in range(2):
            response=c.get(url+"/timeline",headers=headers(token))
            assert response.status_code==200,response.text
            data=response.json()
            assert data["receipt"]==first.json() and data["offset_unit"]=="CODE_POINT"
            assert set(data)=={"schema_version","request_id","state_version","offset_unit","receipt","case_input","targets"}
            sources={s["source"]["source_id"]:s["source"]["content"] for s in data["case_input"]["sources"]}
            for t in data["targets"]:
                for e in t["evidence"]:
                    ref=e["reference"]
                    assert e["matched_text"]==sources[ref["source_id"]][ref["start"]:ref["end"]]
        assert c.get(url+"/timeline",headers=headers(wrong_token)).status_code==404
        assert c.get(url+"/timeline").status_code==401
        with admin.connect() as con:
            assert con.execute(text("SELECT count(*) FROM core_commands WHERE request_id=:r"),{"r":row["request_id"]}).scalar_one()==1
            assert con.execute(text("SELECT expires_at FROM analysis_requests WHERE request_id=:r"),{"r":row["request_id"]}).scalar_one()==before


@pytest.mark.parametrize("failure",["revoke","expire","missing_source"])
def test_timeline_http_loses_access_after_expiry_or_revocation(db,failure):
    from tests.test_core_020_b2_b3 import _c01_case
    admin,runtime=db
    row,token,owner=owner_case(admin,ttl=.4 if failure=="expire" else 590)
    url=f"{PATH}/{row['request_id']}/session"
    with client(runtime) as c:
        assert c.post(url,headers=headers(token),json=CoreEvaluate(expected_version=0,case_input=_c01_case()).model_dump(mode="json")).status_code==200
        with admin.begin() as con:
            if failure=="revoke":
                con.execute(text("UPDATE case_principals SET revoked=TRUE WHERE principal_id=:p"),{"p":owner})
            elif failure=="expire":
                con.execute(text("SELECT pg_sleep(.5)"))
            else:
                con.execute(text("DELETE FROM analysis_sources WHERE request_id=:r"),{"r":row["request_id"]})
        denied=c.get(url+"/timeline",headers=headers(token))
        assert denied.status_code==404
        assert "Alpha" not in denied.text and "source" not in denied.text


def test_timeline_two_accounts_same_case_ids_never_share_input(db):
    from tests.test_core_020_b2_b3 import _c01_case
    admin,runtime=db
    a,ta,oa=owner_case(admin);b,tb,ob=owner_case(admin)
    with client(runtime) as c:
        for row,token,prefix in [(a,ta,"Nội dung A. "),(b,tb,"Nội dung B. ")]:
            case=_c01_case().model_dump(mode="json")
            case["sources"][0]["source"]["content"]=prefix+case["sources"][0]["source"]["content"]
            assert c.post(f"{PATH}/{row['request_id']}/session",headers=headers(token),json={"expected_version":0,"case_input":case}).status_code==200
        va=c.get(f"{PATH}/{a['request_id']}/session/timeline",headers=headers(ta)).json()
        vb=c.get(f"{PATH}/{b['request_id']}/session/timeline",headers=headers(tb)).json()
        assert va["case_input"]["case_id"]==vb["case_input"]["case_id"]
        assert va["case_input"]["sources"][0]["source"]["content"].startswith("Nội dung A.")
        assert vb["case_input"]["sources"][0]["source"]["content"].startswith("Nội dung B.")
