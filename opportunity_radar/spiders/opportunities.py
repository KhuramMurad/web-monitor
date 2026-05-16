from __future__ import annotations

import json

import scrapy

from opportunity_radar.items import OpportunityItem
from opportunity_radar.sources import SOURCES
from opportunity_radar.utils import absolute_url, looks_like_opportunity, normalize_space, parse_deadline, same_site


class OpportunitiesSpider(scrapy.Spider):
    name = "opportunities"
    allowed_domains = []
    custom_settings = {
        "CLOSESPIDER_ITEMCOUNT": 200,
    }

    def __init__(self, data_dir="data", *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.data_dir = data_dir
        self.source_count = len(SOURCES)
        self.failed_sources = []

    def start_requests(self):
        for source in SOURCES:
            yield scrapy.Request(
                source["url"],
                callback=self.parse_source,
                errback=self.mark_failed,
                cb_kwargs={"source": source},
                dont_filter=True,
            )

    async def start(self):
        for request in self.start_requests():
            yield request

    def mark_failed(self, failure):
        request = failure.request
        source = request.cb_kwargs.get("source", {})
        self.failed_sources.append(
            {
                "name": source.get("name", request.url),
                "url": request.url,
                "reason": failure.value.__class__.__name__,
            }
        )

    def parse_source(self, response, source):
        parser = getattr(self, f"parse_{source.get('parser')}", None)
        if parser:
            yield from parser(response, source)
            return

        yield from self.parse_generic_source(response, source)

    def parse_generic_source(self, response, source):
        page_text = normalize_space(" ".join(response.css("body ::text").getall()))
        deadline, confidence = parse_deadline(page_text)

        yield OpportunityItem(
            title=source["name"],
            organization=source.get("organization", source["name"]),
            type=source.get("type", "opportunity"),
            deadline=deadline,
            location="Remote / varies",
            eligibility="Students",
            tags=source.get("tags", []),
            url=response.url,
            source=source["name"],
            source_url=source["url"],
            deadline_confidence=confidence,
        )

        seen = set()
        for link in response.css("a"):
            title = normalize_space(" ".join(link.css("::text").getall()))
            href = link.attrib.get("href")
            url = absolute_url(response.url, href)
            if not title or url in seen or not same_site(response.url, url):
                continue
            if not looks_like_opportunity(f"{title} {url}"):
                continue
            seen.add(url)
            yield OpportunityItem(
                title=title[:180],
                organization=source.get("organization", source["name"]),
                type=source.get("type", "opportunity"),
                deadline=None,
                location="Remote / varies",
                eligibility="Students",
                tags=source.get("tags", []),
                url=url,
                source=source["name"],
                source_url=source["url"],
                deadline_confidence="unknown",
            )

    def parse_mlh_events(self, response, source):
        data_page = response.css("#app::attr(data-page)").get()
        if not data_page:
            yield from self.parse_generic_source(response, source)
            return

        try:
            payload = json.loads(data_page)
        except json.JSONDecodeError:
            yield from self.parse_generic_source(response, source)
            return

        events = payload.get("props", {}).get("upcomingEvents", [])
        for event in events:
            format_type = normalize_space(event.get("formatType") or "hackathon").title()
            region = normalize_space(event.get("region"))
            diversity_focus = event.get("customFields", {}).get("underserved_types") or []
            tags = [*source.get("tags", []), format_type]
            if region:
                tags.append(region)
            tags.extend(diversity_focus)

            deadline = (event.get("startsAt") or "")[:10] or None
            yield OpportunityItem(
                title=event.get("name"),
                organization=source.get("organization", source["name"]),
                type=source.get("type", "hackathon"),
                deadline=deadline,
                location=event.get("location") or "Remote / varies",
                eligibility=", ".join(diversity_focus) if diversity_focus else "Students",
                tags=tags,
                url=event.get("websiteUrl") or absolute_url(response.url, event.get("url")),
                source=source["name"],
                source_url=source["url"],
                deadline_confidence="high" if deadline else "unknown",
            )

    def parse_microsoft_students(self, response, source):
        cards = response.css(".careers-card-clickable")
        for card in cards:
            title = normalize_space(" ".join(card.css("h3::text").getall()))
            description = normalize_space(" ".join(card.css(".careers-description ::text").getall()))
            href = card.attrib.get("data-href")
            if not title or not href:
                continue
            tags = list(source.get("tags", []))
            if "phd" in title.lower() or "mba" in title.lower():
                tags.append("Graduate")
            if "explore" in title.lower() or "discovery" in title.lower():
                tags.append("Undergraduate")
            yield OpportunityItem(
                title=title,
                organization=source.get("organization", source["name"]),
                type=source.get("type", "internship"),
                deadline=None,
                location="Global / varies",
                eligibility=description[:240] or "Students",
                tags=tags,
                url=absolute_url(response.url, href),
                source=source["name"],
                source_url=source["url"],
                deadline_confidence="unknown",
            )

    def parse_github_pack(self, response, source):
        seen = set()
        offer_headings = response.css('h2[id^="offer_modal"]')
        for heading in offer_headings:
            title = normalize_space(" ".join(heading.css("::text").getall()))
            if not title or title in seen:
                continue
            seen.add(title)
            tags = list(source.get("tags", []))
            container = heading.xpath("ancestor::*[contains(@class, 'd-flex')][1]")
            tag_text = " ".join(container.css(".Label--small::text").getall())
            if "Cloud" in tag_text:
                tags.append("Cloud")
            yield OpportunityItem(
                title=title,
                organization=source.get("organization", source["name"]),
                type=source.get("type", "developer_credits"),
                deadline=None,
                location="Remote",
                eligibility="Verified students",
                tags=tags,
                url=response.url,
                source=source["name"],
                source_url=source["url"],
                deadline_confidence="unknown",
            )

        if not seen:
            yield from self.parse_generic_source(response, source)
