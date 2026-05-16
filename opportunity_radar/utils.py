from __future__ import annotations

import hashlib
import json
import re
from datetime import date, datetime, timezone
from pathlib import Path
from urllib.parse import urljoin, urlparse

from dateutil import parser


KEYWORDS = (
    "scholarship",
    "internship",
    "fellowship",
    "grant",
    "hackathon",
    "student",
    "research",
    "summer",
    "deadline",
    "program",
    "opportunity",
)


def utc_today() -> str:
    return datetime.now(timezone.utc).date().isoformat()


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def utc_run_id() -> str:
    return datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")


def normalize_space(value: str | None) -> str:
    return re.sub(r"\s+", " ", value or "").strip()


def item_id(url: str, title: str) -> str:
    key = f"{url.strip().lower()}::{title.strip().lower()}"
    return hashlib.sha256(key.encode("utf-8")).hexdigest()[:16]


def content_hash(item: dict) -> str:
    watched = {
        "title": item.get("title"),
        "deadline": item.get("deadline"),
        "location": item.get("location"),
        "eligibility": item.get("eligibility"),
        "tags": sorted(item.get("tags") or []),
        "url": item.get("url"),
    }
    payload = json.dumps(watched, sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def looks_like_opportunity(text: str) -> bool:
    lowered = text.lower()
    return any(keyword in lowered for keyword in KEYWORDS)


def same_site(url: str, candidate: str) -> bool:
    source = urlparse(url)
    target = urlparse(candidate)
    if target.scheme and target.scheme not in {"http", "https"}:
        return False
    return not target.netloc or target.netloc == source.netloc


def absolute_url(base_url: str, href: str | None) -> str:
    return urljoin(base_url, href or "")


def parse_deadline(text: str) -> tuple[str | None, str]:
    patterns = [
        r"(?:deadline|apply by|applications? close|closes|due)[:\s-]+([A-Z][A-Za-z]+\s+\d{1,2},?\s+\d{4})",
        r"(?:deadline|apply by|applications? close|closes|due)[:\s-]+(\d{1,2}\s+[A-Z][A-Za-z]+\s+\d{4})",
        r"(?:deadline|apply by|applications? close|closes|due)[:\s-]+(\d{4}-\d{2}-\d{2})",
    ]
    for pattern in patterns:
        match = re.search(pattern, text, flags=re.IGNORECASE)
        if not match:
            continue
        try:
            parsed = parser.parse(match.group(1), fuzzy=True).date()
        except (ValueError, OverflowError):
            continue
        return parsed.isoformat(), "medium"
    return None, "unknown"


def deadline_status(deadline: str | None, today: date | None = None) -> str | None:
    if not deadline:
        return None
    today = today or datetime.now(timezone.utc).date()
    try:
        target = date.fromisoformat(deadline)
    except ValueError:
        return None
    days_left = (target - today).days
    if days_left < 0:
        return "expired"
    if days_left <= 14:
        return "closing_soon"
    return None


def read_json(path: Path, default):
    if not path.exists():
        return default
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, payload) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
