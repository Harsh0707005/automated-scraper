import scrapy
from urllib.parse import urlparse
import json
from automate.items import AutomateItem
import sys
from pathlib import Path
import re


class AutomatedScraper(scrapy.Spider):
    name = "automate"

    start_urls = ["https://www.jaeger-lecoultre.com"]




    # start_urls = ['https://www.seikowatches.com/br-pt/', 'https://www.diptyqueparis.com/en_us', 'https://www.casio.com/ca-en/', 'https://www.tissotwatches.com/en-hk', 'https://www.seikowatches.com/tw-zh/', 'https://www.tissotwatches.com/de-at', 'https://www.casio.com/th/', 'https://www.casio.com/tw/', 'https://www.jaeger-lecoultre.com/gb-en', 'https://www.jaeger-lecoultre.com/cy-en', 'https://www.girard-perregaux.com/ch_en/', 'https://www.piaget.com/HR-en/', 'https://www.heinemann-shop.com/en/dtm/', 'https://www.jaeger-lecoultre.com/ru-en', 'https://www.casio.com/my/', 'https://www.heinemann-shop.com/en/szg/', 'https://www.piaget.com/GR-en/', 'https://www.seikowatches.com/latin-es/', 'https://www.tissotwatches.com/en-sg', 'https://www.casio.com/es/', 'https://www.girard-perregaux.com/hk_en/', 'https://www.piaget.com/SE-en/', 'https://www.jaeger-lecoultre.cn/cn-sc', 'https://www.piaget.com/LT-en/', 'https://www.heinemann-shop.com/en/ber/', 'https://www.seikowatches.com/uk-en/', 'https://www.piaget.com/IE-en/', 'https://www.piaget.com/HU-en/', 'https://www.piaget.com/RO-en/', 'https://www.casio.com/it/', 'https://www.seikowatches.com/sg-en/', 'https://www.seikowatches.com/it-it/', 'https://www.seikowatches.com/au-en/', 'https://www.seikowatches.com/jp-ja/', 'https://www.casio.com/hk/', 'https://www.tissotwatches.com/jp-jp', 'https://www.jaeger-lecoultre.com/kr-en', 'https://www.casio.com/za/', 'https://www.diptyqueparis.com/en_uk', 'https://www.jaeger-lecoultre.com/kw-en', 'https://www.girard-perregaux.com/usa_en/', 'https://www.casio.com/at/', 'https://www.seikowatches.com/dk-da/', 'https://www.casio.com/sg/', 'https://www.piaget.com/CN-en/', 'https://www.tissotwatches.com/es-mx', 'https://www.jaeger-lecoultre.com/us-en', 'https://www.piaget.com/SA-en/', 'https://www.piaget.com/BG-en/', 'https://www.casio.com/br/', 'https://www.jaeger-lecoultre.com/vn-en', 'https://www.girard-perregaux.com/uk_en/', 'https://www.seikowatches.com/nz-en/', 'https://www.heinemann-shop.com/en/ham/', 'https://www.tissotwatches.com/en-dk', 'https://www.jaeger-lecoultre.com/br-en', 'https://www.seikowatches.com/nl-nl/', 'https://www.piaget.com/RU-en/', 'https://www.piaget.com/US-en/', 'https://www.piaget.com/GB-en/', 'https://www.seikowatches.com/my-en/', 'https://www.seikowatches.com/id-id/', 'https://www.jaeger-lecoultre.com/sg-en', 'https://www.heinemann-shop.com/en/bud/', 'https://www.jaeger-lecoultre.com/tw-en', 'https://www.casio.com/kr/', 'https://www.seikowatches.com/middleeast-en/', 'https://www.seikowatches.com/fr-fr/', 'https://www.casio.com/nl/', 'https://www.girard-perregaux.com/row_eur_en/', 'https://www.girard-perregaux.com/zh_en/', 'https://www.seikowatches.com/pt-pt/', 'https://www.piaget.com/IT-en/', 'https://www.tissotwatches.com/en-gb', 'https://www.jaeger-lecoultre.com/mx-en', 'https://www.heinemann-shop.com/en/grz/', 'https://www.tissotwatches.com/fr-be', 'https://www.piaget.com/AU-en/', 'https://www.tissotwatches.com/en-us', 'https://www.tissotwatches.com/en-au', 'https://www.jaeger-lecoultre.com/ae-en', 'https://www.piaget.com/DE-en/', 'https://www.jaeger-lecoultre.com/jp-en', 'https://www.casio.com/us/', 'https://www.diptyqueparis.com/ja_jp', 'https://www.casio.co.uk/', 'https://www.casio.com/kh/', 'https://www.tissotwatches.com/de-de', 'https://www.jaeger-lecoultre.com/sa-en', 'https://www.piaget.com/CH-en/', 'https://www.piaget.com/FR-en/', 'https://www.piaget.com/LU-en/', 'https://www.seikowatches.com/ca-en/', 'https://www.piaget.com/HK-en/', 'https://www.diptyqueparis.com/en_hk', 'https://www.seikowatches.com/in-en/', 'https://www.casio.com/pt/', 'https://www.casio.com/id/', 'https://www.casio.com/fr/', 'https://www.piaget.com/ES-en/', 'https://www.diptyqueparis.com/en_eu', 'https://www.seikowatches.com/vn-vi/', 'https://www.heinemann-shop.com/en/blq/', 'https://www.jaeger-lecoultre.com/ch-en', 'https://www.piaget.com/BE-en/', 'https://www.piaget.com/NL-en/', 'https://www.piaget.com/CZ-en/', 'https://www.seikowatches.com/es-es/', 'https://www.seikowatches.com/ch-fr/', 'https://www.piaget.com/AE-en/', 'https://www.heinemann-shop.com/en/dus/', 'https://www.piaget.com/FI-en/', 'https://www.casio.com.cn/', 'https://www.girard-perregaux.com/jp_en/', 'https://www.piaget.com/KR-en/', 'https://www.jaeger-lecoultre.com/nz-en', 'https://www.tissotwatches.com/ko-kr', 'https://www.piaget.com/MC-en/', 'https://www.heinemann-shop.com/en/haj/', 'https://www.seikowatches.com/de-de/', 'https://www.tissotwatches.com/nl-nl', 'https://www.jaeger-lecoultre.com/my-en', 'https://www.jaeger-lecoultre.com/in-en', 'https://www.piaget.com/MT-en/', 'https://www.casio.com/in/', 'https://www.piaget.com/PL-en/', 'https://www.jaeger-lecoultre.com/mo-en', 'https://www.piaget.com/PT-en/', 'https://www.girard-perregaux.com/kr_en/', 'https://www.heinemann-shop.com/en/vie/', 'https://www.tissotwatches.com/en-fi', 'https://www.jaeger-lecoultre.com/eu-en', 'https://www.seikowatches.com/kr-ko/', 'https://www.seikowatches.com/be-fr/', 'https://www.piaget.com/SG-en/', 'https://www.seikowatches.com/hk-zh/', 'https://www.seikowatches.com/se-en/', 'https://www.casio.com/vn/', 'https://www.piaget.com/JP-en/', 'https://www.jaeger-lecoultre.com/ez-en', 'https://www.casio.com/de/', 'https://www.piaget.com/DK-en/', 'https://www.seikowatches.com/ph-en/', 'https://www.tissotwatches.com/en-my', 'https://www.piaget.com/SK-en/', 'https://www.tissotwatches.com/es-es', 'https://www.seikowatches.com/no-en/', 'https://www.seikowatches.com/th-th/', 'https://www.tissotwatches.com/en-ca', 'https://www.casio.com/ph/', 'https://www.piaget.com/AT-en/', 'https://www.seikowatches.com/tr-tr/', 'https://www.casio.com/jp/', 'https://www.heinemann-shop.com/en/fra/', 'https://www.seikowatches.com/us-en/', 'https://www.tissotwatches.com/it-it', 'https://www.jaeger-lecoultre.com/hk-en', 'https://www.casio.com/tr/', 'https://www.jaeger-lecoultre.com/th-en', 'https://www.casio.com/mx/', 'https://www.jaeger-lecoultre.com/ca-en', 'https://www.tissotwatches.com/en-no',  'https://www.jaeger-lecoultre.com/au-en']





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
        item["product_id"] = eval(website_identifiers.get("product_id", ""))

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