from __future__ import annotations

from pathlib import Path

from itemadapter import ItemAdapter

from opportunity_radar.history import persist_run
from opportunity_radar.utils import content_hash, normalize_space


class NormalizeOpportunityPipeline:
    def process_item(self, item, spider):
        adapter = ItemAdapter(item)
        adapter["title"] = normalize_space(adapter.get("title"))
        adapter["organization"] = normalize_space(adapter.get("organization"))
        adapter["type"] = normalize_space(adapter.get("type") or "opportunity")
        adapter["deadline"] = normalize_space(adapter.get("deadline")) or None
        adapter["location"] = normalize_space(adapter.get("location") or "Unknown")
        adapter["eligibility"] = normalize_space(adapter.get("eligibility") or "Students")
        adapter["url"] = normalize_space(adapter.get("url"))
        adapter["source"] = normalize_space(adapter.get("source"))
        adapter["source_url"] = normalize_space(adapter.get("source_url"))
        adapter["tags"] = sorted(set(adapter.get("tags") or []))
        adapter["deadline_confidence"] = adapter.get("deadline_confidence") or "unknown"
        adapter["content_hash"] = content_hash(dict(adapter))
        return item


class SnapshotPipeline:
    def open_spider(self, spider):
        self.items = []
        self.data_dir = Path(getattr(spider, "data_dir", "data"))

    def process_item(self, item, spider):
        self.items.append(dict(ItemAdapter(item)))
        return item

    def close_spider(self, spider):
        persist_run(
            self.items,
            self.data_dir,
            source_count=getattr(spider, "source_count", 0),
            failure_count=len(getattr(spider, "failed_sources", [])),
            failed_sources=getattr(spider, "failed_sources", []),
        )
