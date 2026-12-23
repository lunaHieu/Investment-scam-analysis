"""Three-stage evaluation of a reviewed structured B05 fixture."""
import argparse
from datetime import date
from hashlib import sha256
import json
from pathlib import Path

from eng01.infrastructure.knowledge_b05 import rejection
from eng01.infrastructure.knowledge_requirements import identify_requirements, attach_support
from eng01.infrastructure.knowledge_support import required_aspects
from eng01.infrastructure.knowledge_retrieval import fold_text
from scripts.evaluate_b05_block_c import reviewed
from scripts.score_b05_requirements import score_requirements


def evaluate(adapter, rows, stage):
    _,_,chunks,_ = reviewed()
    results = []
    for row in rows:
        day = date.fromisoformat(row["as_of"])
        if stage == "selection":
            from eng01.contracts import ReferenceRequirement
            requirements = tuple(ReferenceRequirement(
                c["clause_id"],c["requirement"],c["source_start"],c["source_end"],"",
                c.get("subject"),day,c["evidence_kind"],
                # Oracle supplies the request. The runtime recognizer still selects aspects.
                required_aspects(fold_text(c["requirement"])),
                (c["missing_reason"],) if c["missing_reason"] else (),
            ) for c in row["clauses"])
            bindings=attach_support(requirements, tuple(chunks), chunks)
        elif stage == "recognition":
            requirements=identify_requirements(row["question"],day,rejection)
            bindings=attach_support(requirements,(),chunks)
        elif stage == "end_to_end":
            if adapter is None:
                raise ValueError("End-to-end requires an explicitly configured offline adapter")
            bindings=adapter.evaluate_requirements(row["question"],day)
        else:
            raise ValueError(stage)
        actual = []
        for b in bindings:
            r=b.requirement
            actual.append({"text":r.text,"subject":r.subject,"as_of":r.as_of.isoformat(),
                           "evidence_kind":r.evidence_kind,"citation_ids":list(b.citation_ids),
                           "source_start":r.source_start,"source_end":r.source_end,
                           "missing":list(r.missing),"conditions":list(r.conditions),"reason":b.reason})
        score=score_requirements(row["clauses"],actual)
        score["recognition_exact"] = not score["missing_requirements"] and not score["extra_requirements"]
        results.append({"query_id":row["query_id"],"actual":actual,"score":score})
    return results


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("fixture",type=Path)
    parser.add_argument("--stage",choices=("recognition","selection"),required=True)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    lock=json.loads((args.fixture/"manifest.json").read_text("utf8"))
    if lock.get("benchmark_allowed") is not True or lock.get("status") != "OWNER_BATCH_REVIEWED":
        raise ValueError("Owner-reviewed fixture lock required")
    path=args.fixture/"proposal.jsonl"
    if sha256(path.read_bytes()).hexdigest()!=lock["files_sha256"]["proposal.jsonl"]:
        raise ValueError("Fixture hash mismatch")
    rows=[json.loads(line) for line in path.read_text("utf8").splitlines()]
    args.output.write_text(json.dumps(evaluate(None,rows,args.stage),ensure_ascii=False,indent=2)+"\n","utf8")


if __name__=="__main__":
    main()
