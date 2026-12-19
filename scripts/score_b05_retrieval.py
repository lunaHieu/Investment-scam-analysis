"""Score a frozen B05 corpus overlay and labeled queries without running retrieval."""
import argparse
from collections import Counter, defaultdict
import csv
from datetime import date
from hashlib import sha256
import json
from math import log2
from pathlib import Path
import re
from statistics import mean
import unicodedata

STATUSES = {"FULL", "PARTIAL", "NO_EVIDENCE", "OOS"}
SPLITS = {"dev", "validation", "confirmation"}
INPUT_FILES = {"sources.jsonl", "chunks.jsonl", "gold.jsonl", "RIGHTS.md"}
PARENT_FILES = {"sources.jsonl", "chunks.jsonl", "manifest.json"}


def digest(path):
    return sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def read_rows(path):
    return [json.loads(line) for line in path.read_text("utf8").splitlines() if line.strip()]


def index(rows, key):
    out = {}
    for row in rows:
        value = row[key]
        if not isinstance(value, str) or not value or value in out:
            raise ValueError(f"Invalid or duplicate {key}: {value!r}")
        out[value] = row
    return out


def normalize(text):
    return " ".join(re.findall(r"\w+", unicodedata.normalize("NFC", text).casefold()))


def availability(chunk, as_of):
    if as_of < date.fromisoformat(chunk["effective_from"]):
        return "BEFORE_EFFECTIVE_DATE"
    if chunk.get("checked_as_of") and as_of > date.fromisoformat(chunk["checked_as_of"]):
        return "OUTSIDE_CHECKED_WINDOW"
    if chunk.get("effective_to") and as_of > date.fromisoformat(chunk["effective_to"]):
        return "AFTER_EFFECTIVE_DATE"
    return None


def load_locked(root):
    manifest = json.loads((root / "manifest.json").read_text("utf8"))
    if manifest["schema_version"] != 1 or manifest["digest_format"] != "SHA256_LF":
        raise ValueError("Unsupported manifest")
    if manifest["parent_release"] != "kn-uts-vlc-v1":
        raise ValueError("Unsupported parent corpus")
    parent = root.parent / "kn_uts_vlc_v1"
    for base, hashes, required in (
        (root, manifest["files_sha256"], INPUT_FILES),
        (parent, manifest["parent_files_sha256"], PARENT_FILES),
    ):
        if set(hashes) != required or any(digest(base / f) != hashes[f] for f in required):
            raise ValueError("Locked input hash mismatch")
    additions = read_rows(root / "sources.jsonl")
    if any(row["rights"] != "OFFICIAL_NORMATIVE_TEXT_EDITORIAL_SUMMARY" for row in additions):
        raise ValueError("Source outside benchmark rights scope")
    sources = index(read_rows(parent / "sources.jsonl") + additions, "source_id")
    chunks = index(read_rows(parent / "chunks.jsonl") + read_rows(root / "chunks.jsonl"), "chunk_id")
    if any(c["source_id"] not in sources or not c["official_locator"] for c in chunks.values()):
        raise ValueError("Chunk missing a source locator")
    gold = index(read_rows(root / "gold.jsonl"), "query_id")
    groups, questions = {}, set()
    for row in gold.values():
        split, group = row["split"], row["group_id"]
        text = normalize(row["question"])
        if not text or text in questions or split not in SPLITS or groups.setdefault(group, split) != split:
            raise ValueError("Duplicate question or group leakage")
        questions.add(text)
        clauses = index(row["clauses"], "clause_id")
        if not clauses:
            raise ValueError("Missing gold clauses")
        as_of = date.fromisoformat(row["as_of"])
        for clause in clauses.values():
            relevance, alternatives = clause["relevance"], clause["sufficient_sets"]
            if (any(type(grade) is not int or grade not in (0,1,2) for grade in relevance.values())
                    or any(key not in chunks for key in relevance)):
                raise ValueError("Invalid relevance labels")
            if any(not alt or len(set(alt)) != len(alt) or any(
                    relevance.get(key, 0) != 2 or availability(chunks[key], as_of)
                    for key in alt) for alt in alternatives):
                raise ValueError("Invalid or ineligible sufficient set")
            if bool(alternatives) == bool(clause["missing_reason"]):
                raise ValueError("Missing or conflicting clause labels")
        supported = sum(bool(c["sufficient_sets"]) for c in clauses.values())
        status = ("FULL" if supported == len(clauses) else "PARTIAL" if supported
                  else "OOS" if all(c["missing_reason"] == "OOS" for c in clauses.values())
                  else "NO_EVIDENCE")
        if row["answerability"] != status:
            raise ValueError("Inconsistent gold answerability")
    counts = {s: sum(v == s for v in groups.values()) for s in SPLITS}
    if manifest["query_count"] != len(gold) or manifest["group_counts"] != counts:
        raise ValueError("Invalid manifest counts")
    return manifest, gold, chunks


def enough(ids, alternatives):
    return any(set(alt) <= ids for alt in alternatives)


def dcg(grades):
    return sum((2**g - 1) / log2(i + 2) for i, g in enumerate(grades))


