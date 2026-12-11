"""Check the syllabus evidence table and report separately on unassessed items."""

import argparse
from collections import Counter
import csv
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
REVIEWS = ROOT / "docs" / "reviews"
COVERAGE = REVIEWS / "syllabus-coverage.csv"
STATUSES = {"充足", "一部充足", "言及のみ", "未掲載", "対象外"}
GRADES = {"4": "4610", "3": "4609", "2": "4927", "1": "4607"}
SOURCE_PAGES = {"4610": 1, "4609": 2, "4927": 2, "4607": 1, "4806": 2, "4606": 2}


def tally():
    with COVERAGE.open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))
    if not COVERAGE.read_bytes().startswith(b"\xef\xbb\xbf"):
        raise ValueError("syllabus coverage CSV is missing the UTF-8 BOM")
    identifiers = set()
    counters = {grade: Counter() for grade in GRADES}
    supplementary = 0
    for row in rows:
        ident = row["item_id"]
        grade = row["grade"]
        if grade not in GRADES or ident in identifiers:
            raise ValueError(f"Invalid grade or duplicate item ID: {ident}")
        identifiers.add(ident)
        source = re.fullmatch(r"md_(\d{4})\.pdf", row["source_document"])
        if not source or not row["official_item"] or not row["source_version"] or not row["required_level"]:
            raise ValueError(f"Missing source metadata: {ident}")
        source_id = source[1]
        if not 1 <= int(row["source_page"]) <= SOURCE_PAGES.get(source_id, 0):
            raise ValueError(f"Invalid source page: {ident}")
        status = row["coverage_status"]
        if status and status not in STATUSES:
            raise ValueError(f"Unknown coverage status {status}: {ident}")
        if status == "充足":
            episode = row["main_episode"]
            if not re.fullmatch(r"\d{3}", episode) or not 1 <= int(episode) <= 70:
                raise ValueError(f"Completed item lacks a valid episode: {ident}")
            if not (REVIEWS / f"{episode}-review.md").is_file():
                raise ValueError(f"Completed item lacks an episode review record: {ident}")
            if not row["explanation_evidence"] or not row["exercise_evidence"] or row["review_status"] != "PASS":
                raise ValueError(f"Completed item lacks explanation or exercise evidence: {ident}")
        if ident.startswith(f"JSA-L{grade}-") and GRADES[grade] == source_id:
            counters[grade][status or "未判定"] += 1
        elif ident.startswith(f"JSA-M{source_id}-") and source_id in {"4806", "4606"}:
            supplementary += 1
        else:
            raise ValueError(f"Item type and source conflict: {ident}")
    return counters, supplementary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--require-complete", action="store_true",
                        help="Fail unless all primary 4th–2nd grade source rows have evidence")
    args = parser.parse_args()
    try:
        counts, supplementary = tally()
    except (OSError, KeyError, ValueError) as exc:
        parser.exit(1, f"ERROR: {exc}\n")
    remaining = 0
    print("Official level-table rows as printed for each grade; matrix rows excluded.")
    for grade, status in counts.items():
        total = status.total()
        if not total:
            parser.exit(1, f"ERROR: no primary source rows for grade {grade}\n")
        remaining += total-status["充足"] if grade in {"4", "3", "2"} else 0
        details = " ".join(f"{key}={status[key]}" for key in
                           ("充足", "一部充足", "言及のみ", "未掲載", "対象外", "未判定"))
        print(f"{grade}級掲載行={total} {details}")
    print(f"補助マトリックス級別行={supplementary}")
    print(f"4〜2級レベル表の充足未確定行={remaining}")
    if args.require_complete and remaining:
        parser.exit(1, "Coverage gate incomplete.\n")


if __name__ == "__main__":
    main()
