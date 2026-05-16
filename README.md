# Student Opportunity Radar

A Zyte Scrapy Cloud-powered monitor for scholarships, internships, hackathons, student programs, grants, and developer credits. It crawls a small source list, normalizes opportunity data, detects new or changed listings, and can build a local static dashboard preview.

## What is included

- Zyte Scrapy Cloud deployment config
- Scheduled-spider-ready Scrapy project
- Optional Zyte API integration for harder pages
- Generic opportunity spider seeded from `opportunity_radar/sources.py`
- JSON snapshot storage in `data/opportunities.json`
- New, updated, unchanged, expired, and closing-soon status detection
- Crawl history snapshots in `data/history/`
- Zyte job/runtime status on the dashboard
- Static dashboard in `public/index.html`
- Weekly Markdown digest in `public/weekly-digest.md`

## Quick start

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
scrapy crawl opportunities
python scripts/build_dashboard.py
```

Open `public/index.html` in your browser.

## Useful commands

```bash
pytest
scrapy crawl opportunities -a data_dir=data
python scripts/build_dashboard.py
```

## Add sources

Edit `opportunity_radar/sources.py` and add a new entry:

```python
{
    "name": "Example Scholarship Page",
    "url": "https://example.edu/scholarships",
    "type": "scholarship",
    "organization": "Example University",
    "tags": ["Scholarship", "Undergraduate"],
}
```

The first spider is intentionally generic. It records the monitored source page itself and extracts same-site links that look opportunity-related. As the project grows, high-value sources can get custom parsers for cleaner titles, dates, eligibility, and locations.

## Zyte Scrapy Cloud path

This repo includes `scrapy.cfg` and `scrapinghub.yml`. After creating a Zyte Scrapy Cloud project, replace `000000` in `scrapinghub.yml` with your project ID, then deploy:

```bash
shub login
shub deploy
```

For the free-unit MVP, keep the source list small and run daily or weekly.
See `docs/zyte.md` for deployment and optional Zyte API mode.

## Student Pack workflow

Use your GitHub Student Developer Pack Zyte benefit like this:

```bash
make install
make zyte-login
make zyte-deploy PROJECT_ID=<PROJECT_ID>
make zyte-run PROJECT_ID=<PROJECT_ID>
```

After the run finishes in Zyte, import its items into the local dashboard:

```bash
make zyte-items JOB=<PROJECT_ID>/<SPIDER_ID>/<JOB_ID>
```
