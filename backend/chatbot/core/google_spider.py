import os
import scrapy
from readability import Document
import datetime
from bs4 import BeautifulSoup
from urllib.parse import quote, urlparse, parse_qs, urlunparse, urlencode, unquote
from twisted.internet.error import TimeoutError, TCPTimedOutError, DNSLookupError, ConnectionRefusedError

os.environ["TOKENIZERS_PARALLELISM"] = "false"

KEYWORD_CONTEXT_MAP = {
    "maitri": "related to ministry of shipping, waterways and ports",
    "sagarmala": "related to ministry of ports, shipping and waterways",
    "bharatmala": "related to ministry of road transport and highways",
    "udaan": "related to ministry of civil aviation",
    "samudrayaan": "related to ministry of earth sciences",
    "make in india": "related to ministry of commerce and industry",
    "startup india": "related to ministry of commerce and industry",
    "skill india": "related to ministry of skill development and entrepreneurship",
    "digital india": "related to ministry of electronics and IT",
}

MINISTRY_KEYWORDS = {
    "ministry of shipping, waterways and ports": [
        "shipping", "port", "waterway", "sagarmala", "maitri", "sagarmanthan", "sagar manthan"
    ],
    "ministry of road transport and highways": [
        "road", "highway", "bharatmala", "transport", "nhai", "road safety"
    ],
    "ministry of civil aviation": [
        "aviation", "udaan", "airport", "flight", "airways"
    ],
    "ministry of electronics and IT": [
        "digital", "it", "technology", "digital india", "computer", "cybersecurity"
    ],
    "ministry of commerce and industry": [
        "commerce", "industry", "make in india", "startup", "startup india", "export"
    ],
    "ministry of health and family welfare": [
        "health", "medical", "hospital", "ayushman bharat", "vaccine"
    ],
}

GENERIC_MINISTRY_TERMS = [
    "scheme", "initiative", "program", "policy",
    "government", "ministry", "department", "govt", "yojana"
]

DEFAULT_GENERIC_CONTEXT = "Indian government"

