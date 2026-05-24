import os
import sys

from scrapy.crawler import CrawlerProcess

from homework.homework.spiders.get_authors import GetAuthorsSpider


def main() -> None:
    try:

        process = CrawlerProcess()

        process.crawl(
            GetAuthorsSpider,
        )

        process.start

    except KeyboardInterrupt:
        try:
            sys.exit
        except SystemExit:
            os._exit(0)


if __name__ == "__main__":