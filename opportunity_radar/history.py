from __future__ import annotations

import os
from pathlib import Path

from opportunity_radar.change_detection import classify_items, removed_items, summarize
from opportunity_radar.utils import read_json, utc_now_iso, write_json


def zyte_context(job_id: str | None = None) -> dict:
    env_job_id = job_id or os.getenv("SHUB_JOBKEY")
    project_id = env_job_id.split("/", 1)[0] if env_job_id and "/" in env_job_id else os.getenv("PROJECT_ID")
    runtime = "Zyte Scrapy Cloud" if env_job_id else "Local"
    return {
        "runtime": runtime,
        "zyte_job_id": env_job_id,
        "zyte_project_id": project_id,
    }


def persist_run(
    items: list[dict],
    data_dir: Path,
    source_count: int = 0,
    failure_count: int = 0,
    failed_sources: list[dict] | None = None,
    job_id: str | None = None,
) -> tuple[list[dict], dict]:
    data_dir.mkdir(parents=True, exist_ok=True)
    current_path = data_dir / "opportunities.json"
    previous_items = read_json(current_path, [])

    classified = classify_items(items, previous_items)
    removed = removed_items(classified, previous_items)
    context = zyte_context(job_id)
    run = summarize(
        classified,
        source_count=source_count,
        failure_count=failure_count,
        removed_count=len(removed),
        **context,
    )
    run["failed_sources"] = failed_sources or []
    run["removed_items"] = removed[:50]

    write_json(current_path, classified)
    write_json(data_dir / "latest_run.json", run)

    history_dir = data_dir / "history"
    snapshot_id = run["run_id"]
    write_json(history_dir / f"{snapshot_id}.json", {"run": run, "items": classified, "removed_items": removed})

    crawl_history = read_json(data_dir / "crawl_history.json", [])
    crawl_history.append(
        {
            "run_id": snapshot_id,
            "last_crawl_at": run["last_crawl_at"],
            "runtime": run["runtime"],
            "zyte_job_id": run["zyte"]["job_id"],
            "items_checked": run["items_checked"],
            "counts": run["counts"],
            "failures": run["failures"],
        }
    )
    write_json(data_dir / "crawl_history.json", crawl_history[-30:])
    return classified, run
