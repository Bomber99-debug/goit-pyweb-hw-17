import scrapy
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent.parent.parent
RESULTS_DIR = BASE_DIR / 'results'

RESULTS_DIR.mkdir(exist_ok=True)

QUOTES_FILE = RESULTS_DIR / "quotes.json"

class GetQuotesSpider(scrapy.Spider):
    name = "get_quotes"
    allowed_domains = ["quotes.toscrape.com"]
    start_urls = ["https://quotes.toscrape.com"]
    custom_settings = {
        'FEEDS': {
            str(QUOTES_FILE): {
                'format': 'json',
                'encoding': 'utf-8',
                'indent': 4,
                'overwrite': True,
                'ensure_ascii': False,
            }
        }
    }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    def parse(self, response):
        for quote in response.xpath("//div[@class='quote']"):
            yield {
                "tags": quote.xpath("div[@class='tags']/a/text()").extract(),
                "author": quote.xpath("span/small/text()").get(),
                "quote": quote.xpath("span[@class='text']/text()").get()
            }

        next_page = response.xpath("//li[@class='next']/a/@href").get()

        if next_page:
            next_page_url = response.urljoin(next_page)
            yield scrapy.Request(next_page_url)
