"""Shared offline/internal v0.3 session. Production bootstrap never constructs it."""
from dataclasses import dataclass, field, replace, asdict
from hashlib import sha256
import json
import unicodedata
from decimal import InvalidOperation

from eng01.application.core_routing import CoreSession
from eng01.contracts import CoreScenarioContext, CoreScenarioFinding
from eng01.domain import (evaluate_extensions, ExtensionConfig, CoreCaseEvaluation,
                          CoreTargetEvaluation, evaluate_core_case, SCENARIO_RULE_IDS, scenario_policy_profile)


def _identity(value):
    return unicodedata.normalize("NFC", " ".join(value.split()).casefold())


@dataclass
class ScenarioSession(CoreSession):
    extension_config: ExtensionConfig = field(default_factory=ExtensionConfig)
    transaction_json: str | None = None
    transaction_links: tuple[tuple[str,str], ...] = ()
    disabled_groups: tuple[str,...] = ()
    score_mode: str = "max"
    runtime_context_json: str | None = None
    _transport_receipt_hashes: dict = field(default_factory=dict,init=False,repr=False)
    _mock_unavailable: bool = field(default=False,init=False,repr=False)
    _observations_evaluated: bool = field(default=False,init=False,repr=False)
    _observed_case_sha256: str | None = field(default=None,init=False,repr=False)
    last_signals: tuple = field(default=(),init=False,repr=False)
    last_scenarios: tuple = field(default=(),init=False,repr=False)

    def __post_init__(self):
        super().__post_init__()
        if self.score_mode not in ("max","rank","sum_capped"):
            raise ValueError("Unknown offline score mode")
        payload=json.dumps(self._scenario_context_values(),sort_keys=True)
        digest=sha256(payload.encode()).hexdigest()[:16]
        self.config=replace(self.config,config_version=self.config.config_version+"-ce-"+digest)

    def _scenario_context_values(self):
        values = [asdict(self.extension_config), self.transaction_json, self.transaction_links,
                  self.disabled_groups, self.score_mode]
        # Preserve the pre-B02 identity of old offline sessions.
        if self.runtime_context_json is not None:
            values.extend((self.runtime_context_json,scenario_policy_profile()))
        return values

    def _assert_scenario_context(self):
        if self.runtime_context_json is not None:
            pins=json.loads(self.runtime_context_json)
            current=asdict(self.config)
            current["config_version"]=current["config_version"].rsplit("-ce-",1)[0]
            if ((self.case_id,self.owner_id)!=(pins["_bound_case_id"],pins["_bound_owner_id"])
                    or json.loads(json.dumps(current))!=pins["_routing_config"]):
                raise ValueError("Runtime owner/case/routing changed")
        context=json.dumps(self._scenario_context_values(),sort_keys=True)
        if not self.config.config_version.endswith(sha256(context.encode()).hexdigest()[:16]):
            raise ValueError("Offline context changed; construct a new session")

    @staticmethod
    def _case_sha256(case):
        return sha256(json.dumps(case.model_dump(mode="json"),sort_keys=True,
            ensure_ascii=False,separators=(",",":"),allow_nan=False).encode()).hexdigest()

    def submit_answer(self, *, owner_id, submission_id, expected_revision, question_id, answer_value):
        with self._lock:
            self._assert_scenario_context()
            accepted=(self.last_signals,self.last_scenarios,self._observed_case_sha256,self._observations_evaluated)
            result=super().submit_answer(owner_id=owner_id,submission_id=submission_id,
                expected_revision=expected_revision,question_id=question_id,answer_value=answer_value)
            if self.last_case_input and self._observed_case_sha256!=self._case_sha256(self.last_case_input):
                self.last_signals,self.last_scenarios,self._observed_case_sha256,self._observations_evaluated=accepted
            return result

    def _finish(self, *args, **kwargs):
        self._assert_scenario_context()
        previous = self.last_result.scenario_context if self.last_result else None
        result = super()._finish(*args, **kwargs)
        if self.runtime_context_json is None:
            return result
        context = {k:v for k,v in json.loads(self.runtime_context_json).items() if not k.startswith("_")}
        targets = {_identity(t.target_id):t.target_id for t in result.targets}
        if previous is not None and (not self._observations_evaluated or
                self._observed_case_sha256 != self._case_sha256(self.last_case_input)):
            findings = previous.findings
        else:
            findings = tuple(CoreScenarioFinding(
                rule_id=s.rule_id, state=s.state,
                target_id=targets.get(_identity(s.target)) if s.target else None,
                provenance=s.provenance, reason=s.reason, evidence=s.evidence,
                reference_locators=s.dependencies,
            ) for s in self.last_signals if s.rule_id in SCENARIO_RULE_IDS)
            present = {f.rule_id for f in findings}
            findings += tuple(CoreScenarioFinding(
                rule_id=rule, state=("UNAVAILABLE" if self._mock_unavailable else "NOT_CONFIGURED")
                    if rule.startswith("T") and (self._mock_unavailable or not self.transaction_json) else "NOT_OBSERVED",
                provenance="NOT_APPLICABLE", reason=("MOCK_UNUSABLE" if self._mock_unavailable else "MOCK_NOT_CONFIGURED")
                    if rule.startswith("T") and (self._mock_unavailable or not self.transaction_json) else "NO_OBSERVATION_NOT_EXCLUSION",
            ) for rule in SCENARIO_RULE_IDS if rule not in present)
        metadata = CoreScenarioContext(
            **context, case_id=result.case_id, snapshot_hash=result.snapshot_hash, findings=findings)
        result = result.model_copy(update={"scenario_context":metadata})
        self.last_result = result
        return result

    def _review_after_kn_failure(self):
        # Approved B02 profile separates context gathering from verification.
        return self.runtime_context_json is not None

    def _input_digest(self, case, roles, hints, out_of_scope=False, extraction_error=False):
        self._assert_scenario_context()
        return super()._input_digest(case,roles,hints,out_of_scope,extraction_error)

    def _evaluate_domain(self, case, **kwargs):
        self._observations_evaluated = True
        self._observed_case_sha256 = self._case_sha256(case)
        base=evaluate_core_case(case,**kwargs)
        if not base.in_scope or not base.extraction_ok:
            self.last_signals=()
            self.last_scenarios=()
            return base
        self._mock_unavailable=bool(self.runtime_context_json and
                                   json.loads(self.runtime_context_json).get("_mock_error"))
        def observe(transactions):
            return evaluate_extensions(case,prefix_count=kwargs.get("prefix_count"),
                speaker_roles=kwargs.get("speaker_roles"),config=self.extension_config,
                transactions=transactions,transaction_links=dict(self.transaction_links),
                disabled_groups=self.disabled_groups)
        try:
            signals,scenarios=observe(json.loads(self.transaction_json)
                                     if self.transaction_json and not self._mock_unavailable else None)
        except (KeyError,TypeError,ValueError,AttributeError,InvalidOperation):
            if not self.transaction_json or self.runtime_context_json is None:
                raise
            # Retry only the text path. If it fails too, propagate the genuine text error.
            signals,scenarios=observe(None)
            self._mock_unavailable=True
        self.last_signals,self.last_scenarios=signals,scenarios
        targets=[]
        ids={_identity(t.target_id):t for t in base.targets}
        for s in signals:
            if not s.target:continue
            key=_identity(s.target)
            if key not in ids:
                ids[key]=CoreTargetEvaluation(s.target,(),(),0,"LOW",(),(),False,False,False,(),False)
        for key,t in ids.items():
            selected=[s for s in scenarios if _identity(s.target)==key]
            observed=[s for s in signals if s.target and _identity(s.target)==key]
            paths={s.code:s.score for s in selected}
            # All experimental modes use the identical routing gates. No authorization from rank.
            policy=scenario_policy_profile()
            standalone=policy["standalone"]
            eligible=[s for s in observed if not any(s.rule_id.startswith(g) for g in self.disabled_groups)]
            singles=[standalone[s.rule_id] for s in eligible if s.state=="MATCHED" and s.rule_id in standalone]
            scores=[t.score,*paths.values(),*singles]
            score=max(scores)
            if self.score_mode=="sum_capped":
                occupied=set()
                represented=set()
                def fact_key(s):
                    return (s.rule_id,s.party,s.action,s.recipient,s.amount,s.currency,s.obligation)
                by_signal={s.signal_id:s for s in eligible}
                total=0
                for path in sorted(selected,key=lambda p:(-p.score,p.code)):
                    keys={(e.source_id,e.start,e.end) for e in path.evidence}
                    if keys & occupied:continue
                    total+=path.score
                    occupied.update(keys)
                    represented.update(fact_key(by_signal[x]) for x in path.signal_ids if x in by_signal)
                # An accepted AB score is already represented by its scenario path.
                # Standalone facts already contained in a scenario cannot add a second vote.
                for observation in sorted(eligible,key=lambda s:-standalone.get(s.rule_id,0)):
                    if observation.state!="MATCHED" or observation.rule_id not in standalone:continue
                    keys={(e.source_id,e.start,e.end) for e in observation.evidence}
                    if keys & occupied or fact_key(observation) in represented:continue
                    represented.add(fact_key(observation))
                    total+=standalone[observation.rule_id]
                    occupied.update(keys)
                score=max(t.score,min(100,total))
            level="HIGH" if score>=policy["high_min"] else "MEDIUM" if score>=policy["medium_min"] else "LOW"
            refs={(e.source_id,e.start,e.end):e for e in t.evidence}
            refs.update({(e.source_id,e.start,e.end):e for s in selected for e in s.evidence})
            refs.update({(e.source_id,e.start,e.end):e for s in observed if s.state=="MATCHED" for e in s.evidence})
            incomplete=bool(observed) and (not selected or any(s.state=="UNKNOWN" for s in observed))
            # No validated full-catalog LOW exit has been granted to these new observations.
            incomplete=incomplete or self._mock_unavailable or bool(observed and score<20) or any(s.demo_only for s in selected)
            # Map only questions already supported by the concrete context Agent.
            # Other extension gaps stay explicit "context" for B06; never fake sufficient.
            supported = {"CTX_R01":"actor", "CTX_R06":"recipient", "CTX_R07":"fee"}
            question_fields = {supported[s.rule_id] for s in observed
                               if s.state=="MATCHED" and s.rule_id in supported}
            targets.append(replace(t,score=score,rb_level=level,
                matched_rules=tuple(sorted(set(t.matched_rules)|{s.rule_id for s in observed if s.state=="MATCHED"})),
                matched_combinations=tuple(sorted(set(t.matched_combinations)|set(paths))),
                evidence=tuple(refs.values()),is_complete=t.is_complete and not incomplete,
                missing_facts=tuple(sorted(set(t.missing_facts)|question_fields|({"context"} if incomplete else set()))),
                has_positive_exclusion_basis=t.has_positive_exclusion_basis and not observed,
                reference_facts=tuple((s.rule_id,s.state,s.provenance,s.dependencies) for s in observed
                                      if s.dependencies and (s.rule_id.startswith("T") or s.rule_id=="REL_R03"))))
        return CoreCaseEvaluation(base.case_id,base.in_scope,base.extraction_ok,tuple(targets),
            max((t.score for t in targets),default=0),
            max(targets,key=lambda t:t.score).rb_level if targets else None)
