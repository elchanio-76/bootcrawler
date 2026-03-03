import unittest
from crawl import normalize_url, get_first_paragraph_from_html, get_heading_from_html, get_urls_from_html, get_images_from_html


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
        input_body = '<html><body><h1>Test Title</h1></body></html>'
        actual = get_heading_from_html(input_body)
        expected = "Test Title"
        self.assertEqual(actual, expected)

    def test_get_heading_from_html_h2_without_h1(self):
        input_body= '<html><body><h2>Test 2nd Level Title</h2></body></html>'
        actual = get_heading_from_html(input_body)
        expected = "Test 2nd Level Title"
        self.assertEqual(actual, expected)
        
    def test_get_heading_from_html_h1_after_p(self):
        input_body = '<html><body><p>This is a paragraph</p><h1>Test Title</h1></body></html>'
        actual = get_heading_from_html(input_body)
        expected = "Test Title"
        self.assertEqual(actual, expected)
    
    def test_get_heading_from_html_h1_after_h2(self):
        input_body = '<html><body><h2>This is a 2nd Level Title</h2><h1>Test Title</h1></body></html>'
        actual = get_heading_from_html(input_body)
        expected = "Test Title"
        self.assertEqual(actual, expected)
        
    def test_get_heading_from_html_no_heading(self):
        input_body= '<html><body>Test text</body></html>'
        actual = get_heading_from_html(input_body)
        expected = ""
        self.assertEqual(actual, expected)
        
    def test_get_first_paragraph_from_html_main_priority(self):
        input_body = '''<html><body>
            <p>Outside paragraph.</p>
            <main>
                <p>Main paragraph.</p>
            </main>
        </body></html>'''
        actual = get_first_paragraph_from_html(input_body)
        expected = "Main paragraph."
        self.assertEqual(actual, expected)
        
    def test_get_first_paragraph_from_html_without_main(self):
        input_body = '''<html><body>
            <p>First paragraph.</p>
            <p>Second paragraph.</p>
        </body></html>'''
        actual = get_first_paragraph_from_html(input_body)
        expected = "First paragraph."
        self.assertEqual(actual, expected)
        
    def test_get_first_paragraph_from_html_no_paragraph(self):
        input_body= '<html><body>Test text</body></html>'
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
        expected = ["https://crawler-test.com/blog/tuesday.html", "https://example.com/retrieve"]
        self.assertEqual(actual, expected)
        
    def test_get_multiple_urls_from_html_mixed_missing_href(self):
        input_url = "https://crawler-test.com"
        input_body = '<html><body><a href="/blog/tuesday.html">blog link</a><a "https://example.com/retrieve"<span>Boot.dev</span></a></body></html>'
        actual = get_urls_from_html(input_body, input_url)
        expected = ["https://crawler-test.com/blog/tuesday.html"]
        self.assertEqual(actual, expected)
        
    def test_get_urls_from_html_no_urls(self):
        input_url = "https://crawler-test.com"
        input_body = '<html><body><span>Boot.dev</span></body></html>'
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
        expected = ["https://crawler-test.com/logo.png", "https://www.example.com/logo2.png"]
        self.assertEqual(actual, expected)
        
    def test_get_images_from_html_no_images(self):
        input_url = "https://crawler-test.com"
        input_body = '<html><body>no images here, move along</body></html>'
        actual = get_images_from_html(input_body, input_url)
        expected = []
        self.assertEqual(actual, expected)
        
    def test_get_multiple_images_from_html_mixed_missing_src(self):
        input_url = "https://crawler-test.com"
        input_body = '<html><body><img src="/logo.png" alt="Logo"><img "https://www.example.com/logo2.png" alt="Logo2"></body></html>'
        actual = get_images_from_html(input_body, input_url)
        expected = ["https://crawler-test.com/logo.png"]
        self.assertEqual(actual, expected)

if __name__ == "__main__":
    unittest.main()