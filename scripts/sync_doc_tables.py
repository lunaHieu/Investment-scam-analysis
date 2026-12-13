"""Regenerate Markdown views of documentation CSV trackers; standard library only."""
import argparse
import csv
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TRACKERS = (
    ROOT / "docs/planning/BACKLOG.csv",
    ROOT / "docs/baseline/ACCEPTANCE_TRACKER.csv",
    ROOT / "docs/baseline/CLAIM_REGISTER.csv",
)


def markdown(source: Path) -> str:
    with source.open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.reader(stream))
    width = len(rows[0])
    if any(len(row) != width for row in rows):
        raise ValueError(f"Inconsistent CSV columns: {source.name}")

    def row(values: list[str]) -> str:
        cells = [escape(v.strip(), quote=False).replace("|", "&#124;").replace("\r\n", "\n").replace("\n", "<br>") for v in values]
        return "| " + " | ".join(cells) + " |"

    body = "\n".join([row(rows[0]), row(["---"] * width), *[row(values) for values in rows[1:]]])
    return (f"# {source.stem}\n\n"
            f"> Bản xem Markdown của [{source.name}](<{source.name}>). "
            "CSV là nguồn theo dõi; cập nhật CSV rồi chạy `python scripts/sync_doc_tables.py` từ gốc repo.\n\n"
            f"{body}\n")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Fail if any Markdown view differs from its CSV")
    args = parser.parse_args()
    stale = []
    for source in TRACKERS:
        target = source.with_suffix(".md")
        expected = markdown(source)
        if args.check:
            if not target.exists() or target.read_text(encoding="utf-8") != expected:
                stale.append(str(target.relative_to(ROOT)))
        else:
            target.write_text(expected, encoding="utf-8", newline="\n")
    if stale:
        print("Outdated Markdown views: " + ", ".join(stale))
        return 1
    print("3 documentation tables are synchronized.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
