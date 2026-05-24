import scrapy


class GetQuotesSpider(scrapy.Spider):
    name = "get_quotes"
    allowed_domains = ["quotes.toscrape.com"]

    custom_settings = {
        'FEEDS': {
            'quote.json': {
                'format': 'json',
            }
        }
    }

    def parse(self, response):
        for quote in response.xpath("//div[@class='quote']"):
            yield {
                "author": quote.xpath("span/small/text()").get(),
                "quote": quote.xpath("span[@class='text']/text()").get()
            }

        next_page = response.xpath("//li[@class='next']/a/@href").get()

        if next_page:
            next_page_url = response.urljoin(next_page)
            yield scrapy.Request()
