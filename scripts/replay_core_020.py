"""Deterministic E2E replay verifier for C01_CASE and C02_CASE from raw text."""
from dataclasses import dataclass
import json
from pathlib import Path
import sys

from eng01.application import AgentOutput, CoreSession, FusionOutput, MlInputCheck, MlOutput
from eng01.contracts import CaseInput, CaseMessage, CaseSource, Source


@dataclass
class RecordedMlPort:
    calls: int = 0

    def check_input(self, target, snapshot_hash):
        return MlInputCheck(input_valid=True)

    def predict(self, target, snapshot_hash):
        self.calls += 1
        return MlOutput(status="VALID", score=0.60)


@dataclass
class RecordedFusionPort:
    calls: int = 0

    def fuse(self, target, ml_output, snapshot_hash):
        self.calls += 1
        return FusionOutput(status="VALID", proposed_level="MEDIUM")


@dataclass
class RecordedAgentPort:
    calls: int = 0

    def review(self, target, **kwargs):
        self.calls += 1
        return AgentOutput(status="SUFFICIENT")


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
    t = actual.targets[0]
    if set(t.matched_rules) != set(expected["expected_rules"]):
        errors.append(f"{name}[p{prefix_idx}]: rules {t.matched_rules} != {expected['expected_rules']}")
    if list(t.matched_combinations) != expected["expected_combinations"]:
        errors.append(f"{name}[p{prefix_idx}]: combos {t.matched_combinations} != {expected['expected_combinations']}")
    return errors


def main() -> int:
    fixture_dir = Path("tests/fixtures/core_routing_v03")
    inputs = json.loads((fixture_dir / "inputs.json").read_text(encoding="utf-8"))
    labels = json.loads((fixture_dir / "labels.json").read_text(encoding="utf-8"))

    all_errors: list[str] = []
    for name in ("C01_CASE", "C02_CASE"):
        profile = inputs["profiles"][name]
        case_input, roles = _build_case(profile)
        for prefix_label in labels["profiles"][name]["prefixes"]:
            p_idx = prefix_label["prefix_index"]
            ml, fusion, agent = RecordedMlPort(), RecordedFusionPort(), RecordedAgentPort()
            session = CoreSession(profile["case_id"], "replay-owner", ml_port=ml, fusion_port=fusion, agent_port=agent)
            res = session.evaluate_case(case_input, owner_id="replay-owner", speaker_roles=roles, prefix_count=p_idx)
            # Re-run deterministically to verify identical snapshot_hash & trace steps
            ml2, fusion2, agent2 = RecordedMlPort(), RecordedFusionPort(), RecordedAgentPort()
            session2 = CoreSession(profile["case_id"], "replay-owner", ml_port=ml2, fusion_port=fusion2, agent_port=agent2)
            res2 = session2.evaluate_case(case_input, owner_id="replay-owner", speaker_roles=roles, prefix_count=p_idx)

            all_errors.extend(_verify_step(name, p_idx, res, prefix_label))
            if res.snapshot_hash != res2.snapshot_hash:
                all_errors.append(f"{name}[p{p_idx}]: nondeterministic snapshot_hash")
            if [e.step_code for e in res.trace] != [e.step_code for e in res2.trace]:
                all_errors.append(f"{name}[p{p_idx}]: nondeterministic trace steps")
            if p_idx == len(labels["profiles"][name]["prefixes"]):
                print(
                    f"{name}: status={res.processing_status} level={res.case_level} "
                    f"score={res.case_score} combos={list(res.targets[0].matched_combinations)} "
                    f"snapshot={res.snapshot_hash} ml_calls={ml.calls} agent_calls={agent.calls} "
                    f"steps={[e.step_code for e in res.trace]}"
                )

    if all_errors:
        for err in all_errors:
            print("REPLAY_FAIL:", err, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
