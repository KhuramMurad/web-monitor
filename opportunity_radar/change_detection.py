from __future__ import annotations

from datetime import date

from opportunity_radar.utils import content_hash, deadline_status, item_id, utc_now_iso, utc_run_id, utc_today


WATCHED_FIELDS = ("title", "deadline", "location", "eligibility", "tags", "url")


def changed_fields(current: dict, previous: dict) -> list[str]:
    changed = []
    for field in WATCHED_FIELDS:
        current_value = sorted(current.get(field) or []) if field == "tags" else current.get(field)
        previous_value = sorted(previous.get(field) or []) if field == "tags" else previous.get(field)
        if current_value != previous_value:
            changed.append(field)
    return changed


def classify_items(current_items: list[dict], previous_items: list[dict], today: date | None = None) -> list[dict]:
    previous_by_id = {item["id"]: item for item in previous_items if item.get("id")}
    checked_at = utc_today()
    classified = []

    for raw in current_items:
        item = dict(raw)
        item["id"] = item.get("id") or item_id(item.get("url", ""), item.get("title", ""))
        item["content_hash"] = item.get("content_hash") or content_hash(item)
        previous = previous_by_id.get(item["id"])

        if previous is None:
            item["first_seen"] = item.get("first_seen") or checked_at
            base_status = "new"
        else:
            item["first_seen"] = previous.get("first_seen") or checked_at
            item["changed_fields"] = changed_fields(item, previous)
            base_status = "updated" if item["changed_fields"] else "unchanged"

        item["last_seen"] = checked_at
        item.setdefault("changed_fields", [])
        item["status"] = deadline_status(item.get("deadline"), today=today) or base_status
        classified.append(item)

    return sorted(classified, key=lambda item: (item.get("deadline") or "9999-12-31", item.get("title") or ""))


def removed_items(current_items: list[dict], previous_items: list[dict]) -> list[dict]:
    current_ids = {item.get("id") for item in current_items}
    removed = []
    for previous in previous_items:
        previous_id = previous.get("id")
        if not previous_id:
            continue
        if previous_id not in current_ids:
            item = dict(previous)
            item["status"] = "removed"
            item["removed_at"] = utc_today()
            removed.append(item)
    return sorted(removed, key=lambda item: item.get("title") or "")


def summarize(
    items: list[dict],
    source_count: int = 0,
    failure_count: int = 0,
    removed_count: int = 0,
    run_id: str | None = None,
    runtime: str = "Local",
    zyte_job_id: str | None = None,
    zyte_project_id: str | None = None,
) -> dict:
    counts = {"new": 0, "updated": 0, "unchanged": 0, "closing_soon": 0, "expired": 0}
    for item in items:
        status = item.get("status") or "unchanged"
        counts[status] = counts.get(status, 0) + 1
    counts["removed"] = removed_count
    return {
        "run_id": run_id or utc_run_id(),
        "last_crawl": utc_today(),
        "last_crawl_at": utc_now_iso(),
        "items_checked": len(items),
        "sources": source_count,
        "failures": failure_count,
        "counts": counts,
        "runtime": runtime,
        "zyte": {
            "project_id": zyte_project_id,
            "job_id": zyte_job_id,
            "unit_count": 1 if runtime == "Zyte Scrapy Cloud" else None,
        },
    }
