"""Tool scope is checked before IO and again before accepting a result."""
import pytest
import eng01.application as app
import eng01.contracts as c

def setup(tool="READ_CASE_EVIDENCE",handler=None,authorize=None):
    assert hasattr(app,"AgentToolRegistry"),"B06 registry missing"
    request=c.ToolCallRequest(call_id="one",tool=tool,case_id="case",target_id="A",
        revision=1,snapshot_hash="snap",deadline_ms=1000,purpose="CONTEXT")
    clock=[0.0];current=[("owner","case","A",1,"snap")];calls=[]
    def run(req):
        calls.append(req)
        return handler(req,clock,current) if handler else c.ToolResult(evidence_ids=("e1",))
    registry=app.AgentToolRegistry({"READ_CASE_EVIDENCE":run},binding=lambda:current[0],
        authorize=authorize or (lambda owner,req:owner=="owner"),clock=lambda:clock[0])
    return registry,request,clock,current,calls
def test_valid_receipt_replays_once_and_body_conflicts():
    registry,req,_,_,calls=setup()
    a=registry.execute(req,"owner");b=registry.execute(req,"owner")
    assert a==b and a.status=="OK" and len(calls)==1
    assert registry.execute(req.model_copy(update={"purpose":"OTHER"}),"owner").status=="CONFLICT"
@pytest.mark.parametrize("change",[{"tool":"SHELL"},{"target_id":"B"},{"case_id":"other"},{"revision":2},{"snapshot_hash":"old"}])
def test_denied_before_io(change):
    registry,req,_,_,calls=setup()
    assert registry.execute(req.model_copy(update=change),"owner").status=="DENIED"
    assert not calls
def test_other_owner_and_revoked_replay_denied():
    allowed=[True]
    reg,req,_,_,calls=setup(authorize=lambda owner,r:owner=="owner" and allowed[0])
    assert reg.execute(req,"other").status=="DENIED" and not calls
    assert reg.execute(req,"owner").status=="OK"
    allowed[0]=False
    assert reg.execute(req,"owner").status=="DENIED" and len(calls)==1
def test_late_binding_and_deadline_discard_evidence():
    def late(req,clock,current):
        current[0]=("owner","case","A",2,"new")
        return c.ToolResult(evidence_ids=("e1",))
    reg,req,*_=setup(handler=late)
    r=reg.execute(req,"owner");assert r.status=="STALE" and not r.evidence_ids
    def timeout(req,clock,current):
        clock[0]=2
        return c.ToolResult(evidence_ids=("e1",))
    reg,req,*_=setup(handler=timeout)
    assert reg.execute(req,"owner").status=="TIMEOUT"
def test_unconfigured_and_failure_are_not_proof():
    reg,req,*_=setup(tool="VERIFY_CASE_FACT")
    assert reg.execute(req,"owner").status=="NOT_CONFIGURED"
    def failure(*args):raise RuntimeError("private data")
    reg,req,*_=setup(handler=failure)
    r=reg.execute(req,"owner")
    assert r.status=="ERROR" and "private" not in r.model_dump_json()
def test_reference_cannot_produce_case_evidence():
    reg,req,*_=setup(handler=lambda *a:c.ToolResult(evidence_ids=("e1",)))
    req=req.model_copy(update={"tool":"LOOKUP_KN_REFERENCE"})
    reg.handlers["LOOKUP_KN_REFERENCE"]=lambda req:c.ToolResult(evidence_ids=("case-verified",))
    assert reg.execute(req,"owner").status=="ERROR"
