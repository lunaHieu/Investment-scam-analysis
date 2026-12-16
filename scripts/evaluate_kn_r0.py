"""Replay the frozen KN corpus using PostgreSQL's R0 lexical baseline."""
import argparse
from hashlib import sha256
import json
import math
from pathlib import Path
import re
import subprocess
import sys


sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from eng01.infrastructure.knowledge_retrieval import (
    CITATION_VARIANTS, FOCUS_VARIANTS, OUTPUT_DEPTH, RANK_DEPTH, SCOPE_VARIANTS,
    fused_evidence, has_independent_supported_scope, missing_evidence_reason,
    read_release, retrieve, returned_hits,
)


def psql_query(command, statement, documents, queries):
    values = {"documents": documents, "queries": queries}
    # One pass keeps placeholder-looking text inside a JSON query value literal.
    sql = re.sub(r":(documents|queries)\b", lambda match: "'" + values[match[1]].replace("'", "''") + "'", statement)
    run = subprocess.run(
        [*command, "-X", "-A", "-t", "-q", "-v", "ON_ERROR_STOP=1", "--no-password"],
        input=("SET client_encoding = 'UTF8'; SET standard_conforming_strings = on;\n" + sql).encode("utf-8"),
        capture_output=True,
        timeout=45,
        check=False,
    )
    if run.returncode:
        raise RuntimeError(run.stderr.decode("utf-8", errors="replace").strip())
    return json.loads(run.stdout)


def cutoff_metrics(rows, threshold):
    answerable = [row for row in rows if row["required_chunk_ids"]]
    unanswerable = [row for row in rows if not row["required_chunk_ids"]]
    complete = sum(
        set(row["required_chunk_ids"]) <= {hit["chunk_id"] for hit in returned_hits(row, threshold)}
        for row in answerable
    )
    abstained = sum(
        not returned_hits(row, threshold)
        for row in unanswerable
    )
    return {
        "threshold": threshold,
        "complete_answerable": complete,
        "recognized_no_answer": abstained,
        "balanced_objective": (complete / len(answerable) + abstained / len(unanswerable)) / 2,
    }


def tune_threshold(rows):
    validation = [row for row in rows if row["split"] == "val"]
    scores = {hit["score"] for row in validation for hit in row["ranked"][:OUTPUT_DEPTH]}
    candidates = scores | {0.0, math.nextafter(max(scores, default=0.0), math.inf)}
    trials = [cutoff_metrics(validation, level) for level in sorted(candidates)]
    return max(trials, key=lambda trial: (trial["balanced_objective"], trial["threshold"])), trials


def dcg(grades):
    return sum((2**grade - 1) / math.log2(i + 2) for i, grade in enumerate(grades))


def score_rows(rows, threshold, relevance):
    for row in rows:
        required = set(row["required_chunk_ids"])
        ranked = row["ranked"]
        row["returned"] = returned_hits(row, threshold)
        if row.get("clause_rankings"):
            clauses = row["clause_rankings"]
            if row.get("abstention_reason") and not has_independent_supported_scope(clauses):
                clauses = [{**clause, "abstention_reason": row["abstention_reason"]} for clause in clauses]
            row["clause_coverage"] = fused_evidence({**row, "clause_rankings": clauses}, threshold)[1]
        final_ids = {hit["chunk_id"] for hit in row["returned"]}
        raw_top3 = {hit["chunk_id"] for hit in ranked[:OUTPUT_DEPTH]}
        raw_ids = {hit["chunk_id"] for hit in ranked}
        row["required_at_20"] = sorted(required & raw_ids)
        row["required_at_3_before_threshold"] = sorted(required & raw_top3)
        row["required_returned"] = sorted(required & final_ids)
        row["missing_required"] = sorted(required - final_ids)
        row["hard_negatives_returned"] = sorted(set(row["hard_negative_chunk_ids"]) & final_ids)
        row["outcome"] = (
            ("COMPLETE" if required <= final_ids else "PARTIAL" if required & final_ids else "MISSED")
            if required else ("FALSE_HIT" if final_ids else "CORRECT_MISS")
        )
        labels = relevance[row["query_id"]]
        actual_grades = [labels.get(hit["chunk_id"], 0) for hit in ranked[:10]]
        ideal_grades = sorted(labels.values(), reverse=True)[:10]
        row["ndcg_at_10"] = dcg(actual_grades) / dcg(ideal_grades) if required else None


