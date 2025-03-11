import scrapy
from urllib.parse import urlparse
import json
from automate.items import AutomateItem
import sys
from pathlib import Path


class AutomatedScraper(scrapy.Spider):
    name = "automate"

    start_urls = ["https://www.maybelline.com"]

    visited_links = set()

    custom_settings = {
        "PLAYWRIGHT_BROWSER_TYPE": "chromium",
        "PLAYWRIGHT_LAUNCH_OPTIONS": {"headless": True},
        "DOWNLOAD_HANDLERS": {"http": "scrapy_playwright.handler.ScrapyPlaywrightDownloadHandler",
                              "https": "scrapy_playwright.handler.ScrapyPlaywrightDownloadHandler"},
        "TWISTED_REACTOR": "twisted.internet.asyncioreactor.AsyncioSelectorReactor",
        "PLAYWRIGHT_DEFAULT_NAVIGATION_TIMEOUT": 60000,
        "CONCURRENT_REQUESTS": 50
    }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        with open("product_identifiers.json", "r") as f:
            self.identifiers = json.load(f)
        open("product_urls.log", "w").close()
        open("discovered_urls.log", "w").close()

    async def parse(self, response):

        async for scraped_item in self.is_product_page(response):
            yield scraped_item

        page_links = response.css("a::attr(href)").getall()
        self.visited_links.add(response.url)
        with open("discovered_urls.log", "a") as f:
            f.write(response.url+ "\t"+ str(len(page_links)) + "\n")
        target_host = urlparse(response.url).netloc

        for link in page_links:
            direction_link = response.urljoin(link)
            link_host = urlparse(direction_link).netloc
            if direction_link not in self.visited_links and target_host == link_host:
                website_identifiers = self.identifiers.get(link_host, {})
                meta = {
                    "playwright": True,
                    "playwright_page_wait_until": "networkidle",
                    # "playwright_page_function": self.infinite_scroll
                } if website_identifiers.get("loads_with_js") else {}
                yield response.follow(direction_link, self.parse, meta=meta)

    # async def infinite_scroll(page):
    #     previous_height = await page.evaluate("document.body.scrollHeight")
    #     while True:
    #         await page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
    #         await page.wait_for_timeout(2000)
    #         new_height = await page.evaluate("document.body.scrollHeight")
    #         if new_height == previous_height:
    #             break
    #         previous_height = new_height

    async def is_product_page(self, response):
        netloc = urlparse(response.url).netloc
        if netloc not in self.identifiers:
            return 
        website_identifiers = self.identifiers[urlparse(response.url).netloc]

        if not (response.css(website_identifiers.get("product_page_validator", ""))):
            return

        with open("product_urls.log", "a") as f:
            f.write(response.url + "\n")

        item = AutomateItem()

        item["site_name"] = website_identifiers["site_name"]
        item["product_url"] = eval(website_identifiers.get("product_url", ""))
        item["product_id"] = eval(website_identifiers.get("product_id", ""))

        item["product_name"] = (
            (response.css(website_identifiers["product_name"]).get(default="") or "").strip()
            if website_identifiers.get("product_name") else ""
        )

        item["product_unique_id"] = (
            (response.css(website_identifiers["product_unique_id"]).get(default="") or "").strip()
            if website_identifiers.get("product_unique_id") else ""
        )

        item["product_brand_name"] = (
            (response.css(website_identifiers["product_brand_name"]).get(default="") or "").strip()
            if website_identifiers.get("product_brand_name") else ""
        )

        item["product_description"] = (
            "".join(response.css(website_identifiers["product_description"]).getall()).strip()
            if website_identifiers.get("product_description") else ""
        )

        item["product_price"] = (
            "".join(list(set(response.css(website_identifiers["product_price"]).getall()))).strip()
            if website_identifiers.get("product_price") else ""
        )

        item["product_images"] = (
            [response.urljoin(img) for img in response.css(website_identifiers["product_images"]).getall()]
            if website_identifiers.get("product_images") else []
        )

        item["product_country"] = website_identifiers.get("product_country", "")

        def extract_with_fallback(response, selector_or_value):
            if isinstance(selector_or_value, str) and "::" in selector_or_value:
                return response.css(selector_or_value).get(default="").strip()
            return selector_or_value

        item["product_category"] = extract_with_fallback(response, website_identifiers.get("product_category", ""))
        item["product_subcategory"] = extract_with_fallback(response, website_identifiers.get("product_subcategory", ""))
        Path("abc.html").write_text(item["product_id"] + response.text)
        yield item 