class GoogleSearchSpider(scrapy.Spider):
    name = "google_search"

    custom_settings = {
        'RETRY_ENABLED': False,
        'DOWNLOAD_TIMEOUT': 30,
        'LOG_LEVEL': 'INFO',
        'ROBOTSTXT_OBEY': False,
        'CONCURRENT_REQUESTS': 2,
        'DOWNLOAD_DELAY': 2
    }

    def __init__(self, keyword="web scraping", results_list=None, context_suffix=None, *args, **kwargs):
        keyword_lower = keyword.lower().strip()
        context = None

        self.search_query = f"{keyword} {context or ''} latest news".strip()

       
        # Use explicit context if provided
        if context_suffix is not None:
            context = context_suffix
        else:
            # Check predefined keyword-context mappings
            if keyword_lower in KEYWORD_CONTEXT_MAP:
                context = KEYWORD_CONTEXT_MAP[keyword_lower]
            else:
                # Check against ministry-specific keywords
                for ministry, keywords in MINISTRY_KEYWORDS.items():
                    if any(kw in keyword_lower for kw in keywords):
                        context = f"related to {ministry}"
                        break
                # Fallback to generic government context
                if not context and any(term in keyword_lower for term in GENERIC_MINISTRY_TERMS):
                    context = DEFAULT_GENERIC_CONTEXT

        self.search_query = f"{keyword} {context or ''} latest news".strip()
        print("query", self.search_query)
        encoded_keyword = quote(keyword)
        self.results = results_list if results_list is not None else []
        os.makedirs("results", exist_ok=True)

        self.priority_sites = {
            "mospi": f"https://www.mospi.gov.in/search/{encoded_keyword}", # Ministry of Statistics and Programme Implementation, India
            "imf": f"https://www.imf.org/en/Search#q={encoded_keyword}&sort=relevancy",
            "wits": f"https://wits.worldbank.org/search/EN/search.aspx?search_text={encoded_keyword}",
            # Add more authoritative sites here as needed
        }
    def parse_priority_site_search(self, response):
        """
        Parses the search result page of a high-priority site.
        This needs to be customized for each site's specific CSS selectors.
        """
        site_name = response.meta['site_name']
        self.logger.info(f"Parsing priority site search results for: {site_name}")
        links = []

        # --- CUSTOMIZE SELECTORS HERE ---
        if site_name == "mospi":
            # This is a placeholder selector; you must inspect the actual search results page.
            links = response.css('div.search-results-item a::attr(href)').getall()
        elif site_name == "imf":
            # IMF search results are often loaded via JavaScript. Scrapy might not get them.
            # You might need Selenium/Playwright for this, or check if they have a simpler HTML version.
            # Placeholder selector:
            links = response.css('div.result-row a.title::attr(href)').getall()
        elif site_name == "wits":
            links = response.css('table.search-results a::attr(href)').getall()
        # --- END CUSTOMIZATION ---

        if not links:
            self.logger.warning(f"No search result links found on priority site: {site_name}")
            return

        # Scrape content from the first few found links
        for link in links[:3]:
            # Ensure the link is absolute
            absolute_link = response.urljoin(link)
            yield scrapy.Request(
                url=absolute_link,
                callback=self.parse_content, # We can reuse the existing content parser
                meta={'source_engine': f"priority_{site_name}"},
                dont_filter=True
            )
            
    def start_requests(self):
        """
        Starts by scraping high-priority sites. Uses deferred chaining for fallback.
        """
        self.logger.info("--- Starting Prioritized Search Phase ---")
        requests = []
        for site_name, url in self.priority_sites.items():
            requests.append(scrapy.Request(
                url,
                callback=self.parse_priority_site_search,
                errback=self.handle_failure,
                meta={'site_name': site_name}
            ))
        
        # When all priority requests are done, trigger the fallback check
        if requests:
            # This is a tricky way to chain in Scrapy.
            # We add a final "dummy" request that will execute after all others in the list.
            # Its callback will check the results and decide whether to start the fallback.
            dummy_request = scrapy.Request('http://example.com', callback=self.trigger_fallback_search, dont_filter=True)
            # The dummy request must be part of the returned iterable
            return requests + [dummy_request]
        else:
            # If there are no priority sites, go straight to fallback
            return self.fallback_search_requests()

    def trigger_fallback_search(self, response):
        """
        This callback is triggered after all priority requests are finished.
        It checks if content was found and starts the fallback search if not.
        """
        # We can ignore the response from the dummy request.
        has_valid_content = any("content" in item for item in self.results)

        if has_valid_content:
            self.logger.info("--- Prioritized Search Successful. Skipping fallback. ---")
            return
        else:
            self.logger.info("--- Prioritized Search Failed. Starting Fallback General Search. ---")
            # Yield the generator of fallback requests
            yield from self.fallback_search_requests()

    def fallback_search_requests(self):
        """
        Generates requests for the general search engines (the original logic).
        """
        encoded_query = quote(self.search_query)
        search_engines = {
            "duckduckgo": f"https://html.duckduckgo.com/html/?q={encoded_query}",
            "bing": f"https://www.bing.com/search?q={encoded_query}",
            "yahoo": f"https://search.yahoo.com/search?p={encoded_query}"
        }

        for engine, url in search_engines.items():
            self.logger.info(f"Sending fallback request to {engine}: {url}")
            # The callback is the original one for parsing general search results
            yield scrapy.Request(
                url,
                callback=self.parse_search_results,
                errback=self.handle_failure,
                meta={'engine': engine}
            )

    def get_true_url(self, duckduckgo_link):
        parsed = urlparse(duckduckgo_link)
        qs = parse_qs(parsed.query)
        return unquote(qs.get('uddg', [''])[0])

    def parse_search_results(self, response):
        try:
            self.logger.info(f"Parsing results from: {response.url}")
            self.logger.info(f"Response status: {response.status}")
            self.logger.info(f"Sample HTML: {response.text[:500]}")  
            engine = response.meta.get('engine')
            links = []

            if engine == "duckduckgo":
                raw_links = response.css("a.result__a::attr(href)").getall()
                links = [self.get_true_url(link) for link in raw_links if "uddg=" in link]
            elif engine == "bing":
                links = response.css("li.b_algo h2 a::attr(href)").getall()
            elif engine == "yahoo":
                links = response.css("div.dd.algo.algo-sr h3.title a::attr(href)").getall()

            for link in links[:3]:  # Limit to 3 per engine
                yield scrapy.Request(
                    url=link,
                    callback=self.parse_content,
                    meta={'source_engine': response.meta.get('engine')},
                    dont_filter=True
                )

            self.logger.info(f"[{engine}] response url: {response.url}")
            self.logger.info(f"[{engine}] response snippet: {response.text[:500]}")

        except Exception as e:
            error_msg = "⚠️ Sorry for the delay, we couldn't fetch data right now. Please try again later."
            self.logger.error(f"Error in parse_search_results: {str(e)}")
            self.results.append({"error": error_msg})

    def handle_failure(self, failure):
        request = failure.request
        url = request.meta.get("original_url", request.url)

        self.logger.error(f"❌ Failed to fetch {url}")
        self.logger.error(f"Failure type: {failure.type}")
        self.logger.error(f"Failure value: {failure.value}")

        if failure.check(TimeoutError, TCPTimedOutError):
            self.results.append({
                "url": url,
                "error": f"⚠️ Timeout while fetching: {url}. Took longer than 30s."
            })
        elif failure.check(DNSLookupError):
            self.results.append({
                "url": url,
                "error": f"⚠️ DNS lookup failed for {url}."
            })
        elif failure.check(ConnectionRefusedError):
            self.results.append({
                "url": url,
                "error": f"⚠️ Connection refused for {url}."
            })
        else:
            self.results.append({
                "url": url,
                "error": f"⚠️ Unknown error while fetching {url}: {failure.value}"
            })

    def parse_content(self, response):
        try:
            if 'text/html' not in response.headers.get('Content-Type', b'').decode().lower():
                self.logger.warning(f"Skipped non-HTML content: {response.url}")
                return
            doc = Document(response.text)
            title = doc.title()
            summary_html = doc.summary()

            soup = BeautifulSoup(summary_html, "html.parser")
            text = soup.get_text(separator=" ", strip=True)
            cleaned_content = " ".join(text.split())

            if not cleaned_content or len(cleaned_content.split()) < 20:
                paragraphs = response.css("p::text").getall()
                cleaned_content = " ".join(p.strip() for p in paragraphs if p.strip())

            if cleaned_content and len(cleaned_content.split()) > 20:
                self.results.append({
                    "url": response.url,
                    "title": title,
                    "content": cleaned_content
                })

        except Exception as e:
            self.logger.error(f"Error parsing {response.url}: {e}")

    def closed(self, reason):
        """
        Called when the spider finishes crawling.
        Append an error if no valid content was found.
        """
        has_valid = any("content" in item for item in self.results)
        self.logger.info(f"Spider closed because: {reason}")

        if not has_valid:
            self.results.append({
                "error": "⚠️ All sources failed. No valid content could be fetched."
            })
            self.logger.warning("All links failed. No usable content collected.")
