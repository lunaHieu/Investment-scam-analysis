"""Opt-in offline v0.3 integration. Production bootstrap never constructs this session."""
from dataclasses import dataclass, field, replace, asdict
from hashlib import sha256
import json

from eng01.application.core_routing import CoreSession
from eng01.domain.core_extensions import evaluate_extensions, ExtensionConfig
from eng01.domain.core_rules import CoreCaseEvaluation, CoreTargetEvaluation, evaluate_core_case, _identity


@dataclass
class ScenarioSession(CoreSession):
    extension_config: ExtensionConfig = field(default_factory=ExtensionConfig)
    transaction_json: str | None = None
    transaction_links: tuple[tuple[str,str], ...] = ()
    disabled_groups: tuple[str,...] = ()
    score_mode: str = "max"
    last_signals: tuple = field(default=(),init=False,repr=False)
    last_scenarios: tuple = field(default=(),init=False,repr=False)

    def __post_init__(self):
        super().__post_init__()
        if self.score_mode not in ("max","rank","sum_capped"):
            raise ValueError("Unknown offline score mode")
        payload=json.dumps([asdict(self.extension_config),self.transaction_json,self.transaction_links,
                            self.disabled_groups,self.score_mode],sort_keys=True)
        digest=sha256(payload.encode()).hexdigest()[:16]
        self.config=replace(self.config,config_version=self.config.config_version+"-ce-"+digest)

    def _evaluate_domain(self, case, **kwargs):
        base=evaluate_core_case(case,**kwargs)
        if not base.in_scope or not base.extraction_ok:
            self.last_signals=()
            self.last_scenarios=()
            return base
        signals,scenarios=evaluate_extensions(case,prefix_count=kwargs.get("prefix_count"),
            speaker_roles=kwargs.get("speaker_roles"),config=self.extension_config,
            transactions=json.loads(self.transaction_json) if self.transaction_json else None,
            transaction_links=dict(self.transaction_links),disabled_groups=self.disabled_groups)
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
            scores=[t.score,*paths.values()]
            score=min(100,sum(set(scores))) if self.score_mode=="sum_capped" else max(scores)
            level="HIGH" if score>=80 else "MEDIUM" if score>=20 else "LOW"
            refs={(e.source_id,e.start,e.end):e for e in t.evidence}
            refs.update({(e.source_id,e.start,e.end):e for s in selected for e in s.evidence})
            incomplete=bool(observed) and (not selected or any(s.state=="UNKNOWN" for s in observed))
            # No validated full-catalog LOW exit has been granted to these new observations.
            incomplete=incomplete or bool(observed and score<20)
            targets.append(replace(t,score=score,rb_level=level,
                matched_rules=tuple(sorted(set(t.matched_rules)|{s.rule_id for s in observed if s.state=="MATCHED"})),
                matched_combinations=tuple(sorted(set(t.matched_combinations)|set(paths))),
                evidence=tuple(refs.values()),is_complete=t.is_complete and not incomplete,
                missing_facts=tuple(sorted(set(t.missing_facts)|({"context"} if incomplete else set()))),
                has_positive_exclusion_basis=t.has_positive_exclusion_basis and not observed))
        return CoreCaseEvaluation(base.case_id,base.in_scope,base.extraction_ok,tuple(targets),
            max((t.score for t in targets),default=0),
            max(targets,key=lambda t:t.score).rb_level if targets else None)
