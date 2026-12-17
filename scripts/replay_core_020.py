"""Deterministic E2E replay verifier for C01_CASE and C02_CASE from raw text."""
from dataclasses import dataclass
from hashlib import sha256
import json
from pathlib import Path
import sys

from eng01.application import AgentOutput, CoreSession, FusionOutput, MlInputCheck, MlOutput
from eng01.contracts import CaseInput, CaseMessage, CaseSource, Source


@dataclass
class RecordedMlPort:
    record: dict
    calls: int = 0

    checks: int = 0

    def check_input(self, target, snapshot_hash):
        self.checks += 1
        return MlInputCheck(**self.record["input"])

    def predict(self, target, snapshot_hash):
        self.calls += 1
        return MlOutput(**self.record["ml"])


@dataclass
class RecordedFusionPort:
    record: dict
    calls: int = 0

    def fuse(self, target, ml_output, snapshot_hash):
        self.calls += 1
        return FusionOutput(**self.record["fusion"])


@dataclass
class RecordedAgentPort:
    record: dict
    calls: int = 0

    def review(self, target, **kwargs):
        self.calls += 1
        return AgentOutput(**self.record["agent"])


def _build_case(profile: dict) -> tuple[CaseInput, dict[str, str]]:
    sources = tuple(
        CaseSource(
            source=Source(source_id=s["source_id"], kind=s["kind"], content=s["content"]),
            provenance=s["provenance"],
        )
        for s in profile["sources"]
    )
    messages = tuple(
        CaseMessage(
            message_id=m["message_id"],
            source_id=m["source_id"],
            speaker=m["speaker"],
            occurred=m["occurred"],
        )
        for m in profile["messages"]
    )
    roles = {m["message_id"]: m["role"] for m in profile["messages"]}
    return CaseInput(case_id=profile["case_id"], sources=sources, messages=messages), roles


def _verify_step(name: str, prefix_idx: int, actual, expected: dict) -> list[str]:
    errors = []
    if actual.case_score != expected["expected_score"]:
        errors.append(f"{name}[p{prefix_idx}]: score {actual.case_score} != {expected['expected_score']}")
    if actual.case_level != expected["expected_level"]:
        errors.append(f"{name}[p{prefix_idx}]: level {actual.case_level} != {expected['expected_level']}")
    if len(actual.targets) != 1:
        return errors + [f"{name}[p{prefix_idx}]: expected a single target"]
    t = actual.targets[0]
    if set(t.matched_rules) != set(expected["expected_rules"]):
        errors.append(f"{name}[p{prefix_idx}]: rules {t.matched_rules} != {expected['expected_rules']}")
    if list(t.matched_combinations) != expected["expected_combinations"]:
        errors.append(f"{name}[p{prefix_idx}]: combos {t.matched_combinations} != {expected['expected_combinations']}")
    return errors


def _play(profile, prefix, record):
    case, roles = _build_case(profile)
    ml, fusion, agent = RecordedMlPort(record), RecordedFusionPort(record), RecordedAgentPort(record)
    session = CoreSession(case.case_id, "replay-owner", ml_port=ml, fusion_port=fusion, agent_port=agent)
    result = session.evaluate_case(case, owner_id="replay-owner", speaker_roles=roles, prefix_count=prefix)
    return result, [ml.calls, fusion.calls, agent.calls, 0], ml.checks


