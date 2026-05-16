from __future__ import annotations

from pathlib import Path
import sys

from jinja2 import Environment, FileSystemLoader, select_autoescape


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from opportunity_radar.change_detection import summarize
from opportunity_radar.utils import read_json

DATA_DIR = ROOT / "data"
PUBLIC_DIR = ROOT / "public"
TEMPLATE_DIR = ROOT / "templates"


def main() -> None:
    items = read_json(DATA_DIR / "opportunities.json", [])
    run = read_json(DATA_DIR / "latest_run.json", summarize(items))
    crawl_history = read_json(DATA_DIR / "crawl_history.json", [])

    env = Environment(
        loader=FileSystemLoader(TEMPLATE_DIR),
        autoescape=select_autoescape(),
    )
    template = env.get_template("dashboard.html")

    PUBLIC_DIR.mkdir(exist_ok=True)
    (PUBLIC_DIR / "index.html").write_text(
        template.render(items=items, run=run, crawl_history=list(reversed(crawl_history[-8:]))),
        encoding="utf-8",
    )
    build_digest(items)


def build_digest(items: list[dict]) -> None:
    new_items = [item for item in items if item.get("status") == "new"]
    closing = [item for item in items if item.get("status") == "closing_soon"]
    lines = [
        "# Student Opportunity Radar - Weekly Digest",
        "",
        "## New This Week",
        "",
    ]
    lines.extend(format_item(item) for item in new_items[:20])
    if not new_items:
        lines.append("No new opportunities found this week.")
    lines.extend(["", "## Closing Soon", ""])
    lines.extend(format_item(item) for item in closing[:20])
    if not closing:
        lines.append("No tracked opportunities are closing within 14 days.")
    (PUBLIC_DIR / "weekly-digest.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def format_item(item: dict) -> str:
    deadline = item.get("deadline") or "deadline unknown"
    return f"- [{item.get('title')}]({item.get('url')}) - {deadline} - {item.get('source')}"


if __name__ == "__main__":
    main()
