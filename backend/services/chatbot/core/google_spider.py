import os
import scrapy
from readability import Document
from bs4 import BeautifulSoup
from urllib.parse import quote, urlparse, parse_qs, urlunparse, urlencode , unquote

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
        "shipping", "port", "waterway", "sagarmala", "maitri"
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

        self.search_query = f"{keyword} {context}".strip() if context else keyword
        self.results = results_list if results_list is not None else []
        os.makedirs("results", exist_ok=True)

    def start_requests(self):
        encoded_query = quote(self.search_query)
        search_engines = {
            "duckduckgo": f"https://html.duckduckgo.com/html/?q={encoded_query}",
            "bing": f"https://www.bing.com/search?q={encoded_query}",
            "yahoo": f"https://search.yahoo.com/search?p={encoded_query}"
        }

        for engine, url in search_engines.items():
            yield scrapy.Request(
                url,
                callback=self.parse_search_results,
                meta={'engine': engine}
            )

    def get_true_url(self, duckduckgo_link):
        parsed = urlparse(duckduckgo_link)
        qs = parse_qs(parsed.query)
        return unquote(qs.get('uddg', [''])[0])


    def parse_search_results(self, response):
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