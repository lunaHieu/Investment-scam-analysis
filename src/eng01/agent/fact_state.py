"""Pure immutable fact reducer; no source or verification inference."""
from hashlib import sha256
from eng01.contracts import AgentFact, AgentFactUpdate, AgentState, AgentStateDelta

def reduce_agent_state(state: AgentState, updates: tuple[AgentFactUpdate,...], *, now) -> AgentStateDelta:
    if not 1<=len(updates)<=32 or now.utcoffset() is None:
        raise ValueError("Bounded nonempty update and timezone clock required")
    facts=list(state.facts); invalid=[]; touched=set()
    version=state.version+1
    for index,u in enumerate(updates):
        active={f.fact_id:f for f in AgentState(owner_id=state.owner_id,case_id=state.case_id,
            version=version,facts=tuple(facts)).active_facts(now=now)}
        if u.fact_id is not None:
            old=active.get(u.fact_id)
            if old is None or (old.target_id,old.field)!=(u.target_id,u.field) or u.fact_id in touched:
                raise ValueError("Mutation is stale or foreign")
            touched.add(u.fact_id)
            dead={u.fact_id}
            for f in facts:
                if any(d in dead for d in f.dependencies):
                    dead.add(f.fact_id)
            facts=[f.model_copy(update={"status":"SUPERSEDED" if f.fact_id==u.fact_id and u.action!="RETRACT" else "RETRACTED"})
                   if f.fact_id in dead else f for f in facts]
            invalid.extend(f.fact_id for f in facts if f.fact_id in dead and f.fact_id not in invalid)
        if u.action=="RETRACT":
            continue
        if any(d not in active or active[d].target_id!=u.target_id or d in invalid for d in u.dependencies):
            raise ValueError("Inactive or foreign dependency")
        identifier=sha256(f"{state.owner_id}\0{state.case_id}\0{version}\0{index}".encode()).hexdigest()[:32]
        facts.append(AgentFact(fact_id=identifier,owner_id=state.owner_id,case_id=state.case_id,
            target_id=u.target_id,field=u.field,value=u.value,revision=version,
            answer_status=u.action if u.action in ("UNKNOWN","SKIPPED") else "SUPPLIED",
            source_ids=u.source_ids,dependencies=u.dependencies,valid_until=u.valid_until))
    result=AgentState(owner_id=state.owner_id,case_id=state.case_id,version=version,facts=tuple(facts))
    return AgentStateDelta(state=result,invalidated_ids=tuple(invalid))