def summarize(rows):
    positives = [row for row in rows if row["required_chunk_ids"]]
    negatives = [row for row in rows if not row["required_chunk_ids"]]
    return {
        "n_queries": len(rows),
        "n_answerable": len(positives),
        "n_no_answer": len(negatives),
        "any_required_raw_at_20": sum(bool(r["required_at_20"]) for r in positives),
        "macro_recall_at_20": sum(len(r["required_at_20"]) / len(r["required_chunk_ids"]) for r in positives) / len(positives),
        "mean_ndcg_at_10_answerable": sum(r["ndcg_at_10"] for r in positives) / len(positives),
        "first_ranked_correct": sum(
            bool(r["ranked"]) and r["ranked"][0]["chunk_id"] in r["required_chunk_ids"]
            for r in positives
        ),
        "first_returned_correct": sum(
            bool(r["returned"]) and r["returned"][0]["chunk_id"] in r["required_chunk_ids"]
            for r in positives
        ),
        "any_required_raw_at_3": sum(bool(r["required_at_3_before_threshold"]) for r in positives),
        "all_required_raw_at_3": sum(len(r["required_at_3_before_threshold"]) == len(r["required_chunk_ids"]) for r in positives),
        "any_required_returned": sum(bool(r["required_returned"]) for r in positives),
        "all_required_returned": sum(r["outcome"] == "COMPLETE" for r in positives),
        "no_answer_recognized": sum(r["outcome"] == "CORRECT_MISS" for r in negatives),
        "hard_negative_query_count": sum(bool(r["hard_negatives_returned"]) for r in rows),
        "complete_multi_evidence": sum(r["outcome"] == "COMPLETE" and len(r["required_chunk_ids"]) > 1 for r in positives),
        "n_multi_evidence": sum(len(r["required_chunk_ids"]) > 1 for r in positives),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("release", type=Path)
    parser.add_argument("output", type=Path)
    connection = parser.add_mutually_exclusive_group(required=True)
    connection.add_argument("--docker-container")
    connection.add_argument("--psql")
    parser.add_argument("--db-user", default="postgres")
    parser.add_argument("--db-name", default="postgres")
    parser.add_argument("--host")
    parser.add_argument("--port", type=int)
    parser.add_argument("--variant", choices=("baseline", "fold", *CITATION_VARIANTS), default="baseline")
    parser.add_argument("--confirmation", type=Path)
    args = parser.parse_args()

    command = (["docker", "exec", "-i", args.docker_container, "psql"]
               if args.docker_container else [args.psql])
    command.extend(["-U", args.db_user, "-d", args.db_name])
    if args.host:
        command.extend(["-h", args.host])
    if args.port:
        command.extend(["-p", str(args.port)])
    manifest, data = read_release(args.release, ("sources", "chunks", "queries", "qrels"))
    confirmation = None
    if args.confirmation:
        confirmation = json.loads((args.confirmation / "manifest.json").read_text(encoding="utf-8"))
        release_hash = sha256((args.release / "manifest.json").read_bytes()).hexdigest()
        if release_hash != confirmation["corpus_manifest_sha256"]:
            raise ValueError("Confirmation set belongs to another corpus")
        for name in ("queries", "qrels"):
            path = args.confirmation / f"{name}.jsonl"
            payload = path.read_bytes()
            if sha256(payload).hexdigest() != confirmation["files_sha256"][path.name]:
                raise ValueError(f"Confirmation hash mismatch: {path}")
            data[name].extend(json.loads(line) for line in payload.decode("utf-8").splitlines())
    ids = [query["query_id"] for query in data["queries"]]
    if len(ids) != len(set(ids)):
        raise ValueError("Repeated query ID across release and confirmation")
    results = retrieve(lambda *args: psql_query(command, *args), data, args.variant)
    rows = [{**q, **results["queries"][q["query_id"]]} for q in data["queries"]]
    if args.variant in ("guarded", *SCOPE_VARIANTS):
        for row in rows:
            row["abstention_reason"] = missing_evidence_reason(row["query"], args.variant)
    # Reuse the global score cutoff from the established clause variant so that
    # the benchmark comparison isolates decomposition and merging.
    validation_rows = [{k: v for k, v in row.items() if k != "clause_rankings"} for row in rows]
    winner, trials = tune_threshold(validation_rows if args.variant == "fusion" else rows)
    relevance = {r["query_id"]: {} for r in rows}
    for label in data["qrels"]:
        relevance[label["query_id"]][label["chunk_id"]] = label["relevance"]
    score_rows(rows, winner["threshold"], relevance)
    result = {
        "release": manifest["release"],
        "input_sha256": manifest["files_sha256"],
        "variant": args.variant,
        "confirmation_manifest": confirmation,
        "postgresql": results["postgresql"],
        "encoding": results["encoding"],
        "locale": results["locale"],
        "configuration": {
            "document": "simple FTS over title with instrument and article, plus editorial text",
            "query": "OR of distinct PostgreSQL simple lexemes",
            "accent_folding": args.variant != "baseline",
            "citation_priority": args.variant in CITATION_VARIANTS,
            "unsupported_source_gate": args.variant in ("guarded", *SCOPE_VARIANTS),
            "scope_hints": args.variant in SCOPE_VARIANTS,
            "closed_focus_filter": args.variant in FOCUS_VARIANTS,
            "implicit_intent_focus": args.variant in ("intent", "clause", "fusion"),
            "all_clauses_required_for_focus": args.variant in ("clause", "fusion"),
            "clause_rank_fusion": args.variant == "fusion",
            "ranker": "ts_rank_cd default weights and normalization",
            "candidate_filter": "effective_from <= as_of",
            "rank_depth": RANK_DEPTH,
            "output_depth": OUTPUT_DEPTH,
            "tie_break": "chunk ID collation C",
            "cutoff_objective": "mean of complete-answerable rate and correct-no-answer rate on val",
            "cutoff_tie_break": "higher threshold",
        },
        "threshold": winner,
        "validation_trials": trials,
        "metrics": {
            name: summarize(rows if name == "all" else [r for r in rows if r["split"] == name])
            for name in ("val", "holdout", "confirmation", "all")
            if name != "confirmation" or confirmation
        },
        "queries": rows,
    }
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"postgresql": result["postgresql"], "threshold": winner, "metrics": result["metrics"]}, indent=2))


if __name__ == "__main__":
    main()
