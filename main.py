"""Main application entry pointfor asynchronous crawling"""

import sys
import time
from urllib.parse import urlparse
import asyncio
import aiohttp

from crawl import extract_page_data, normalize_url
from json_report import write_json_report

MAX_CONCURRENCY = 4
MAX_PAGES = 30


class AsyncCrawler:
    """Asynchronously crawl a website and extract data from each page"""

    def __init__(
        self,
        base_url: str,
        max_concurrency: int = MAX_CONCURRENCY,
        max_pages: int = MAX_PAGES,
    ):
        self.base_url = base_url
        self.base_domain = urlparse(self.base_url).netloc
        self.page_data = {}
        self.visited_urls = set()  # Track visited URLs separately
        self.lock = asyncio.Lock()
        self.max_concurrency = max_concurrency
        self.semaphore = asyncio.Semaphore(self.max_concurrency)
        self.session = None
        self.max_pages = max_pages
        self.should_stop = False
        self.all_tasks = set()

    async def __aenter__(self):
        self.session = aiohttp.ClientSession()
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.session.close()

    async def add_page_visit(self, normalized_url: str) -> bool:
        """
        Check if we should visit this page and mark it as visited
        Returns True if this is a new page to visit, False otherwise
        """
        if self.should_stop:
            return False

        async with self.lock:
            # Check if already visited
            if normalized_url in self.visited_urls:
                return False

            # Check if we've reached the limit of successfully extracted pages
            if len(self.page_data) >= self.max_pages:
                self.should_stop = True
                print("Maximum pages reached, stopping crawl")
                # Cancel all pending tasks
                for task in self.all_tasks:
                    task.cancel()
                return False

            # Mark as visited
            self.visited_urls.add(normalized_url)

        return True

    async def get_html(self, url: str) -> str:
        """Fetch the HTML content of a given URL"""

        headers = {
            "User-Agent": "Bootcrawler/1.0",
            "Accept": "text/html",
        }
        try:
            async with self.session.get(
                url, headers=headers, timeout=aiohttp.ClientTimeout(total=30)
            ) as response:
                response.raise_for_status()
                if not response.headers.get("content-type", "").startswith("text/html"):
                    raise ValueError("URL does not point to HTML content")
                return await response.text()

        except aiohttp.ClientError as e:
            print(f"Error fetching URL: {e}")
            return None

    async def crawl_page(self, current_url: str):
        """Asynchronously parse HTML and extract data
        Arguments:
        current_url: The URL to fetch and parse
        Returns: None
        """
        # Check if we should stop crawling
        if self.should_stop:
            return

        # Check if current URL is on the same domain as base_url FIRST
        if not current_url.startswith(self.base_url):
            return

        # Normalize URL after domain check
        norm_url = normalize_url(current_url)

        # Check if this is a new page, return early if already visited
        if not await self.add_page_visit(norm_url):
            return

        print(f"Crawling: {current_url}")

        # Use semaphore to limit concurrent requests
        async with self.semaphore:
            if self.should_stop:
                return

            try:
                html = await self.get_html(current_url)
            except ValueError as e:
                print(f"Skipping {current_url}: {e}")
                return

            if html is None:
                return

            # Extract page data
            extracted_data = extract_page_data(html, current_url)

            # Add page data to dictionary using lock for thread safety
            async with self.lock:
                self.page_data[norm_url] = extracted_data

                # Check if we just hit the limit after adding this page
                if len(self.page_data) >= self.max_pages:
                    self.should_stop = True
                    print("Maximum pages reached, stopping crawl")
                    # Cancel all pending tasks
                    for task in self.all_tasks:
                        task.cancel()

            print(f"Extracted data from {current_url}")

        # Check again if we should stop before spawning new tasks
        if self.should_stop:
            return

        # Extract new URLs from the page (outside semaphore to allow more concurrency)
        links = extracted_data["outgoing_links"]
        print(f"Links found on {current_url}: {len(links)} links")

        # Create tasks for each URL and add them to self.all_tasks
        tasks = []
        for link in links:
            if self.should_stop:
                break
            if link.startswith("/"):
                link = self.base_url + link
            if link.startswith(self.base_url):
                task = asyncio.create_task(self.crawl_page(link))
                self.all_tasks.add(task)
                tasks.append(task)

        # Wait for all child tasks to complete
        if tasks:
            await asyncio.gather(*tasks, return_exceptions=True)
            # Remove completed tasks from the set
            for task in tasks:
                self.all_tasks.discard(task)


async def crawl_site_async(base_url: str, max_concurrency: int, max_pages: int) -> dict:
    """Crawl a website and return a dictionary of page data"""
    start_time = time.time()
    async with AsyncCrawler(
        base_url, max_concurrency=max_concurrency, max_pages=max_pages
    ) as crawler:
        await crawler.crawl_page(base_url)
        page_data = crawler.page_data
    end_time = time.time()
    print(f"Crawling completed in {end_time - start_time:.2f} seconds")
    return page_data


async def main():
    """Main function, program entry point"""
    print("Hello from webcrawler!")

    if len(sys.argv) < 2:
        print("no website provided")
        sys.exit(1)

    if len(sys.argv) > 4:
        print("too many arguments provided")
        sys.exit(1)

    max_concurrency = MAX_CONCURRENCY
    max_pages = MAX_PAGES

    base_url = sys.argv[1]
    if len(sys.argv) >= 3 and sys.argv[2].isdigit():
        max_concurrency = int(sys.argv[2])

    if len(sys.argv) == 4 and sys.argv[3].isdigit():
        max_pages = int(sys.argv[3])

    print(f"starting crawl of: {base_url}")
    page_data = await crawl_site_async(
        base_url, max_concurrency=max_concurrency, max_pages=max_pages
    )

    print("CRAWL COMPLETE")
    print("SUMMARY STATS:")
    print(f"Pages crawled: {len(page_data)}")

    write_json_report(page_data, "report.json")
    print("Report written to report.json")

    """
    for data in page_data.values():
        print(f"URL: {data['url']}")
        print(f"Links: {data['outgoing_links']}")
        print(f"Images: {data['image_urls']}")
        print(f"Headings: {data['heading']}")
        print(f"Paragraphs: {data['first_paragraph']}")
        print("-" * 50)
    """


if __name__ == "__main__":
    asyncio.run(main())