def score_case(row, prediction, chunks):
    declared = prediction["status"]
    by_clause = prediction["citations"]
    clauses = index(row["clauses"], "clause_id")
    order = list(dict.fromkeys(prediction["ranked_ids"]))
    citation_ids = {key for ids in by_clause.values() for key in ids}
    if declared not in STATUSES or set(by_clause) - clauses.keys() or len(citation_ids) > 3:
        raise ValueError("Invalid prediction status, clause or citation cap")
    if (set(order) | citation_ids) - chunks.keys():
        raise ValueError("Unknown candidate or citation")
    as_of = date.fromisoformat(row["as_of"])
    exclusions = {key: reason for key in sorted(set(order) | citation_ids)
                  if (reason := availability(chunks[key], as_of))}
    scores, recognized, links = [], 0, []
    for cid, clause in clauses.items():
        relevance = clause["relevance"]
        alternatives = clause["sufficient_sets"]
        ids = set(by_clause.get(cid, []))
        for key in sorted(ids):
            if key in exclusions:
                reason = exclusions[key]
            else:
                reason = None if relevance.get(key,0) == 2 else "NO_DIRECT_CLAUSE_SUPPORT"
            links.append({"clause_id":cid,"chunk_id":key,"reason":reason})
        direct = ids - exclusions.keys()
        covered = enough(direct, alternatives)
        recognized += int(covered)
        eligible = {key:g for key,g in relevance.items() if key not in exclusions
                    and not availability(chunks[key], as_of)}
        grades = [eligible.get(key,0) for key in order[:10]]
        ideal = dcg(sorted(eligible.values(),reverse=True)[:10])
        hit = [k for k,g in eligible.items() if g == 2]
        scores.append(dict(clause_id=cid, gold_answerable=bool(alternatives), supported=covered,
            gold_missing_reason=clause["missing_reason"], citation_ids=sorted(ids),
            recall10=len(set(hit) & set(order[:10]))/len(hit) if hit else None,
            recall20=len(set(hit) & set(order[:20]))/len(hit) if hit else None,
            sufficient20=enough(set(order[:20])-exclusions.keys(), alternatives) if alternatives else None,
            ndcg10=dcg(grades)/ideal if ideal else None))
    expected = row["answerability"]
    actual = ("FULL" if recognized == len(clauses) else "PARTIAL" if recognized
              else "OOS" if declared == "OOS" else "NO_EVIDENCE")
    reasons = []
    if expected != actual:
        reasons.append("SUPPORT_MISMATCH")
    if declared != actual:
        reasons.append("STATUS_WITHOUT_SUPPORT")
    if any(link["reason"] for link in links):
        reasons.append("INVALID_CITATION")
    if exclusions:
        reasons.append("INELIGIBLE_CANDIDATE")
    return dict(query_id=row["query_id"],group_id=row["group_id"],expected=expected,
                declared=declared,actual=actual,clauses=scores,citation_links=links,
                excluded=exclusions,false_full=declared=="FULL" and expected!="FULL",
                reasons=reasons)


def summarize(rows):
    def avg(values):
        present = [v for v in values if v is not None]
        return mean(present) if present else None

    clauses = [c for r in rows for c in r["clauses"]]
    links = [c for r in rows for c in r["citation_links"]]
    groups = defaultdict(list)
    for row in rows:
        groups[row["group_id"]].append(row)
    full = [r for r in rows if r["expected"] == "FULL"]
    return dict(query_count=len(rows),group_count=len(groups),
        by_expected=dict(Counter(r["expected"] for r in rows)),
        recall10=avg(c["recall10"] for c in clauses), recall20=avg(c["recall20"] for c in clauses),
        ndcg10=avg(c["ndcg10"] for c in clauses), sufficient20=avg(c["sufficient20"] for c in clauses),
        citation_precision=avg(c["reason"] is None for c in links),
        complete_support=avg(r["actual"] == r["declared"] == "FULL" and
                             not r["reasons"] for r in full),
        coverage=avg(r["actual"] in {"FULL","PARTIAL"} for r in full),
        abstention=avg(r["declared"] in {"NO_EVIDENCE","OOS"} for r in rows),
        false_full=sum(r["false_full"] for r in rows),
        false_full_groups=sum(any(r["false_full"] for r in group) for group in groups.values()),
        mismatches=[r["query_id"] for r in rows if r["reasons"]])


def score_locked(root, predictions, split):
    manifest, gold, chunks = load_locked(root)
    selected = {k:v for k,v in gold.items() if v["split"] == split}
    predicted = index(predictions["cases"], "query_id")
    if (predictions["release"] != manifest["release"] or
            predictions["manifest_sha256"] != digest(root/"manifest.json") or
            predictions["split"] != split or predicted.keys() != selected.keys()):
        raise ValueError("Prediction manifest, split or case coverage mismatch")
    results = [score_case(row,predicted[k],chunks) for k,row in selected.items()]
    return dict(release=manifest["release"],split=split,summary=summarize(results),cases=results)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("fixture", type=Path)
    parser.add_argument("--split", choices=sorted(SPLITS))
    parser.add_argument("--predictions", type=Path)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--csv", type=Path)
    args = parser.parse_args()
    if not args.predictions:
        if args.split or args.output or args.csv:
            parser.error("Scoring requires --predictions")
        result, _, _ = load_locked(args.fixture)
    else:
        if not args.split:
            parser.error("Scoring requires --split")
        result = score_locked(args.fixture,json.loads(args.predictions.read_text("utf8")),args.split)
    rendered = json.dumps(result,ensure_ascii=False,indent=2,allow_nan=False)+"\n"
    if args.output:
        args.output.write_text(rendered,"utf8")
    else:
        print(rendered,end="")
    if args.csv:
        columns = ("query_id","group_id","expected","declared","actual","false_full","reasons")
        with args.csv.open("w",newline="",encoding="utf-8-sig") as f:
            writer = csv.DictWriter(f,fieldnames=columns)
            writer.writeheader()
            for row in result["cases"]:
                writer.writerow({col:"|".join(row[col]) if col=="reasons" else row[col] for col in columns})


if __name__ == "__main__":
    main()
