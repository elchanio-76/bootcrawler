import unittest
from crawl import (
    normalize_url,
    get_first_paragraph_from_html,
    get_heading_from_html,
    get_urls_from_html,
    get_images_from_html,
    extract_page_data,
)


class TestCrawl(unittest.TestCase):
    def test_normalize_url(self):
        input_url = "https://www.boot.dev/blog/path"
        actual = normalize_url(input_url)
        expected = "www.boot.dev/blog/path"
        self.assertEqual(actual, expected)

    def test_normalize_url_with_slash(self):
        input_url = "https://www.boot.dev/blog/path/"
        actual = normalize_url(input_url)
        expected = "www.boot.dev/blog/path"
        self.assertEqual(actual, expected)

    def test_normalize_url_with_http(self):
        input_url = "http://www.boot.dev/blog/path"
        actual = normalize_url(input_url)
        expected = "www.boot.dev/blog/path"
        self.assertEqual(actual, expected)

    def test_normalize_url_with_http_and_slash(self):
        input_url = "http://www.boot.dev/blog/path/"
        actual = normalize_url(input_url)
        expected = "www.boot.dev/blog/path"
        self.assertEqual(actual, expected)

    def test_normalize_url_with_query_params(self):
        input_url = "https://www.boot.dev/blog/path?query=param"
        actual = normalize_url(input_url)
        expected = "www.boot.dev/blog/path"
        self.assertEqual(actual, expected)

    def test_normalize_url_with_query_params_and_http(self):
        input_url = "http://www.boot.dev/blog/path?query=param"
        actual = normalize_url(input_url)
        expected = "www.boot.dev/blog/path"
        self.assertEqual(actual, expected)

    def test_normalize_url_with_multiple_query_params(self):
        input_url = "https://www.boot.dev/blog/path?query=param&query2=param2"
        actual = normalize_url(input_url)
        expected = "www.boot.dev/blog/path"
        self.assertEqual(actual, expected)

    def test_normalize_url_with_multiple_query_params_and_http(self):
        input_url = "http://www.boot.dev/blog/path?query=param&query2=param2"
        actual = normalize_url(input_url)
        expected = "www.boot.dev/blog/path"
        self.assertEqual(actual, expected)

    def test_get_heading_from_html_basic(self):
        input_body = "<html><body><h1>Test Title</h1></body></html>"
        actual = get_heading_from_html(input_body)
        expected = "Test Title"
        self.assertEqual(actual, expected)

    def test_get_heading_from_html_h2_without_h1(self):
        input_body = "<html><body><h2>Test 2nd Level Title</h2></body></html>"
        actual = get_heading_from_html(input_body)
        expected = "Test 2nd Level Title"
        self.assertEqual(actual, expected)

    def test_get_heading_from_html_h1_after_p(self):
        input_body = (
            "<html><body><p>This is a paragraph</p><h1>Test Title</h1></body></html>"
        )
        actual = get_heading_from_html(input_body)
        expected = "Test Title"
        self.assertEqual(actual, expected)

    def test_get_heading_from_html_h1_after_h2(self):
        input_body = "<html><body><h2>This is a 2nd Level Title</h2><h1>Test Title</h1></body></html>"
        actual = get_heading_from_html(input_body)
        expected = "Test Title"
        self.assertEqual(actual, expected)

    def test_get_heading_from_html_no_heading(self):
        input_body = "<html><body>Test text</body></html>"
        actual = get_heading_from_html(input_body)
        expected = ""
        self.assertEqual(actual, expected)

    def test_get_first_paragraph_from_html_main_priority(self):
        input_body = """<html><body>
            <p>Outside paragraph.</p>
            <main>
                <p>Main paragraph.</p>
            </main>
        </body></html>"""
        actual = get_first_paragraph_from_html(input_body)
        expected = "Main paragraph."
        self.assertEqual(actual, expected)

    def test_get_first_paragraph_from_html_without_main(self):
        input_body = """<html><body>
            <p>First paragraph.</p>
            <p>Second paragraph.</p>
        </body></html>"""
        actual = get_first_paragraph_from_html(input_body)
        expected = "First paragraph."
        self.assertEqual(actual, expected)

    def test_get_first_paragraph_from_html_no_paragraph(self):
        input_body = "<html><body>Test text</body></html>"
        actual = get_heading_from_html(input_body)
        expected = ""
        self.assertEqual(actual, expected)

    def test_get_urls_from_html_absolute(self):
        input_url = "https://crawler-test.com"
        input_body = '<html><body><a href="https://crawler-test.com"><span>Boot.dev</span></a></body></html>'
        actual = get_urls_from_html(input_body, input_url)
        expected = ["https://crawler-test.com"]
        self.assertEqual(actual, expected)

    def test_get_urls_from_html_relative(self):
        input_url = "https://crawler-test.com"
        input_body = '<html><body><a href="/blog/tuesday.html"><span>Boot.dev</span></a></body></html>'
        actual = get_urls_from_html(input_body, input_url)
        expected = ["https://crawler-test.com/blog/tuesday.html"]
        self.assertEqual(actual, expected)

    def test_get_multiple_urls_from_html_mixed(self):
        input_url = "https://crawler-test.com"
        input_body = '<html><body><a href="/blog/tuesday.html">blog link</a><a href="https://example.com/retrieve"<span>Boot.dev</span></a></body></html>'
        actual = get_urls_from_html(input_body, input_url)
        expected = [
            "https://crawler-test.com/blog/tuesday.html",
            "https://example.com/retrieve",
        ]
        self.assertEqual(actual, expected)

    def test_get_multiple_urls_from_html_mixed_missing_href(self):
        input_url = "https://crawler-test.com"
        input_body = '<html><body><a href="/blog/tuesday.html">blog link</a><a "https://example.com/retrieve"<span>Boot.dev</span></a></body></html>'
        actual = get_urls_from_html(input_body, input_url)
        expected = ["https://crawler-test.com/blog/tuesday.html"]
        self.assertEqual(actual, expected)

    def test_get_urls_from_html_no_urls(self):
        input_url = "https://crawler-test.com"
        input_body = "<html><body><span>Boot.dev</span></body></html>"
        actual = get_urls_from_html(input_body, input_url)
        expected = []
        self.assertEqual(actual, expected)

    def test_get_images_from_html_relative(self):
        input_url = "https://crawler-test.com"
        input_body = '<html><body><img src="/logo.png" alt="Logo"></body></html>'
        actual = get_images_from_html(input_body, input_url)
        expected = ["https://crawler-test.com/logo.png"]
        self.assertEqual(actual, expected)

    def test_get_images_from_html_absolute(self):
        input_url = "https://crawler-test.com"
        input_body = '<html><body><img src="https://crawler-test.com/logo.png" alt="Logo"></body></html>'
        actual = get_images_from_html(input_body, input_url)
        expected = ["https://crawler-test.com/logo.png"]
        self.assertEqual(actual, expected)

    def test_get_multiple_images_from_html_mixed(self):
        input_url = "https://crawler-test.com"
        input_body = '<html><body><img src="/logo.png" alt="Logo"><img src="https://www.example.com/logo2.png" alt="Logo2"></body></html>'
        actual = get_images_from_html(input_body, input_url)
        expected = [
            "https://crawler-test.com/logo.png",
            "https://www.example.com/logo2.png",
        ]
        self.assertEqual(actual, expected)

    def test_get_images_from_html_no_images(self):
        input_url = "https://crawler-test.com"
        input_body = "<html><body>no images here, move along</body></html>"
        actual = get_images_from_html(input_body, input_url)
        expected = []
        self.assertEqual(actual, expected)

    def test_get_multiple_images_from_html_mixed_missing_src(self):
        input_url = "https://crawler-test.com"
        input_body = '<html><body><img src="/logo.png" alt="Logo"><img "https://www.example.com/logo2.png" alt="Logo2"></body></html>'
        actual = get_images_from_html(input_body, input_url)
        expected = ["https://crawler-test.com/logo.png"]
        self.assertEqual(actual, expected)

    def test_extract_page_data_basic(self):
        input_url = "https://crawler-test.com"
        input_body = """<html><body>
            <h1>Test Title</h1>
            <p>This is the first paragraph.</p>
            <a href="/link1">Link 1</a>
            <img src="/image1.jpg" alt="Image 1">
        </body></html>"""
        actual = extract_page_data(input_body, input_url)
        expected = {
            "url": "https://crawler-test.com",
            "heading": "Test Title",
            "first_paragraph": "This is the first paragraph.",
            "outgoing_links": ["https://crawler-test.com/link1"],
            "image_urls": ["https://crawler-test.com/image1.jpg"],
        }
        self.assertEqual(actual, expected)

    def test_extract_page_data_empty_body(self):
        input_url = "https://crawler-test.com"
        input_body = ""
        actual = extract_page_data(input_body, input_url)
        expected = {
            "url": "https://crawler-test.com",
            "heading": "",
            "first_paragraph": "",
            "outgoing_links": [],
            "image_urls": [],
        }
        self.assertEqual(actual, expected)

    def test_extract_page_data_no_heading(self):
        input_url = "https://crawler-test.com"
        input_body = """<html><body>
            <p>This is the first paragraph.</p>
            <a href="/link1">Link 1</a>
        </body></html>"""
        actual = extract_page_data(input_body, input_url)
        expected = {
            "url": "https://crawler-test.com",
            "heading": "",
            "first_paragraph": "This is the first paragraph.",
            "outgoing_links": ["https://crawler-test.com/link1"],
            "image_urls": [],
        }
        self.assertEqual(actual, expected)

    def test_extract_page_data_no_paragraph(self):
        input_url = "https://crawler-test.com"
        input_body = """<html><body>
            <h1>Test Title</h1>
            <div>No paragraph here</div>
            <a href="/link1">Link 1</a>
        </body></html>"""
        actual = extract_page_data(input_body, input_url)
        expected = {
            "url": "https://crawler-test.com",
            "heading": "Test Title",
            "first_paragraph": "",
            "outgoing_links": ["https://crawler-test.com/link1"],
            "image_urls": [],
        }
        self.assertEqual(actual, expected)

    def test_extract_page_data_no_links(self):
        input_url = "https://crawler-test.com"
        input_body = """<html><body>
            <h1>Test Title</h1>
            <p>This is the first paragraph.</p>
        </body></html>"""
        actual = extract_page_data(input_body, input_url)
        expected = {
            "url": "https://crawler-test.com",
            "heading": "Test Title",
            "first_paragraph": "This is the first paragraph.",
            "outgoing_links": [],
            "image_urls": [],
        }
        self.assertEqual(actual, expected)

    def test_extract_page_data_no_images(self):
        input_url = "https://crawler-test.com"
        input_body = """<html><body>
            <h1>Test Title</h1>
            <p>This is the first paragraph.</p>
            <a href="/link1">Link 1</a>
        </body></html>"""
        actual = extract_page_data(input_body, input_url)
        expected = {
            "url": "https://crawler-test.com",
            "heading": "Test Title",
            "first_paragraph": "This is the first paragraph.",
            "outgoing_links": ["https://crawler-test.com/link1"],
            "image_urls": [],
        }
        self.assertEqual(actual, expected)

    def test_extract_page_data_multiple_headings(self):
        input_url = "https://crawler-test.com"
        input_body = """<html><body>
            <h2>Second Level</h2>
            <h1>Main Title</h1>
            <h3>Third Level</h3>
            <p>First paragraph.</p>
        </body></html>"""
        actual = extract_page_data(input_body, input_url)
        expected = {
            "url": "https://crawler-test.com",
            "heading": "Main Title",
            "first_paragraph": "First paragraph.",
            "outgoing_links": [],
            "image_urls": [],
        }
        self.assertEqual(actual, expected)

    def test_extract_page_data_multiple_paragraphs(self):
        input_url = "https://crawler-test.com"
        input_body = """<html><body>
            <h1>Test Title</h1>
            <p>First paragraph.</p>
            <p>Second paragraph.</p>
            <p>Third paragraph.</p>
        </body></html>"""
        actual = extract_page_data(input_body, input_url)
        expected = {
            "url": "https://crawler-test.com",
            "heading": "Test Title",
            "first_paragraph": "First paragraph.",
            "outgoing_links": [],
            "image_urls": [],
        }
        self.assertEqual(actual, expected)

    def test_extract_page_data_absolute_urls(self):
        input_url = "https://crawler-test.com"
        input_body = """<html><body>
            <h1>Test Title</h1>
            <p>First paragraph.</p>
            <a href="https://example.com/page">External Link</a>
            <img src="https://cdn.example.com/image.png" alt="CDN Image">
        </body></html>"""
        actual = extract_page_data(input_body, input_url)
        expected = {
            "url": "https://crawler-test.com",
            "heading": "Test Title",
            "first_paragraph": "First paragraph.",
            "outgoing_links": ["https://example.com/page"],
            "image_urls": ["https://cdn.example.com/image.png"],
        }
        self.assertEqual(actual, expected)

    def test_extract_page_data_multiple_links(self):
        input_url = "https://crawler-test.com"
        input_body = """<html><body>
            <h1>Test Title</h1>
            <p>First paragraph.</p>
            <a href="/page1">Link 1</a>
            <a href="/page2">Link 2</a>
            <a href="https://external.com">External</a>
            <a href="/page3">Link 3</a>
        </body></html>"""
        actual = extract_page_data(input_body, input_url)
        expected = {
            "url": "https://crawler-test.com",
            "heading": "Test Title",
            "first_paragraph": "First paragraph.",
            "outgoing_links": [
                "https://crawler-test.com/page1",
                "https://crawler-test.com/page2",
                "https://external.com",
                "https://crawler-test.com/page3",
            ],
            "image_urls": [],
        }
        self.assertEqual(actual, expected)

    def test_extract_page_data_multiple_images(self):
        input_url = "https://crawler-test.com"
        input_body = """<html><body>
            <h1>Test Title</h1>
            <p>First paragraph.</p>
            <img src="/images/logo.png" alt="Logo">
            <img src="/images/banner.jpg" alt="Banner">
            <img src="https://cdn.example.com/photo.png" alt="Photo">
        </body></html>"""
        actual = extract_page_data(input_body, input_url)
        expected = {
            "url": "https://crawler-test.com",
            "heading": "Test Title",
            "first_paragraph": "First paragraph.",
            "outgoing_links": [],
            "image_urls": [
                "https://crawler-test.com/images/logo.png",
                "https://crawler-test.com/images/banner.jpg",
                "https://cdn.example.com/photo.png",
            ],
        }
        self.assertEqual(actual, expected)

    def test_extract_page_data_link_without_href(self):
        input_url = "https://crawler-test.com"
        input_body = """<html><body>
            <h1>Test Title</h1>
            <p>First paragraph.</p>
            <a>Invalid Link</a>
            <a href="/valid">Valid Link</a>
        </body></html>"""
        actual = extract_page_data(input_body, input_url)
        expected = {
            "url": "https://crawler-test.com",
            "heading": "Test Title",
            "first_paragraph": "First paragraph.",
            "outgoing_links": ["https://crawler-test.com/valid"],
            "image_urls": [],
        }
        self.assertEqual(actual, expected)

    def test_extract_page_data_image_without_src(self):
        input_url = "https://crawler-test.com"
        input_body = """<html><body>
            <h1>Test Title</h1>
            <p>First paragraph.</p>
            <img alt="No src image">
            <img src="/image.jpg" alt="Valid Image">
        </body></html>"""
        actual = extract_page_data(input_body, input_url)
        expected = {
            "url": "https://crawler-test.com",
            "heading": "Test Title",
            "first_paragraph": "First paragraph.",
            "outgoing_links": [],
            "image_urls": ["https://crawler-test.com/image.jpg"],
        }
        self.assertEqual(actual, expected)

    def test_extract_page_data_paragraph_in_main(self):
        input_url = "https://crawler-test.com"
        input_body = """<html><body>
            <p>Outside main paragraph.</p>
            <main>
                <p>Main section paragraph.</p>
            </main>
            <p>Another outside paragraph.</p>
        </body></html>"""
        actual = extract_page_data(input_body, input_url)
        expected = {
            "url": "https://crawler-test.com",
            "heading": "",
            "first_paragraph": "Main section paragraph.",
            "outgoing_links": [],
            "image_urls": [],
        }
        self.assertEqual(actual, expected)

    def test_extract_page_data_special_characters(self):
        input_url = "https://crawler-test.com"
        input_body = """<html><body>
            <h1>Test &amp; Title with "quotes" and &lt;special&gt; chars</h1>
            <p>Paragraph with &lt;html&gt; tags &amp; &copy; entities.</p>
            <a href="/path?a=1&amp;b=2">Link with &amp;</a>
        </body></html>"""
        actual = extract_page_data(input_body, input_url)
        expected = {
            "url": "https://crawler-test.com",
            "heading": 'Test & Title with "quotes" and <special> chars',
            "first_paragraph": "Paragraph with <html> tags & © entities.",
            "outgoing_links": ["https://crawler-test.com/path?a=1&b=2"],
            "image_urls": [],
        }
        self.assertEqual(actual, expected)

    def test_extract_page_data_empty_href_and_src(self):
        input_url = "https://crawler-test.com"
        input_body = """<html><body>
            <h1>Test Title</h1>
            <p>First paragraph.</p>
            <a href="">Empty href</a>
            <img src="" alt="Empty src">
            <a href="/valid">Valid</a>
        </body></html>"""
        actual = extract_page_data(input_body, input_url)
        expected = {
            "url": "https://crawler-test.com",
            "heading": "Test Title",
            "first_paragraph": "First paragraph.",
            "outgoing_links": ["https://crawler-test.com/valid"],
            "image_urls": [],
        }
        self.assertEqual(actual, expected)

    def test_extract_page_data_complex_nested_html(self):
        input_url = "https://crawler-test.com"
        input_body = """<html><head><title>Page Title</title></head><body>
            <header>
                <nav>
                    <h1>Site Title</h1>
                </nav>
            </header>
            <main>
                <article>
                    <h1>Article Title</h1>
                    <p>Article paragraph.</p>
                    <a href="/article1">Read more</a>
                    <img src="/article-thumb.jpg" alt="Thumb">
                </article>
            </main>
            <footer>
                <p>Footer text.</p>
            </footer>
        </body></html>"""
        actual = extract_page_data(input_body, input_url)
        expected = {
            "url": "https://crawler-test.com",
            "heading": "Site Title",
            "first_paragraph": "Article paragraph.",
            "outgoing_links": ["https://crawler-test.com/article1"],
            "image_urls": ["https://crawler-test.com/article-thumb.jpg"],
        }
        self.assertEqual(actual, expected)

    def test_extract_page_data_with_query_params_in_base_url(self):
        input_url = "https://crawler-test.com/page?q=search"
        input_body = """<html><body>
            <h1>Test Title</h1>
            <p>First paragraph.</p>
            <a href="/link">Link</a>
        </body></html>"""
        actual = extract_page_data(input_body, input_url)
        expected = {
            "url": "https://crawler-test.com/page?q=search",
            "heading": "Test Title",
            "first_paragraph": "First paragraph.",
            "outgoing_links": ["https://crawler-test.com/link"],
            "image_urls": [],
        }
        self.assertEqual(actual, expected)

    def test_extract_page_data_only_whitespace(self):
        input_url = "https://crawler-test.com"
        input_body = """   
        
            
        <html><body>   
            
            <h1>   </h1>
            
            <p>   </p>
            
        </body></html>   
        
        """
        actual = extract_page_data(input_body, input_url)
        expected = {
            "url": "https://crawler-test.com",
            "heading": "",
            "first_paragraph": "",
            "outgoing_links": [],
            "image_urls": [],
        }
        self.assertEqual(actual, expected)


if __name__ == "__main__":
    unittest.main()
