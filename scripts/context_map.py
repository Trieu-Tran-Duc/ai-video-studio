"""Read one task/card mapping without scanning docs. Developer tool only."""
import argparse, csv
from pathlib import Path
root = Path(__file__).resolve().parents[1]
ap = argparse.ArgumentParser()
ap.add_argument("id")
args = ap.parse_args()
key = args.id.upper()
if key.startswith("P:"):
    pack = key[2:].lower()
    if not pack.replace("-", "").isalpha(): ap.error("invalid pack ID")
    card = root/"docs/packs"/(pack+".md") if pack!="facebook" else root/"docs/FACEBOOK_QA.md"
    if not card.is_file(): ap.error("unknown pack ID")
    print(card.relative_to(root))
elif key.startswith("R") and key[1:].isdigit():
    card = root / "docs" / "repos" / f"R{int(key[1:]):02d}.md"
    if not card.is_file():
        ap.error("unknown repo ID")
    print(card.relative_to(root))
else:
    with (root / "docs/TASK_MAP.tsv").open(encoding="utf-8") as f:
        matches = [row for row in csv.DictReader(f, delimiter="\t") if row["task"] == key]
    if len(matches) != 1:
        ap.error("unknown task ID")
    for k, v in matches[0].items():
        print(f"{k}: {v}")
