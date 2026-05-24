import json
import requests
from concurrent.futures import Future, ThreadPoolExecutor
from typing import Any
from bs4 import BeautifulSoup

JsonDict = dict[str, Any]


def get_page_soup(url: str) -> BeautifulSoup:
    response = requests.get(url, timeout=5)

    soup = BeautifulSoup(response.content, 'lxml')

    return soup


def extract_quotes_data(
        soup: BeautifulSoup,
):
    quote_blocks = soup.find_all('div', class_='quote')

    for quote_block in quote_blocks:
        quote_element = quote_block.find('span', class_="text")
        author_element = quote_block.find('small', class_='author')

        quote_data = {
            'quote': quote_element.text if quote_element else None,
            'author': author_element.text if author_element else None,
        }

        yield quote_data


def extract_author_urls(
        base_url: str,
        soup: BeautifulSoup,
) -> list[str]:
    quote_blocks = soup.find_all('div', class_='quote')

    author_urls = []

    for quote_block in quote_blocks:
        author_link = quote_block.find('a')

        author_path = author_link.get('href')

        author_url = base_url + author_path
        author_urls.append(author_url)

    return author_urls


def extract_author_data(author_url: str) -> dict[str, str]:
    author_soup = get_page_soup(author_url)

    fullname_element = author_soup.find('h3', class_='author-title')
    description_element = author_soup.find('div', class_='author-description')

    author_data = {
        'fullname': fullname_element.text if fullname_element else None,
        'description': description_element.text.strip() if description_element else None,
    }

    return author_data


def get_next_page_path(soup: BeautifulSoup) -> str | None:
    next_page_element = soup.find('li', class_='next')

    next_page_link = next_page_element.find('a')

    return next_page_link.get('href')


def dump_json(file_name: str, data: list[JsonDict]) -> None:
    with open(file_name, 'w', encoding='utf-8') as file:
        json.dump(data, file)


def main() -> None:
    base_url = 'https://quotes.toscrape.com'
    next_page_path = '/'

    all_quotes: list[JsonDict] = []
    all_authors: list[JsonDict] = []

    page_number = '1'

    author_futures: list[Future[dict[str, str]]] = []

    with ThreadPoolExecutor(max_workers=5) as executor:
        while next_page_path is not None:
            page_url = base_url + next_page_path
            soup = get_page_soup(page_url)

            print(f'Scrape page: {page_number}')

            for author_url in extract_author_urls(base_url, soup):
                author_futures.append(
                    executor.submit(extract_author_data, author_url)
                )

            for quote_data in extract_quotes_data(soup):
                all_quotes.append(quote_data)

            next_page_path = get_next_page_path(soup)

        for author_future in author_futures:
            all_authors.append(author_future.result())

    dump_json('quotes.json', all_quotes)
    dump_json('authors.json', all_authors)


if __name__ == '__main__':