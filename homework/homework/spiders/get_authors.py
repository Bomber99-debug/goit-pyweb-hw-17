import scrapy


class GetAuthorsSpider(scrapy.Spider):
    name = "get_authors"
    allowed_domains = ["quotes.toscrape.com"]

    custom_settings = {
        'FEEDS': {
            'authors.json': {
                'format': 'json',
                'encoding': 'utf-8',
            }
        }
    }

    def __init__(self, output_file=None, *args, **kwargs):
        super().__init__(*args, **kwargs)

    def parse(self, response):

        for quote in response.xpath("//div[@class='quote']"):
            author_page = quote.xpath("span/a/@href").get()

            author_link = response.urljoin(author_page)
            yield scrapy.Request(author_link, callback=self.parse_author)

        next_page = response.xpath("//li[@class='next']/a/@href").get()

        if next_page:
            yield scrapy.Request(next_page)

    def parse_author(self, response):
        fullname = response.xpath("//h3[@class='author-title']/text()").get()
        born_date = response.xpath("//span[@class='author-born-date']/text()").get()

        yield {
            "fullname": fullname,
            "born_date": born_date,
        }
