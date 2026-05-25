import os
import sys
from pathlib import Path

from scrapy.crawler import CrawlerProcess
from scrapy.utils.project import get_project_settings

from homework.homework.spiders.get_authors import GetAuthorsSpider
from homework.homework.spiders.get_quotes import GetQuotesSpider

RESULTS_DIR = Path(__file__).parent


def main() -> None:
    try:
        settings = get_project_settings()

        process = CrawlerProcess(settings)

        process.crawl(
            GetAuthorsSpider,
        )

        process.crawl(
            GetQuotesSpider,
        )

        process.start()

    except KeyboardInterrupt:
        try:
            sys.exit(0)
        except SystemExit:
            os._exit(0)


if __name__ == "__main__":
    main()