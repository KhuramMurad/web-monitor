import scrapy


class OpportunityItem(scrapy.Item):
    title = scrapy.Field()
    organization = scrapy.Field()
    type = scrapy.Field()
    deadline = scrapy.Field()
    location = scrapy.Field()
    eligibility = scrapy.Field()
    tags = scrapy.Field()
    url = scrapy.Field()
    source = scrapy.Field()
    source_url = scrapy.Field()
    first_seen = scrapy.Field()
    last_seen = scrapy.Field()
    status = scrapy.Field()
    deadline_confidence = scrapy.Field()
    content_hash = scrapy.Field()
