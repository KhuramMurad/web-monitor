from datetime import date

from opportunity_radar.change_detection import classify_items, removed_items


def test_classifies_new_items():
    items = classify_items(
        [{"title": "AI Fellowship", "url": "https://example.com/ai", "deadline": "2026-12-01"}],
        [],
    )

    assert items[0]["status"] == "new"
    assert items[0]["first_seen"]
    assert items[0]["last_seen"]


def test_classifies_updated_items():
    previous = classify_items(
        [{"title": "AI Fellowship", "url": "https://example.com/ai", "deadline": "2026-12-01"}],
        [],
    )
    current = classify_items(
        [{"title": "AI Fellowship", "url": "https://example.com/ai", "deadline": "2026-12-15"}],
        previous,
    )

    assert current[0]["status"] == "updated"
    assert current[0]["first_seen"] == previous[0]["first_seen"]
    assert current[0]["changed_fields"] == ["deadline"]


def test_deadline_soon_overrides_base_status():
    items = classify_items(
        [{"title": "Hackathon", "url": "https://example.com/hack", "deadline": "2026-05-20"}],
        [],
        today=date(2026, 5, 16),
    )

    assert items[0]["status"] == "closing_soon"


def test_detects_removed_items():
    previous = classify_items(
        [
            {"title": "AI Fellowship", "url": "https://example.com/ai"},
            {"title": "Cloud Grant", "url": "https://example.com/cloud"},
        ],
        [],
    )
    current = classify_items(
        [{"title": "AI Fellowship", "url": "https://example.com/ai"}],
        previous,
    )

    removed = removed_items(current, previous)

    assert len(removed) == 1
    assert removed[0]["title"] == "Cloud Grant"
    assert removed[0]["status"] == "removed"
