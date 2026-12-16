"""Replay C01_CASE and C02_CASE end-to-end from raw text through CoreSession."""
from dataclasses import dataclass
import json
from pathlib import Path

from eng01.application import AgentOutput, CoreSession
from eng01.contracts import CaseInput, CaseMessage, CaseSource, Source


@dataclass
class ReplayAgentStub:
    calls: int = 0

    def review(self, target, **kwargs):
        self.calls += 1
        return AgentOutput(status="SUFFICIENT")


def main() -> None:
    inputs_path = Path("tests/fixtures/core_routing_v03/inputs.json")
    inputs = json.loads(inputs_path.read_text(encoding="utf-8"))
    for name in ("C01_CASE", "C02_CASE"):
        profile = inputs["profiles"][name]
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
        case_input = CaseInput(case_id=profile["case_id"], sources=sources, messages=messages)
        agent = ReplayAgentStub()
        session = CoreSession(profile["case_id"], "replay-owner", agent_port=agent)
        result = session.evaluate_case(case_input, owner_id="replay-owner", speaker_roles=roles)
        combos = [c for t in result.targets for c in t.matched_combinations]
        print(
            f"{name}: status={result.processing_status} level={result.case_level} "
            f"score={result.case_score} combos={combos} snapshot={result.snapshot_hash} "
            f"agent_calls={agent.calls} trace_events={len(result.trace)}"
        )


if __name__ == "__main__":
    main()
