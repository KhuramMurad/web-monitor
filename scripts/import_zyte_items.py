from __future__ import annotations

import json
import sys
from argparse import ArgumentParser
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from opportunity_radar.history import persist_run


def main() -> None:
    parser = ArgumentParser(description="Import JSON Lines items from a Zyte Scrapy Cloud job.")
    parser.add_argument("jsonl_path")
    parser.add_argument("--job-id")
    args = parser.parse_args()

    jsonl_path = Path(args.jsonl_path)
    if not jsonl_path.exists():
        raise SystemExit(f"File not found: {jsonl_path}")

    items = []
    for line in jsonl_path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            items.append(json.loads(line))

    _, run = persist_run(items, ROOT / "data", job_id=args.job_id)
    job_suffix = f" from {args.job_id}" if args.job_id else ""
    print(f"Imported {len(items)} Zyte job items{job_suffix} into data/opportunities.json")
    print(f"Dashboard run ID: {run['run_id']}")


if __name__ == "__main__":
    main()
