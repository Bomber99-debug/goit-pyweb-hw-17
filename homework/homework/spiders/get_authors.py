import scrapy
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent.parent.parent
RESULTS_DIR = BASE_DIR / 'results'

RESULTS_DIR.mkdir(exist_ok=True)

AUTHORS_FILE = RESULTS_DIR / "authors.json"


class GetAuthorsSpider(scrapy.Spider):
    name = "get_authors"
    allowed_domains = ["quotes.toscrape.com"]
    start_urls = ["https://quotes.toscrape.com"]
    custom_settings = {
        'FEEDS': {
            str(AUTHORS_FILE): {
                'format': 'json',
                'encoding': 'utf-8',
                'indent': 4,
                'overwrite': True,
                'ensure_ascii': False,
            }
        }
    }

    def __init__(self, output_file=None, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.visited_author_paths = set()

    def parse(self, response):

        for quote in response.xpath("//div[@class='quote']"):

            author_page = quote.xpath("span/a/@href").get()
            if author_page:
                if author_page in self.visited_author_paths:
                    continue

                self.visited_author_paths.add(author_page)

                author_link = response.urljoin(author_page)
                yield scrapy.Request(author_link, callback=self.parse_author)

        next_page = response.xpath("//li[@class='next']/a/@href").get()

        if next_page:
            next_page_url = response.urljoin(next_page)
            yield scrapy.Request(next_page_url)

    def parse_author(self, response):
        fullname = response.xpath("//h3[@class='author-title']/text()").get()
        born_date = response.xpath("//span[@class='author-born-date']/text()").get()
        born_location = response.xpath("//span[@class='author-born-location']/text()").get()
        description = response.xpath("//div[@class='author-description']/text()").get()

        yield {
            "fullname": fullname,
            "born_date": born_date,
            "born_location": born_location,
            "description": description.strip() if description else None,
        }
