import scrapy
from urllib.parse import urlparse
import json
from automate.items import AutomateItem
import sys
from pathlib import Path
import re


class AutomatedScraper(scrapy.Spider):
    name = "automate"

    start_urls = ["https://www.roddandgunn.com"]

    visited_links = set()

    custom_settings = {
        "PLAYWRIGHT_BROWSER_TYPE": "chromium",
        "PLAYWRIGHT_LAUNCH_OPTIONS": {"headless": True},
        "DOWNLOAD_HANDLERS": {"http": "scrapy_playwright.handler.ScrapyPlaywrightDownloadHandler",
                              "https": "scrapy_playwright.handler.ScrapyPlaywrightDownloadHandler"},
        "TWISTED_REACTOR": "twisted.internet.asyncioreactor.AsyncioSelectorReactor",
        "PLAYWRIGHT_DEFAULT_NAVIGATION_TIMEOUT": 30000,
        "CONCURRENT_REQUESTS": 10
    }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        with open("product_identifiers.json", "r") as f:
            self.identifiers = json.load(f)
        with open("country_data.json", "r") as f:
            self.country_data = json.load(f)
        open("product_urls.log", "w").close()
        open("discovered_urls.log", "w").close()


    async def parse(self, response):
        # Path("abc.html").write_text(response.url + response.text)
        async for scraped_item in self.is_product_page(response):
            yield scraped_item

        page_links = response.css("a::attr(href)").getall()
        self.visited_links.add(response.url.split("?")[0])
        with open("discovered_urls.log", "a") as f:
            f.write(response.url+ "\t"+ str(len(page_links)) + "\n")
        target_host = urlparse(response.url).netloc

        for link in page_links:
            direction_link = response.urljoin(link)
            link_host = urlparse(direction_link).netloc
            if direction_link.split("?")[0] not in self.visited_links and target_host == link_host:
                website_identifiers = self.identifiers.get(link_host, {})
                meta = {
                    "playwright": True,
                    "playwright_page_wait_until": "networkidle",
                } if website_identifiers.get("loads_with_js") else {}
                yield response.follow(direction_link, self.parse, meta=meta)

    async def is_product_page(self, response):
        netloc = urlparse(response.url).netloc
        if netloc not in self.identifiers:
            return 
        website_identifiers = self.identifiers[urlparse(response.url).netloc]

        try:
            if not (response.css(website_identifiers.get("product_page_validator", ""))):
                return
        except:
            return

        with open("product_urls.log", "a") as f:
            f.write(response.url + "\n")

        def clean_text(text):
            text = re.sub(r"<[^>]*>", "", text)
            text = re.sub(r"[{}]", "", text)
            text = " ".join(text.split())
            return text.strip()


        item = AutomateItem()

        item["site_name"] = website_identifiers["site_name"]
        item["product_url"] = eval(website_identifiers.get("product_url", ""))
        item["product_id"] = (eval(website_identifiers.get("product_id", ""))).split("?")[0]

        product_name = " ".join(
            sorted(set(" ".join(response.css(website_identifiers["product_name"]).getall()).split()))
        ).strip() if website_identifiers.get("product_name") else ""

        item["product_name"] = clean_text(product_name)


        product_unique_id_selector = website_identifiers.get("product_unique_id", "")
        if product_unique_id_selector != "":
            product_unique_id = response.css(product_unique_id_selector).getall()
            item["product_unique_id"] = "".join(product_unique_id).strip() if product_unique_id else ""
        else:
            item["product_unique_id"] = ""


        # item["product_brand_name"] = clean_text(
        #     (response.css(website_identifiers["product_brand_name"]).get(default="") or "").strip()
        #     if website_identifiers.get("product_brand_name") else ""
        # )

        item["product_description"] = clean_text(" ".join((
            "".join(response.css(website_identifiers["product_description"]).getall()).strip()
            if website_identifiers.get("product_description") else "").split()
        ))

        item["product_country"] = website_identifiers.get("product_country", "")

        def get_country_by_symbol(symbol):
            for country in self.country_data:
                if country.get("currency_symbol") == symbol:
                    return country
            return None

        def extract_price(text, country):
            match = re.search(r'([₹$€£¥])?\s*([\d\s,]*\.?\d+)\s*([₹$€£¥])?', text)
            if match:
                currency = match.group(1) or match.group(3) or ""
                if currency == "€":
                    price = match.group(2).replace(",", ".").replace(" ", "")
                else:
                    price = match.group(2).replace(",", "").replace(" ", "")
                expected_country = country
                if not currency:
                    currency = country["currency_symbol"]
                elif currency != country["currency_symbol"]:
                    expected_country = get_country_by_symbol(currency)

                return (f"{currency} {price}", expected_country)
            return ("", None)

        product_prices = list(set(response.css(website_identifiers.get("product_price", "")).getall()))
        product_price = ""

        for price in product_prices:
            if price.strip() and re.search(r'\d', price):
                product_price = price
                break

        item["product_price"], item["product_country"] = extract_price(product_price, website_identifiers.get("product_country", ""))

        item["product_images"] = list(set(
            [response.urljoin(img).split("?")[0] for img in response.css(website_identifiers["product_images"]).getall()]
            if website_identifiers.get("product_images") else []
        ))


        def extract_with_fallback(response, selector_or_value):
            if isinstance(selector_or_value, str) and "::" in selector_or_value:
                return (" ".join(" ".join(response.css(selector_or_value).getall()).split()).strip()).split(" ")[-1]
            return clean_text(selector_or_value)
        
        def get_numeric_price(price_str):
            price_str.replace("'", "")
            match = re.search(r'([\d\s,]*\.?\d+)', price_str)
            if match:
                try:
                    return float(match.group(1).replace(",", "").replace(" ", ""))
                except:
                    return 0.0
            return 0.0


        item["product_brand_name"] = extract_with_fallback(response, website_identifiers.get("product_brand_name", ""))

        item["product_category"] = extract_with_fallback(response, website_identifiers.get("product_category", ""))
        item["product_subcategory"] = extract_with_fallback(response, website_identifiers.get("product_subcategory", ""))

        favicon = response.css('link[rel="icon"]::attr(href), link[rel="shortcut icon"]::attr(href)').get()
        if favicon:
            item["website_logo"] = response.urljoin(favicon)
        else:
            item["website_logo"] = ""

        Path("abc.html").write_text(response.url + response.text)
        if (
            item["product_price"] != "" 
            and get_numeric_price(item["product_price"]) > 0
            and item["product_name"] != "" 
            and item["product_description"] != "" 
            and item["product_url"] != ""
        ):
            yield item 
        # yield item