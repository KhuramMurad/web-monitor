import os


BOT_NAME = "opportunity_radar"

SPIDER_MODULES = ["opportunity_radar.spiders"]
NEWSPIDER_MODULE = "opportunity_radar.spiders"

ROBOTSTXT_OBEY = True
CONCURRENT_REQUESTS = 4
DOWNLOAD_DELAY = 1
AUTOTHROTTLE_ENABLED = True
AUTOTHROTTLE_START_DELAY = 1
AUTOTHROTTLE_MAX_DELAY = 8

DEFAULT_REQUEST_HEADERS = {
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "en",
}

ITEM_PIPELINES = {
    "opportunity_radar.pipelines.NormalizeOpportunityPipeline": 200,
    "opportunity_radar.pipelines.SnapshotPipeline": 800,
}

FEED_EXPORT_ENCODING = "utf-8"
LOG_LEVEL = "INFO"

# This project is designed for Zyte Scrapy Cloud. Zyte API is optional and is
# useful for protected or JavaScript-heavy pages. Enable it explicitly so local
# development still works without an API key:
#
#   OPPORTUNITY_RADAR_USE_ZYTE_API=1 ZYTE_API_KEY=... scrapy crawl opportunities
#
# On Scrapy Cloud, Zyte provides the API key through the platform.
if os.getenv("OPPORTUNITY_RADAR_USE_ZYTE_API") == "1":
    ADDONS = {
        "scrapy_zyte_api.Addon": 500,
    }
    ZYTE_API_TRANSPARENT_MODE = True
