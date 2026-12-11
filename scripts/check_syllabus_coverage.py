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
# Ver.20150130.2, counting published entries and nonblank per-grade matrix cells.
LEVEL_ROWS = {"4": 45, "3": 91, "2": 103, "1": 88}
MATRIX_ROWS = {"1": 175, "2": 138, "3": 90}


def tally():
    with COVERAGE.open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))
    if not COVERAGE.read_bytes().startswith(b"\xef\xbb\xbf"):
        raise ValueError("syllabus coverage CSV is missing the UTF-8 BOM")
    identifiers = set()
    counters = {grade: Counter() for grade in GRADES}
    matrix_counts = {grade: Counter() for grade in ("1", "2", "3")}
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
        elif grade in matrix_counts and ident.startswith(f"JSA-M{source_id}-") and source_id in {"4806", "4606"}:
            matrix_counts[grade][status or "未判定"] += 1
        else:
            raise ValueError(f"Item type and source conflict: {ident}")
    for category, actual, expected in (
        ("level table", counters, LEVEL_ROWS),
        ("matrix", matrix_counts, MATRIX_ROWS),
    ):
        if {grade: counts.total() for grade, counts in actual.items()} != expected:
            raise ValueError(f"Official {category} inventory differs from the documented source version")
    return counters, matrix_counts


def review_progress():
    with (REVIEWS / "review-progress.csv").open(encoding="utf-8-sig", newline="") as stream:
        entries = list(csv.DictReader(stream))
    if [entry["episode"] for entry in entries] != [f"{n:03d}" for n in range(1, 71)]:
        raise ValueError("Expected one progress record per episode 001–070")
    for entry in entries:
        if entry["status"] != "PASS":
            continue
        for column in ("verification", "revision", "independent_review"):
            if not entry[column] or not (ROOT / entry[column]).is_file():
                raise ValueError(f"Episode {entry['episode']} lacks its {column} record")
    return sum(entry["status"] != "PASS" for entry in entries)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--require-complete", action="store_true",
                        help="Require syllabus evidence and independent PASS records for all articles")
    args = parser.parse_args()
    try:
        counts, matrix_counts = tally()
        pending_reviews = review_progress() if args.require_complete else None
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
    supplementary = sum(status.total() for status in matrix_counts.values())
    pending_matrix = sum(matrix_counts[g].total()-matrix_counts[g]["充足"] for g in ("2", "3"))
    print(f"補助マトリックス級別行={supplementary}、3・2級の充足未確定行={pending_matrix}")
    print(f"4〜2級レベル表の充足未確定行={remaining}")
    if args.require_complete:
        print(f"独立再レビューのPASS未確定話数={pending_reviews}")
        if remaining or pending_matrix or pending_reviews:
            parser.exit(1, "Coverage or independent reviews incomplete.\n")


if __name__ == "__main__":
    main()
