from urllib.parse import urlparse, urljoin
from bs4 import BeautifulSoup


def normalize_url(url: str) -> str:
    parsed_url = urlparse(url)

    netloc = parsed_url.netloc.lstrip("/")
    path = parsed_url.path.rstrip("/")

    normalized_url = f"{netloc}{path}"

    return normalized_url


def get_heading_from_html(html: str) -> str:
    soup = BeautifulSoup(html, "html.parser")

    body = soup.find("body")
    if not body:
        return ""
    # Find first h1
    result = ""
    h1 = body.find("h1")
    if not h1:
        # Try h2
        h2 = body.find("h2")
        if not h2:
            return ""
        return h2.get_text().strip()

    return h1.get_text().strip()


def get_first_paragraph_from_html(html: str) -> str:
    soup = BeautifulSoup(html, "html.parser")

    # Find <main> tag in <body> and then the first <p> tag in main
    body = soup.find("body")
    if not body:
        return ""
    main = body.find("main")

    if not main:

        p = body.find("p")
        if p is None: 
            return ""

        text = p.get_text()

        return text.strip() # returns "" in case of whitespace-only paragraphs

    text = main.find("p").get_text()

    if text is None:
        return ""

    return text.strip()


def get_urls_from_html(html: str, base_url: str) -> list[str]:
    soup = BeautifulSoup(html, "html.parser")

    a_tags = soup.find_all("a")
    urls = []
    for tag in a_tags:
        url = tag.get("href")
        if not url:
            continue
        if url.startswith(base_url):
            urls.append(url)
        else:
            urls.append(urljoin(base=base_url, url=url))

    return urls


def get_images_from_html(html: str, base_url: str) -> list[str]:
    soup = BeautifulSoup(html, "html.parser")

    a_tags = soup.find_all("img")
    urls = []
    for tag in a_tags:
        url = tag.get("src")
        if not url:
            continue
        if url.startswith(base_url):
            urls.append(url)
        else:
            urls.append(urljoin(base=base_url, url=url))

    return urls

def get_base_url(url: str)->str:
    parsed_url = urlparse(url)

    scheme = parsed_url.scheme
    netloc = parsed_url.netloc
    path = parsed_url.path.rstrip("/")
    
    return f"{scheme}://{netloc}{path}"
    

def extract_page_data(html: str, page_url: str) -> dict:
    result = dict()
    base_url = get_base_url(page_url)
    result['url'] = page_url # Return the full input URL
    result['heading'] = get_heading_from_html(html)
    result['first_paragraph'] = get_first_paragraph_from_html(html)
    result['outgoing_links'] = get_urls_from_html(html, base_url)
    result['image_urls'] = get_images_from_html(html, base_url)
    
    return result
