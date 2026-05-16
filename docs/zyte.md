# Zyte Deployment Notes

This project is designed to run on Zyte Scrapy Cloud. The local dashboard is a preview; in Zyte, the spider job output is the main artifact.

## GitHub Student Developer Pack benefit

The GitHub Student Developer Pack includes Zyte Scrapy Cloud access. Current GitHub/Zyte pages describe the student offer as a free Scrapy Cloud unit with unlimited projects/requests, unlimited crawl time, and 120-day data retention. That is enough for this project if you keep it to one scheduled job at a time.

## Local development

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
scrapy crawl opportunities -a data_dir=data
python scripts/build_dashboard.py
```

Open `public/index.html` after building the dashboard.

## Deploy to Scrapy Cloud

1. Create a Scrapy Cloud project in the Zyte dashboard.
2. Copy the numeric project ID from the Zyte project URL.
3. Replace `000000` in `scrapinghub.yml`, or pass the ID directly.

```bash
shub login
shub deploy <PROJECT_ID>
```

Run the spider from the Zyte UI, or schedule it with:

```bash
shub schedule <PROJECT_ID>/opportunities -u 1
```

The `-u 1` flag uses your one Student Pack Scrapy Cloud unit.

You can also use the Makefile:

```bash
make zyte-login
make zyte-deploy PROJECT_ID=<PROJECT_ID>
make zyte-run PROJECT_ID=<PROJECT_ID>
```

## Bring Zyte results into the local dashboard

After a Zyte run finishes, copy the job ID or job URL from the Zyte UI. Job IDs look like `PROJECT/SPIDER/JOB`, for example `123456/1/1`.

```bash
shub items <JOB_ID> > data/zyte-items.jsonl
python scripts/import_zyte_items.py data/zyte-items.jsonl
python scripts/build_dashboard.py
```

Or:

```bash
make zyte-items JOB=<JOB_ID>
```

The import step preserves crawl history in `data/crawl_history.json` and writes
per-run snapshots to `data/history/`. The dashboard uses those files to show the
latest Zyte job ID, runtime, item counts, removed items, and recent runs.

## Optional Zyte API mode

For protected or JavaScript-heavy pages, enable Zyte API mode:

```bash
export ZYTE_API_KEY=your_api_key
export OPPORTUNITY_RADAR_USE_ZYTE_API=1
scrapy crawl opportunities
```

On Scrapy Cloud, set `OPPORTUNITY_RADAR_USE_ZYTE_API=1` in the job or spider environment/settings. Zyte provides the API key on Scrapy Cloud.

Do not commit your Zyte API key. Use `.env.example` as a template only.
