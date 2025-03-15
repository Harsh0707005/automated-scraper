
import scrapy


class AutomateItem(scrapy.Item):
    site_name = scrapy.Field()
    product_id= scrapy.Field()
    product_name = scrapy.Field()
    product_unique_id = scrapy.Field()
    product_brand_name = scrapy.Field()
    product_description = scrapy.Field()
    product_price = scrapy.Field()
    product_url = scrapy.Field()
    product_images = scrapy.Field()
    product_country = scrapy.Field()
    product_subcategory = scrapy.Field()
    product_category = scrapy.Field()
    website_logo = scrapy.Field()