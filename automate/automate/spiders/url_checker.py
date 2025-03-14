import scrapy
import csv
import re
from pathlib import Path

class UrlCheckerSpider(scrapy.Spider):
    name = "url_checker"
    
    custom_settings = {
        'DOWNLOAD_TIMEOUT': 15,
        'RETRY_ENABLED': False
    }
    
    def start_requests(self):
        with open("all_websites.csv", newline="", encoding="utf-8") as csvfile:
            reader = csv.reader(csvfile)
            for row in reader:
                url = row[3].strip()
                status = row[8].strip()
                if re.match(r'^(https?:\/\/)?([\w\.-]+)\.[a-z]{2,}$', url) and status=="Not strated":
                    if not url.startswith("http"):
                        url = "https://" + url
                    yield scrapy.Request(url=url, callback=self.parse, errback=self.handle_failure, dont_filter=True)

    def parse(self, response):
        if response.status == 200:
            with open("successful_urls.txt", "a", encoding="utf-8") as file:
                file.write(f"{response.url}\n")

    def handle_failure(self, failure):
        self.logger.error(f"Request failed: {failure.request.url}")
