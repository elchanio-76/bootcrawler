import sys
from crawl import extract_page_data, normalize_url
import time


def get_html(url: str) -> str:
    """Fetch the HTML content of a given URL"""
    import requests

    headers = {
        "User-Agent": "Bootcrawler/1.0",
        "Accept": "text/html",
    }
    try:
        response = requests.get(url, headers=headers)
        response.raise_for_status()
        if not response.headers.get("content-type", "").startswith("text/html"):
            raise ValueError("URL does not point to HTML content")

    except requests.exceptions.RequestException as e:
        print(f"Error fetching URL: {e}")
        return None

    return response.text


def crawl_page(base_url: str, current_url: str = None, page_data: dict = None):
    """Recursively parse HTML and extract data
    Arguments:
    base_url: The original URL to crawl
    current_url: The URL to fetch and parse
    page_data: Dictionary to store the extracted data
    Returns: None
    """
    if page_data is None:
        page_data = {}
    if current_url is None:
        current_url = base_url

    # Check if current URL is on the same domain as base_url
    if not current_url.startswith(base_url):
        return
    norm_url = normalize_url(current_url)

    if norm_url in page_data:
        return

    print(f"Crawling: {current_url}")

    try:
        html = get_html(current_url)
    except ValueError as e:
        print(f"Skipping {current_url}: {e}")
        return

    if html is None:
        return

    page_data[norm_url] = extract_page_data(html, current_url)

    print(f"Extracted data from {current_url}:")

    links = page_data[norm_url]["outgoing_links"]
    print(f"Links found on {current_url}: {links}")

    for link in links:
        if link.startswith("/"):
            link = base_url + link
        if link.startswith(base_url):
            time.sleep(5)  # Sleep 5 seconds to continue crawling
            crawl_page(base_url, link, page_data)


def main():
    """Main function, program entry point"""
    print("Hello from webcrawler!")

    if len(sys.argv) < 2:
        print("no website provided")
        sys.exit(1)

    if len(sys.argv) > 2:
        print("too many arguments provided")
        sys.exit(1)

    BASE_URL = sys.argv[1]
    print(f"starting crawl of: {BASE_URL}")
    page_data = {}
    print(crawl_page(BASE_URL, BASE_URL, page_data))

    print("CRAWL COMPLETE")
    print("SUMMARY STATS:")
    print(f"Pages crawled: {len(page_data)}")

    for url, data in page_data.items():
        print(f"URL: {page_data[url]['url']}")
        print(f"Links: {page_data[url]['outgoing_links']}")
        print(f"Images: {page_data[url]['image_urls']}")
        print(f"Headings: {page_data[url]['heading']}")
        print(f"Paragraphs: {page_data[url]['first_paragraph']}")
        print("-" * 50)

    sys.exit(0)


if __name__ == "__main__":
    main()
