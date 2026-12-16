"""Replay the locked 32-question set through the opt-in Agent HTTP endpoint."""
import argparse
from functools import partial
from hashlib import sha256
import json
import os
from pathlib import Path
import re
from unittest.mock import patch

from fastapi.testclient import TestClient
from sqlalchemy.exc import OperationalError

from evaluate_kn_r0 import psql_query
from eng01.bootstrap import create_application
from eng01.infrastructure.knowledge_preview import FusionKnowledgeRetriever
from eng01.infrastructure.knowledge_retrieval import read_release, retrieve, returned_hits, missing_evidence_reason
from eng01.infrastructure.knowledge_preview import FUSION_CUTOFF
from eng01.infrastructure.config import Settings

ROOT = Path(__file__).resolve().parents[1]
RELEASE = ROOT / "data/reference/kn_uts_vlc_v1"
CONFIRMATION = ROOT / "data/reference/kn_uts_vlc_r0_fusion_v6"
ROUTE = "/api/v1/agent/knowledge-preview"


def load_confirmation():
    lock = json.loads((CONFIRMATION / "manifest.json").read_text(encoding="utf-8"))
    assert lock["locked_before_run"]
    assert sha256((RELEASE / "manifest.json").read_bytes()).hexdigest() == lock["corpus_manifest_sha256"]
    for name, expected in lock["files_sha256"].items():
        assert sha256((CONFIRMATION / name).read_bytes()).hexdigest() == expected
    return [json.loads(line) for line in (CONFIRMATION / "queries.jsonl").read_text(encoding="utf-8").splitlines()]


def make_client(transport, enabled):
    with patch.dict(os.environ, {"ENG01_AGENT_KNOWLEDGE_PREVIEW": str(enabled).lower()}):
        with patch("eng01.bootstrap.make_knowledge_retriever", side_effect=lambda settings:
                   FusionKnowledgeRetriever(RELEASE, transport)) as factory:
            app = create_application()
    assert factory.call_count == int(enabled)
    return TestClient(app)