def _verify_route(result, calls, checks, label, route, tape):
    if len(result.targets) != 1:
        return ["target count"]
    t = result.targets[0]
    outputs = tape["components"]
    inferred = bool(route["calls"][0])
    evidence = tuple(f"ev_{e['source_id']}:{e['start']}:{e['end']}" for e in label["evidence"])
    counts = [sum(getattr(e, field) for e in result.trace)
              for field in ("ml_calls", "fusion_calls", "agent_calls", "kn_calls")]
    versions = {k: v for e in result.trace for k, v in e.component_versions.model_dump(exclude_none=True).items()}
    expected_versions = dict(extractor_version="core-020-b1", policy_version=tape["policy"],
                             rulebase_version="rb03-shadow-02", agent_version=outputs["agent"]["agent_version"])
    if inferred:
        expected_versions.update(ml_version=outputs["ml"]["model_version"],
                                 calibration_version=outputs["ml"]["calibration_version"],
                                 fusion_version=outputs["fusion"]["fusion_version"])
    validations = {
        "target": (t.target_id == label["target"] and t.risk_level == label["expected_level"]
                   and t.rb_score == label["expected_score"] and t.rb_level == label["expected_level"]),
        "status": result.processing_status == t.processing_status == route["status"],
        "authority": t.risk_maturity == route["maturity"] and t.processing_reason == route["reason"],
        "closed": result.session_closed and t.session_closed,
        "turns": result.turns_used == 0 and t.pending_question_id is None,
        "gates": {k: v.status for k, v in t.gates} == route["gates"],
        "advisory": (
            len(t.actions) == int(route["gates"]["P"] == "PASS") and not t.removed_actions
            and all(a.advisory_only and a.target_id == label["target"] and a.lifecycle == "KEEP"
                    and a.template_code == "PAUSE_AND_VERIFY_INDEPENDENTLY"
                    and a.policy_version == tape["policy"] and a.evidence_ids == evidence[-1:]
                    for a in t.actions)
        ),
        "evidence": result.trace[0].evidence_ids == evidence and t.gates.P.evidence_ids == (
            evidence[-1:] if route["gates"]["P"] == "PASS" else evidence),
        "steps": [e.step_code for e in result.trace] == route["steps"],
        "calls": calls == counts == route["calls"] and checks == int(inferred),
        "ML": t.ml_score == (outputs["ml"]["score"] if inferred else None)
              and t.ml_status == ("VALID" if inferred else "NOT_RUN"),
        "Fusion": t.fusion_proposed_level == (outputs["fusion"]["proposed_level"] if inferred else None),
        "versions": (result.config_version == tape["policy"] and versions == expected_versions
                     and all(e.config_version == tape["policy"] and all(
                         expected_versions.get(k) == v
                         for k, v in e.component_versions.model_dump(exclude_none=True).items()
                     ) for e in result.trace)),
        "trace": all(e.snapshot_hash == result.snapshot_hash and e.target_id == t.target_id
                     and e.previous_event_id == (result.trace[i-1].trace_id if i else None)
                     for i, e in enumerate(result.trace)),
    }
    return [key for key, valid in validations.items() if not valid]


def main() -> int:
    folder = Path("tests/fixtures/core_routing_v03")
    raw = (folder / "inputs.json").read_bytes()
    inputs = json.loads(raw)
    labels = json.loads((folder / "labels.json").read_bytes())
    tape = json.loads((folder / "replay.json").read_bytes())
    if sha256(raw).hexdigest() != labels["inputs_sha256"]:
        print("REPLAY_FAIL: changed input", file=sys.stderr)
        return 1
    errors = []
    for name in ("C01_CASE", "C02_CASE"):
        profile = inputs["profiles"][name]
        routes = tape["profiles"][name]
        prefixes = labels["profiles"][name]["prefixes"]
        if len(routes) != len(profile["messages"]) or [p["prefix_index"] for p in prefixes] != list(range(1, len(routes)+1)):
            errors.append(f"{name}: incomplete prefix coverage")
            continue
        for label, route in zip(prefixes, routes):
            idx = label["prefix_index"]
            args = (profile, idx, tape["components"])
            result, calls, checks = _play(*args)
            errors.extend(_verify_step(name, idx, result, label))
            failed = _verify_route(result, calls, checks, label, tape["routes"][route], tape)
            if (result, calls, checks) != _play(*args):
                failed.append("non-deterministic replay")
            if failed:
                errors.append(f"{name}[p{idx}]: {failed}")
            print(f"{name}[p{idx}] {result.processing_status} score={result.case_score} calls={calls}")
    for error in errors:
        print("REPLAY_FAIL:", error, file=sys.stderr)
    return int(bool(errors))


if __name__ == "__main__":
    raise SystemExit(main())
