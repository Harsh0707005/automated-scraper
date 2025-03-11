import json

class AutomatePipeline:
    def process_item(self, item, spider):
        if self.first_item:
            self.first_item = False
        else:
            self.file.write(",\n\t")

        product = json.dumps(dict(item), indent=4, ensure_ascii=False)
        self.file.write(product)
        return item

    def open_spider(self, spider):
        self.file = open("products.json", "w", encoding="utf-8")
        self.file.write("[\n\t")
        self.first_item = True
    
    def close_spider(self, spider):
        self.file.write("\n]")
        self.file.close()