def evaluate(transport):
    cases = load_confirmation()
    release, data = read_release(RELEASE)
    direct = retrieve(transport, {**data, "queries": cases}, "fusion")["queries"]
    source_by_id = {item["source_id"]: item for item in data["sources"]}
    chunk_by_id = {item["chunk_id"]: item for item in data["chunks"]}
    client = make_client(transport, enabled=True)
    output = []
    for case in cases:
        response = client.post(ROUTE, json={"question": case["query"], "as_of": case["as_of"]})
        response.raise_for_status()
        body = response.json()
        assert body["release"] == release["release"] and body["as_of"] == case["as_of"]
        row = direct[case["query_id"]]
        row["abstention_reason"] = missing_evidence_reason(case["query"], "fusion")
        ranked_ids = [hit["chunk_id"] for hit in returned_hits(row, FUSION_CUTOFF)]
        ids = [citation["chunk_id"] for citation in body["citations"]]
        assert ids == ranked_ids and len(ids) == len(set(ids)) <= 3
        assert re.findall(r"^\[([a-z]+-\d+)\] ", body["answer"], re.MULTILINE) == ids
        for citation in body["citations"]:
            chunk = chunk_by_id[citation["chunk_id"]]
            source = source_by_id[chunk["source_id"]]
            assert citation["official_url"] == source["official_url"]
            assert citation["article"] == chunk["official_locator"] and citation["summary"] == chunk["retrieval_text"]
            assert citation["effective_from"] == chunk["effective_from"] <= case["as_of"]
            assert citation["summary"] in body["answer"]
        assert all(set(clause["citation_ids"]) <= set(ids) for clause in body["clauses"])
        missing = sorted(set(case["required_chunk_ids"]) - set(ids))
        extras = sorted(set(ids) - set(case["required_chunk_ids"]))
        hard_negatives = sorted(set(case["hard_negative_chunk_ids"]) & set(ids))
        output.append({"query_id": case["query_id"], "family": case["family"], "question": case["query"],
                       "required": case["required_chunk_ids"], "returned": ids, "missing": missing,
                       "extras": extras, "hard_negatives": hard_negatives, "response": body})

    pair = {
        "continuation": ("Đọc Điều 46 Luật Công nghiệp công nghệ số rồi tìm thêm căn cứ cho biết cơ quan nào "
                         "có trách nhiệm nhận tố giác tội phạm.", ["digital-46", "procedure-145"]),
        "one_instrument": ("Đọc Điều 46 và Điều 47 Luật Công nghiệp công nghệ số.", ["digital-46", "digital-47"]),
    }
    for case, (question, expected) in pair.items():
        response = client.post(ROUTE, json={"question": question})
        response.raise_for_status()
        body = response.json()
        assert {item["chunk_id"] for item in body["citations"]} == set(expected), case
        assert len(body["clauses"]) == (2 if case == "continuation" else 1), case

    question = ("Tài sản số là gì? Biểu phí chính thức của app Hoa Mây có mức phí rút hiện nay là 700000 đồng không?")
    partial_response = client.post(ROUTE, json={"question": question}).json()
    assert partial_response["status"] == "PARTIAL_EVIDENCE"
    assert [item["chunk_id"] for item in partial_response["citations"]] == ["digital-46"]
    assert partial_response["clauses"][1]["status"] == "NO_CANDIDATE_RETURNED"
    assert partial_response["clauses"][1]["reason"] == "SPECIFIC_TARIFF_NOT_INDEXED"
    assert partial_response["clauses"][1]["question"].startswith("Biểu phí")

    default = make_client(transport, enabled=False)
    assert default.post(ROUTE, json={"question": question}).status_code == 404
    assert ROUTE not in default.get("/openapi.json").json()["paths"]
    assert client.post(ROUTE, json={"question": "  "}).status_code == 422

    def unavailable(*args):
        raise OperationalError("query", None, RuntimeError("private driver diagnostic"))

    error = make_client(unavailable, enabled=True).post(ROUTE, json={"question": question})
    assert error.status_code == 503 and error.json()["code"] == "KNOWLEDGE_UNAVAILABLE"
    assert "private driver diagnostic" not in error.text and "citations" not in error.json()
    assert error.headers["cache-control"] == "no-store"

    answerable = [case for case in output if case["required"]]
    unavailable_cases = [case for case in output if not case["required"]]
    cross = [case for case in output if case["family"] == "multi_instrument"]
    metrics = {"questions": len(output), "complete": sum(not case["missing"] for case in answerable),
               "answerable": len(answerable), "complete_cross_document": sum(not case["missing"] for case in cross),
               "cross_document": len(cross), "recognized_no_evidence": sum(
                   case["response"]["status"] == "NO_EVIDENCE" for case in unavailable_cases),
               "no_evidence": len(unavailable_cases), "hard_negative_queries": sum(
                   bool(case["hard_negatives"]) for case in output), "outside_retrieval_citations": 0}
    return {"release": release["release"], "endpoint": ROUTE,
            "default_enabled": Settings.model_fields["agent_knowledge_preview"].default, "metrics": metrics,
            "checks": {"m04_and_control": True, "partial_response": True,
                       "unavailable_database": True, "explicit_opt_out_route_absent": True, "locked_manifest": True},
            "residual_case_ids": [case["query_id"] for case in output if case["missing"] or case["extras"]],
            "cases": output}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--psql", required=True)
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", default="56473")
    parser.add_argument("--db-user", default="postgres")
    parser.add_argument("--db-name", default="postgres")
    args = parser.parse_args()
    transport = partial(psql_query, [args.psql, "-h", args.host, "-p", args.port, "-U", args.db_user, "-d", args.db_name])
    result = evaluate(transport)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result["metrics"]))
    print("Residuals:", result["residual_case_ids"])
    metrics = result["metrics"]
    assert metrics["complete"] >= 23 and metrics["complete_cross_document"] >= 17
    assert metrics["recognized_no_evidence"] == 8 and metrics["outside_retrieval_citations"] == 0


if __name__ == "__main__":
    main()
