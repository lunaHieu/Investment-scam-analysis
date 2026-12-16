"""Replay locked synthetic extractor cases and record policy impact separately."""
import argparse
from dataclasses import asdict
from hashlib import sha256
import json
from pathlib import Path

from eng01.contracts import AnalyzeRequest
from eng01.domain import normalize_request
from eng01.infrastructure.fin_url_extractor import FinUrlExtractor

ROOT=Path(__file__).resolve().parents[1]
FIX=ROOT/"tests/fixtures/extractor_release"


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output",type=Path)
    args=parser.parse_args()
    rows=[]
    hashes={}
    for filename in ("cases.json","confirmation.json","structured.json"):
        path=FIX/filename
        actual=sha256(path.read_bytes()).hexdigest()
        assert actual==(FIX/path.with_suffix(".sha256").name).read_text().split()[0]
        hashes[filename]=actual
        for case in json.loads(path.read_text("utf8")):
            normalized=normalize_request(AnalyzeRequest(**{k:case[k] for k in ("text","url") if k in case}))
            result=FinUrlExtractor().extract(normalized)
            ids=sorted({x.rule_id for x in result.observations})
            actual_sources={s.source_id:s.content for s in normalized.sources}
            spans_ok=all(actual_sources[x.source_id][x.start:x.end]==x.matched_text
                         for x in (*result.observations,*result.urls))
            ok=(ids==case["observed"] and len(result.urls)==case.get("urls",len(normalized.urls))
                and spans_ok and not result.matches and not result.complete)
            rows.append(dict(case_id=case["id"],set=filename,expected=case["observed"],actual=ids,
                source_spans_exact=spans_ok,url_count=len(result.urls),policy_match_count=len(result.matches),
                complete=result.complete,passed=ok,observations=[asdict(x) for x in result.observations],
                url_observations=[asdict(x) for x in result.urls]))
    report={"material":"SYNTHETIC_ONLY","fixture_sha256":hashes,
        "cases":rows,"residual_ids":[row["case_id"] for row in rows if not row["passed"]],
        "coverage":[asdict(c) for c in FinUrlExtractor().readiness],
        "source_sha256":{name:sha256((ROOT/name).read_bytes()).hexdigest() for name in (
            "src/eng01/domain/fin_candidates.py","src/eng01/domain/fin_return.py",
            "src/eng01/domain/url_observations.py","src/eng01/infrastructure/fin_url_extractor.py",
            "src/eng01/rulebase/catalog.json","src/eng01/rulebase/sources.json")}}
    args.output.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf8")
    print(json.dumps({"cases":len(rows),"passed":sum(x["passed"] for x in rows),"residual_ids":report["residual_ids"]}))
    if report["residual_ids"]:raise SystemExit(1)


if __name__=="__main__":
    main()
