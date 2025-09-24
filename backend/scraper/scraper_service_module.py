from typing import List, Dict, Any, Optional
import asyncio
import aiohttp
from urllib.parse import quote, urljoin, urlparse
from bs4 import BeautifulSoup
import re
from enum import Enum
from shared import (
    WebsiteOption, 
    ENHANCED_WEBSITE_CONFIGS,
    DOMAIN_WEIGHTS,
    KEYWORD_DOMAIN_MAP,
    DOMAIN_LOGO_MAP,
    SITE_DOMAIN_MAP,
    GENERIC_MINISTRY_TERMS,
    MINISTRY_KEYWORDS,
    MINISTRY_SITE_MAP
)

try:
    from readability import Document
    HAS_READABILITY = True
except ImportError:
    HAS_READABILITY = False


def get_domain_weight(url):
    for domain, weight in DOMAIN_WEIGHTS.items():
        if domain in url:
            return weight
    return 0

def get_query_boosted_domain(question: str) -> str:
    q = question.lower()
    for keyword, domain in KEYWORD_DOMAIN_MAP.items():
        if keyword in q:
            print(f"[NLP PRIORITY] Keyword '{keyword}' found in question, boosting domain: {domain}")
            return domain
    return None

def prioritize_urls(urls, num_links, question=None):
    # If question is provided, boost the mapped domain
    boosted_domain = get_query_boosted_domain(question) if question else None
    def url_weight(url):
        base_weight = get_domain_weight(url)
        if boosted_domain and boosted_domain in url:
            return base_weight + 1000  # Large boost for mapped domain
        return base_weight
    sorted_urls = sorted(urls, key=lambda url: (-url_weight(url), urls.index(url)))
    return sorted_urls[:num_links]

def match_ministry_sites(keyword: str):
    keyword_lower = keyword.lower()
    for ministry, kw_list in MINISTRY_KEYWORDS.items():
        for kw in kw_list:
            if kw in keyword_lower:
                return MINISTRY_SITE_MAP.get(ministry, [])
    return []

def is_generic_ministry_question(keyword: str):
    keyword_lower = keyword.lower()
    return any(term in keyword_lower for term in GENERIC_MINISTRY_TERMS)

MIN_CONTENT_WORDS = 30  # Minimum words for content to be considered valid

def extract_tables_from_html(html_content: str) -> str:
    """Extract and format all HTML tables as markdown from the given HTML content."""
    try:
        soup = BeautifulSoup(html_content, 'html.parser')
        tables = soup.find_all('table')
        if not tables:
            return ""
        table_md = []
        for table in tables:
            rows = table.find_all('tr')
            if not rows:
                continue
            # Extract header
            headers = [th.get_text(strip=True) for th in rows[0].find_all(['th', 'td'])]
            if not headers:
                continue
            table_md.append('| ' + ' | '.join(headers) + ' |')
            table_md.append('|' + '---|' * len(headers))
            # Extract rows
            for row in rows[1:]:
                cells = [td.get_text(strip=True) for td in row.find_all(['td', 'th'])]
                if cells:
                    table_md.append('| ' + ' | '.join(cells) + ' |')
        return '\n'.join(table_md)
    except Exception as e:
        print(f"❌ Table extraction failed: {e}")
        return ""

def extract_lists_from_html(html_content: str) -> str:
    """Extract and format all lists (ul, ol, dl) as markdown from the given HTML content."""
    try:
        soup = BeautifulSoup(html_content, 'html.parser')
        md = []
        # Unordered lists
        for ul in soup.find_all('ul'):
            for li in ul.find_all('li'):
                text = li.get_text(strip=True)
                if text:
                    md.append(f"- {text}")
        # Ordered lists
        for ol in soup.find_all('ol'):
            for i, li in enumerate(ol.find_all('li'), 1):
                text = li.get_text(strip=True)
                if text:
                    md.append(f"{i}. {text}")
        # Definition lists
        for dl in soup.find_all('dl'):
            for dt in dl.find_all('dt'):
                dd = dt.find_next_sibling('dd')
                if dd:
                    md.append(f"**{dt.get_text(strip=True)}**: {dd.get_text(strip=True)}")
        return '\n'.join(md)
    except Exception as e:
        print(f"❌ List extraction failed: {e}")
        return ""

def extract_logo_url(html_content: str, base_url: str = "") -> str:
    """Extract the main logo URL from the HTML, with multiple fallbacks and domain fallback."""
    try:
        soup = BeautifulSoup(html_content, 'html.parser')
        # 1. <link rel="icon"> or <link rel="shortcut icon">
        icon = soup.find('link', rel=lambda x: x and 'icon' in x.lower())
        if icon and icon.get('href'):
            return urljoin(base_url, icon['href'])
        # 2. <meta property="og:image"> or <meta name="twitter:image">
        meta_og = soup.find('meta', property='og:image')
        if meta_og and meta_og.get('content'):
            return urljoin(base_url, meta_og['content'])
        meta_tw = soup.find('meta', attrs={'name': 'twitter:image'})
        if meta_tw and meta_tw.get('content'):
            return urljoin(base_url, meta_tw['content'])
        # 3. <img> or <svg> with logo in class/id/alt/src
        for tag in ['img', 'svg']:
            for el in soup.find_all(tag):
                attrs = ' '.join([str(el.get('class', '')), str(el.get('id', '')), str(el.get('alt', '')), str(el.get('src', ''))]).lower()
                if 'logo' in attrs:
                    src = el.get('src') or el.get('data-src')
                    if src:
                        return urljoin(base_url, src)
        # 4. <img> with logo in filename
        for img in soup.find_all('img'):
            src = img.get('src') or img.get('data-src')
            if src and 'logo' in src.lower():
                return urljoin(base_url, src)
        # 5. Favicon as last resort
        favicon = soup.find('link', rel=lambda x: x and 'icon' in x.lower())
        if favicon and favicon.get('href'):
            return urljoin(base_url, favicon['href'])
        # 6. Domain fallback
        if base_url:
            domain = urlparse(base_url).netloc.lower()
            for known_domain, logo_url in DOMAIN_LOGO_MAP.items():
                if known_domain in domain:
                    return logo_url
    except Exception as e:
        print(f"❌ Logo extraction failed: {e}")
    return ""

def extract_title(html_content: str, base_url: str = "") -> str:
    """Extract the best title from HTML with multiple fallbacks and cleaning."""
    try:
        soup = BeautifulSoup(html_content, 'html.parser')
        # 1. <title>
        title_tag = soup.find('title')
        if title_tag and title_tag.get_text(strip=True):
            title = title_tag.get_text(strip=True)
        else:
            title = ""
        # 2. <meta property="og:title">
        if not title:
            meta_og = soup.find('meta', property='og:title')
            if meta_og and meta_og.get('content'):
                title = meta_og['content']
        # 3. <meta name="twitter:title">
        if not title:
            meta_tw = soup.find('meta', attrs={'name': 'twitter:title'})
            if meta_tw and meta_tw.get('content'):
                title = meta_tw['content']
        # 4. First <h1>
        if not title:
            h1 = soup.find('h1')
            if h1 and h1.get_text(strip=True):
                title = h1.get_text(strip=True)
        # 5. Domain as last resort
        if not title and base_url:
            title = urlparse(base_url).netloc
        # Clean up common suffixes
        if title:
            for sep in ['|', '-', '–', '»', '•']:
                if sep in title:
                    parts = [p.strip() for p in title.split(sep)]
                    if len(parts) > 1:
                        title = parts[0]
                        break
        return title
    except Exception as e:
        print(f"❌ Title extraction failed: {e}")
        return ""

def extract_description(html_content: str) -> str:
    """Extract meta description from HTML."""
    try:
        soup = BeautifulSoup(html_content, 'html.parser')
        meta_desc = soup.find('meta', attrs={'name': 'description'})
        if meta_desc and meta_desc.get('content'):
            return meta_desc['content']
    except Exception as e:
        print(f"❌ Description extraction failed: {e}")
    return ""

class WebScraperService:
    def __init__(self):
        self.session = None
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1'
        }
    
    async def get_session(self):
        """Get or create aiohttp session"""
        if self.session is None or self.session.closed:
            connector = aiohttp.TCPConnector(
                limit=10,
                limit_per_host=3,
                ttl_dns_cache=300,
                use_dns_cache=True
            )
            timeout = aiohttp.ClientTimeout(total=30, connect=10)
            self.session = aiohttp.ClientSession(
                connector=connector,
                timeout=timeout,
                headers=self.headers
            )
        return self.session
    
    def extract_text_content(self, html_content: str) -> str:
        """Extract clean text content from HTML"""
        try:
            soup = BeautifulSoup(html_content, 'html.parser')
            
            # Remove script and style elements
            for script in soup(["script", "style", "nav", "header", "footer", "aside"]):
                script.decompose()
            
            # Get text content
            text = soup.get_text(separator=' ', strip=True)
            
            # Clean up whitespace
            text = re.sub(r'\s+', ' ', text)
            
            # Limit content length
            if len(text) > 2000:
                text = text[:2000] + "..."
            
            return text
        except Exception as e:
            print(f"❌ Error extracting text: {e}")
            return ""
    
    def get_page_title(self, html_content: str) -> str:
        """Extract page title from HTML"""
        try:
            soup = BeautifulSoup(html_content, 'html.parser')
            title_tag = soup.find('title')
            if title_tag:
                return title_tag.get_text(strip=True)
            return "No title found"
        except Exception as e:
            print(f"❌ Error extracting title: {e}")
            return "Error extracting title"
    
    def get_enhanced_priority_sites(self, priority_websites: List[WebsiteOption], keyword: str, question_history: list = None) -> Dict[str, str]:
        """Generate priority sites based on tuned keyword logic"""
        priority_sites = {}
        encoded_keyword = quote(keyword)
        print(f"\n🎯 PRIORITY SITE SELECTION (tuned)")
        print(f"📋 Selected websites: {[w.value for w in priority_websites]}")
        print(f"📚 Question history: {question_history}")
        # Always add Google Scholar first
        priority_sites["google_scholar"] = f"https://scholar.google.com/scholar?q={encoded_keyword}"
        print(f"✅ Added Google Scholar (always): https://scholar.google.com/scholar?q={encoded_keyword}")
        # Ministry-specific logic
        ministry_sites = match_ministry_sites(keyword)
        if ministry_sites:
            for site in ministry_sites:
                config = ENHANCED_WEBSITE_CONFIGS.get(site)
                if config:
                    priority_sites[site.value] = config["urls"][0]
                    print(f"✅ Added {config['name']}: {config['urls'][0]}")
        elif is_generic_ministry_question(keyword):
            # Add all government/ministry sites
            for site_enum, config in ENHANCED_WEBSITE_CONFIGS.items():
                if site_enum not in [WebsiteOption.GOOGLE_SCHOLAR]:
                    priority_sites[site_enum.value] = config["urls"][0]
                    print(f"✅ Added {config['name']}: {config['urls'][0]}")
        print(f"📊 Total priority sites: {len(priority_sites)}")
        return priority_sites

    async def scrape_with_better_extraction(self, url: str, source: str) -> Dict[str, Any]:
        """Enhanced scraping with better content extraction"""
        try:
            print(f"🔍 Enhanced scraping: {url}")
            session = await self.get_session()
            
            # Try different strategies
            strategies = [
                self._scrape_with_direct_access,
                self._scrape_with_better_headers,
                self._scrape_with_wait
            ]
            
            for strategy in strategies:
                try:
                    result = await strategy(url, source, session)
                    if result and result.get('content') and len(result['content'].strip()) > 100:
                        print(f"✅ Strategy succeeded: {len(result['content'])} chars")
                        return result
                except Exception as e:
                    print(f"⚠️ Strategy failed: {e}")
                    continue
            
            # Final fallback
            print("🔄 Using basic scraping as final fallback")
            return await self._basic_scrape(url, source, session)
            
        except Exception as e:
            print(f"❌ Enhanced scraping failed: {e}")
            return {
                "url": url,
                "error": str(e),
                "source": source
            }

    async def _scrape_with_direct_access(self, url: str, source: str, session) -> Dict[str, Any]:
        """Direct access with standard headers"""
        try:
            async with session.get(url) as response:
                if response.status == 200:
                    html_content = await response.text()
                    title = self.get_page_title(html_content)
                    content = self.extract_enhanced_content(html_content)
                    
                    if content and len(content.strip()) > 100:
                        return {
                            "url": url,
                            "title": title,
                            "content": content,
                            "source": source
                        }
                else:
                    print(f"❌ HTTP {response.status} for {url}")
        except Exception as e:
            print(f"❌ Direct access failed: {e}")
        
        return None
    async def _scrape_with_wait(self, url: str, source: str, session) -> Dict[str, Any]:
        """Scrape with delay"""
        try:
            await asyncio.sleep(1)  # Small delay
            async with session.get(url) as response:
                if response.status == 200:
                    html_content = await response.text()
                    title = self.get_page_title(html_content)
                    content = self.extract_enhanced_content(html_content)
                    
                    if content and len(content.strip()) > 100:
                        return {
                            "url": url,
                            "title": title,
                            "content": content,
                            "source": source
                        }
        except Exception as e:
            print(f"❌ Wait strategy failed: {e}")
        
        return None

    async def _basic_scrape(self, url: str, source: str, session) -> Dict[str, Any]:
        """Basic scraping fallback"""
        try:
            async with session.get(url) as response:
                if response.status == 200:
                    html_content = await response.text()
                    title = self.get_page_title(html_content)
                    content = self.extract_text_content(html_content)  # Use your existing method
                    
                    return {
                        "url": url,
                        "title": title,
                        "content": content if content else "No content extracted",
                        "source": source
                    }
                else:
                    return {
                        "url": url,
                        "error": f"HTTP {response.status}",
                        "source": source
                    }
        except Exception as e:
            return {
                "url": url,
                "error": str(e),
                "source": source
            }


    async def _scrape_with_better_headers(self, url: str, source: str, session) -> Dict[str, Any]:
        """Try with different headers"""
        headers = {
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.9',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive'
        }
        
        try:
            async with session.get(url, headers=headers) as response:
                if response.status == 200:
                    html_content = await response.text()
                    title = self.get_page_title(html_content)
                    content = self.extract_enhanced_content(html_content)
                    
                    if content and len(content.strip()) > 100:
                        return {
                            "url": url,
                            "title": title,
                            "content": content,
                            "source": source
                        }
        except Exception as e:
            print(f"❌ Better headers failed: {e}")
        
        return None
    async def _scrape_direct_content_pages(self, url: str, source: str, session) -> Dict[str, Any]:
        """Try to find direct content pages instead of search results"""
        # For World Bank, try to access data pages directly
        if 'worldbank.org' in url:
            try:
                # Try World Bank data API or direct pages
                direct_urls = [
                    "https://data.worldbank.org/indicator/NE.EXP.GNFS.ZS?locations=DK",  # Denmark exports
                    "https://data.worldbank.org/country/denmark",
                    "https://www.worldbank.org/en/country/denmark/overview"
                ]
                
                for direct_url in direct_urls:
                    try:
                        async with session.get(direct_url) as response:
                            if response.status == 200:
                                html_content = await response.text()
                                title = self.get_page_title(html_content)
                                content = self.extract_enhanced_content(html_content)
                                
                                if content and len(content.strip()) > 200:
                                    return {
                                        "url": direct_url,
                                        "title": title,
                                        "content": content,
                                        "source": f"{source}_direct"
                                    }
                    except Exception:
                        continue
            except Exception:
                pass
        
        return None

    def extract_enhanced_content(self, html_content: str) -> str:
        """Enhanced content extraction"""
        try:
            soup = BeautifulSoup(html_content, 'html.parser')
            
            # Remove unwanted elements
            for element in soup(['script', 'style', 'nav', 'header', 'footer', 'aside']):
                element.decompose()
            
            # Look for main content areas
            content_selectors = [
                'main', 'article', '[role="main"]', '.content', '.main-content',
                '.data-content', '.country-data', '.statistics', '.indicators'
            ]
            
            extracted_content = ""
            
            for selector in content_selectors:
                elements = soup.select(selector)
                if elements:
                    for element in elements:
                        text = element.get_text(separator=' ', strip=True)
                        if len(text) > 50:
                            extracted_content += text + " "
                    if extracted_content:
                        break
            
            # Fallback to paragraphs and divs
            if not extracted_content:
                for tag in ['p', 'div', 'span']:
                    elements = soup.find_all(tag, limit=15)
                    for element in elements:
                        text = element.get_text(separator=' ', strip=True)
                        if len(text) > 30:
                            extracted_content += text + " "
            
            # Final fallback
            if not extracted_content:
                extracted_content = soup.get_text(separator=' ', strip=True)
            
            # Clean up
            extracted_content = re.sub(r'\s+', ' ', extracted_content).strip()
            
            # Filter out common non-content
            skip_phrases = [
                'loading', 'please wait', 'enable javascript', 'cookies',
                'accept cookies', 'privacy policy', 'terms of service'
            ]
            
            lines = extracted_content.split('.')
            filtered_lines = []
            for line in lines:
                line = line.strip()
                if len(line) > 20 and not any(phrase in line.lower() for phrase in skip_phrases):
                    filtered_lines.append(line)
            
            result = '. '.join(filtered_lines[:10])  # Limit to first 10 sentences
            
            if len(result) > 2000:
                result = result[:2000] + "..."
            
            return result
            
        except Exception as e:
            print(f"❌ Enhanced content extraction failed: {e}")
            return ""
            
    async def search_google_fallback(self, keyword: str, max_results: int = 5) -> List[Dict[str, Any]]:
        """Fallback Google search when priority sites don't work"""
        print(f"🔄 Starting Google fallback search for: {keyword}")
        
        try:
            # Use DuckDuckGo as fallback (doesn't block as much as Google)
            encoded_keyword = quote(keyword)
            search_url = f"https://duckduckgo.com/html/?q={encoded_keyword}"
            
            session = await self.get_session()
            async with session.get(search_url) as response:
                if response.status == 200:
                    html_content = await response.text()
                    soup = BeautifulSoup(html_content, 'html.parser')
                    
                    results = []
                    result_elements = soup.find_all('div', class_='result__body')[:max_results]
                    
                    for element in result_elements:
                        try:
                            title_elem = element.find('a', class_='result__a')
                            if title_elem:
                                title = title_elem.get_text(strip=True)
                                url = title_elem.get('href', '')
                                
                                # Extract snippet
                                snippet_elem = element.find('a', class_='result__snippet')
                                snippet = snippet_elem.get_text(strip=True) if snippet_elem else ""
                                
                                results.append({
                                    "url": url,
                                    "title": title,
                                    "content": snippet,
                                    "source": "fallback_duckduckgo"
                                })
                        except Exception as e:
                            print(f"❌ Error parsing search result: {e}")
                            continue
                    
                    print(f"✅ Found {len(results)} fallback results")
                    return results
                else:
                    print(f"❌ Fallback search failed with status {response.status}")
                    return []
        except Exception as e:
            print(f"❌ Error in fallback search: {e}")
            return []
        
    async def _extract_main_content(self, url: str, session, source: str) -> dict:
        print(f"[DEEP SCRAPE] Fetching main content from: {url}")
        try:
            async with session.get(url, timeout=20) as response:
                if response.status == 200 and 'text/html' in response.headers.get('Content-Type', ''):
                    html = await response.text()
                    sections = []
                    # 1. Tables (all domains)
                    table_md = extract_tables_from_html(html)
                    if table_md:
                        sections.append(f"[Extracted Table(s)]\n\n{table_md}")
                    # 2. Lists (ul/ol/dl)
                    list_md = extract_lists_from_html(html)
                    if list_md:
                        sections.append(f"[Extracted List(s)]\n\n{list_md}")
                    # 3. Main text (readability if available, else enhanced extraction)
                    main_text = ""
                    if HAS_READABILITY:
                        try:
                            doc = Document(html)
                            main_html = doc.summary()
                            soup = BeautifulSoup(main_html, 'html.parser')
                            main_text = soup.get_text(separator=' ', strip=True)
                            if main_text:
                                sections.append(f"[Main Article Content (Readability)]\n\n{main_text}")
                        except Exception as e:
                            print(f"❌ Readability extraction failed: {e}")
                    if not main_text:
                        main_text = self.extract_enhanced_content(html)
                        if main_text:
                            sections.append(f"[Main Text]\n\n{main_text}")
                    # Enhanced title, logo, description
                    title = extract_title(html, base_url=url)
                    logo = extract_logo_url(html, base_url=url)
                    description = extract_description(html)
                    return {
                        "url": url,
                        "title": title,
                        "logo": logo,
                        "description": description,
                        "content": '\n\n'.join(sections),
                        "source": source
                    }
        except Exception as e:
            print(f"❌ Deep scrape failed for {url}: {e}")
        return {"url": url, "title": "", "logo": "", "description": "", "content": "", "source": source}

    async def _scrape_duckduckgo(self, keyword: str, num_links: int = 3) -> list:
        print(f"🔍 DuckDuckGo search: {keyword}")
        results = []
        try:
            encoded_keyword = quote(keyword)
            search_url = f"https://duckduckgo.com/html/?q={encoded_keyword}"
            session = await self.get_session()
            async with session.get(search_url) as response:
                if response.status == 200:
                    html_content = await response.text()
                    soup = BeautifulSoup(html_content, 'html.parser')
                    result_elems = soup.find_all('a', class_='result__a')[:num_links]
                    snippet_elems = soup.find_all('a', class_='result__snippet')
                    tasks = []
                    for elem in result_elems:
                        url = elem.get('href', '')
                        tasks.append(self._extract_main_content(url, session, 'duckduckgo'))
                    main_contents = await asyncio.gather(*tasks)
                    for i, elem in enumerate(result_elems):
                        url = elem.get('href', '')
                        title = elem.get_text(strip=True)
                        content = main_contents[i] if main_contents[i] else (snippet_elems[i].get_text(strip=True) if i < len(snippet_elems) else '')
                        results.append({
                            "url": url,
                            "title": title,
                            "content": content,
                            "source": "duckduckgo"
                        })
        except Exception as e:
            print(f"❌ DuckDuckGo scraping failed: {e}")
        return results

    async def _scrape_brave(self, keyword: str, num_links: int = 3) -> list:
        print(f"🔍 Brave search: {keyword}")
        results = []
        try:
            encoded_keyword = quote(keyword)
            search_url = f"https://search.brave.com/search?q={encoded_keyword}"
            session = await self.get_session()
            async with session.get(search_url) as response:
                if response.status == 200:
                    html_content = await response.text()
                    soup = BeautifulSoup(html_content, 'html.parser')
                    result_elems = soup.find_all('a', class_='result-header')[:num_links]
                    snippet_elems = soup.find_all('div', class_='snippet')
                    tasks = []
                    for elem in result_elems:
                        url = elem.get('href', '')
                        tasks.append(self._extract_main_content(url, session, 'brave'))
                    main_contents = await asyncio.gather(*tasks)
                    for i, elem in enumerate(result_elems):
                        url = elem.get('href', '')
                        title = elem.get_text(strip=True)
                        content = main_contents[i] if main_contents[i] else (snippet_elems[i].get_text(strip=True) if i < len(snippet_elems) else '')
                        results.append({
                            "url": url,
                            "title": title,
                            "content": content,
                            "source": "brave"
                        })
        except Exception as e:
            print(f"❌ Brave scraping failed: {e}")
        return results

    async def _scrape_google_scholar(self, url: str, source: str, session, num_links: int = 3) -> list:
        print(f"🔍 Google Scholar search: {url}")
        results = []
        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
                'Accept-Language': 'en-US,en;q=0.9',
                'Accept-Encoding': 'gzip, deflate',
                'Connection': 'keep-alive',
                'Referer': 'https://scholar.google.com/'
            }
            await asyncio.sleep(2)
            async with session.get(url, headers=headers) as response:
                if response.status == 200:
                    html_content = await response.text()
                    soup = BeautifulSoup(html_content, 'html.parser')
                    result_links = soup.select('.gs_r .gs_rt a')[:num_links]
                    tasks = []
                    for link in result_links:
                        result_url = link.get('href', '')
                        tasks.append(self._extract_main_content(result_url, session, 'google_scholar'))
                    main_results = await asyncio.gather(*tasks)
                    for i, link in enumerate(result_links):
                        result_url = link.get('href', '')
                        title = link.get_text(strip=True)
                        result = main_results[i] if main_results[i] else {"url": result_url, "title": title, "logo": "", "description": "", "content": self.extract_scholar_content(html_content), "source": source}
                        # Use the extracted title if available, otherwise use the link text
                        if result.get("title"):
                            title = result["title"]
                        result["title"] = title
                        result["url"] = result_url
                        result["source"] = source
                        results.append(result)
        except Exception as e:
            print(f"❌ Google Scholar scraping failed: {e}")
        return results

    def extract_scholar_content(self, html_content: str) -> str:
        try:
            soup = BeautifulSoup(html_content, 'html.parser')
            for element in soup(['script', 'style', 'nav', 'header', 'footer']):
                element.decompose()
            scholar_selectors = [
                '.gs_r .gs_rt a',
                '.gs_rs',
                '.gs_a',
                '.gs_fl a'
            ]
            extracted_content = ""
            for selector in scholar_selectors:
                elements = soup.select(selector)
                for element in elements:
                    text = element.get_text(separator=' ', strip=True)
                    if len(text) > 10:
                        extracted_content += text + " "
            extracted_content = re.sub(r'\s+', ' ', extracted_content).strip()
            if len(extracted_content) > 1500:
                extracted_content = extracted_content[:1500] + "..."
            return extracted_content
        except Exception as e:
            print(f"❌ Scholar content extraction failed: {e}")
            return ""

    async def close(self):
        """Close the aiohttp session"""
        if self.session and not self.session.closed:
            await self.session.close()

    async def _scrape_search_engine_urls(self, keyword: str, num_links: int = 3, domain: str = None) -> list:
        """Collect URLs and titles from SearxNG, DuckDuckGo, Brave, Bing, Yahoo (in order), with multi-engine fallback. Enhanced logging and error handling."""
        print(f"[SEARCH ENGINE URL COLLECTION] {keyword}")
        all_results = []
        encoded_keyword = quote(keyword)
        session = await self.get_session()
        # 1. SearxNG (TEMP: try first for testing)
        try:
            print("[ENGINE] Trying SearxNG (TEST FIRST)...")
            searxng_url = f"http://searxng:8080/search?q={encoded_keyword}&format=json"
            async with session.get(searxng_url) as response:
                print(f"[ENGINE] SearxNG HTTP status: {response.status}")
                if response.status in (429, 403, 503):
                    print(f"[ENGINE] SearxNG rate-limited or blocked (status {response.status})")
                if response.status == 200:
                    data = await response.json()
                    for result in data.get("results", []):
                        url = result.get("url", "")
                        title = result.get("title", url)
                        if domain and domain not in url:
                            continue
                        all_results.append({"url": url, "title": title})
                    print(f"[ENGINE] SearxNG found {len(data.get('results', []))} URLs (domain filter: {domain})")
                    if len(all_results) >= num_links:
                        return all_results[:num_links]
        except Exception as e:
            print(f"❌ SearxNG error: {e}")
        # 2. DuckDuckGo
        try:
            print("[ENGINE] Trying DuckDuckGo...")
            ddg_url = f"https://duckduckgo.com/html/?q={encoded_keyword}"
            async with session.get(ddg_url) as response:
                print(f"[ENGINE] DuckDuckGo HTTP status: {response.status}")
                if response.status in (429, 403, 503):
                    print(f"[ENGINE] DuckDuckGo rate-limited or blocked (status {response.status})")
                if response.status == 200:
                    html_content = await response.text()
                    soup = BeautifulSoup(html_content, 'html.parser')
                    ddg_links = soup.find_all('a', class_='result__a')
                    for a in ddg_links:
                        url = a.get('href', '')
                        title = a.get_text(strip=True)
                        if domain and domain not in url:
                            continue
                        all_results.append({"url": url, "title": title})
                    print(f"[ENGINE] DuckDuckGo found {len(ddg_links)} URLs (domain filter: {domain})")
                    if len(all_results) >= num_links:
                        return all_results[:num_links]
        except Exception as e:
            print(f"❌ DuckDuckGo error: {e}")
        # 3. Brave
        try:
            print("[ENGINE] Trying Brave...")
            brave_url = f"https://search.brave.com/search?q={encoded_keyword}"
            async with session.get(brave_url) as response:
                print(f"[ENGINE] Brave HTTP status: {response.status}")
                if response.status in (429, 403, 503):
                    print(f"[ENGINE] Brave rate-limited or blocked (status {response.status})")
                if response.status == 200:
                    html_content = await response.text()
                    soup = BeautifulSoup(html_content, 'html.parser')
                    brave_links = soup.find_all('a', class_='result-header')
                    for a in brave_links:
                        url = a.get('href', '')
                        title = a.get_text(strip=True)
                        if domain and domain not in url:
                            continue
                        all_results.append({"url": url, "title": title})
                    print(f"[ENGINE] Brave found {len(brave_links)} URLs (domain filter: {domain})")
                    if len(all_results) >= num_links:
                        return all_results[:num_links]
        except Exception as e:
            print(f"❌ Brave error: {e}")
        # 4. Bing
        try:
            print("[ENGINE] Trying Bing...")
            bing_url = f"https://www.bing.com/search?q={encoded_keyword}"
            async with session.get(bing_url) as response:
                print(f"[ENGINE] Bing HTTP status: {response.status}")
                if response.status in (429, 403, 503):
                    print(f"[ENGINE] Bing rate-limited or blocked (status {response.status})")
                if response.status == 200:
                    html_content = await response.text()
                    soup = BeautifulSoup(html_content, 'html.parser')
                    bing_links = soup.find_all('li', class_='b_algo')
                    for li in bing_links:
                        a = li.find('a')
                        if a:
                            url = a.get('href', '')
                            title = a.get_text(strip=True)
                            if domain and domain not in url:
                                continue
                            all_results.append({"url": url, "title": title})
                    print(f"[ENGINE] Bing found {len(bing_links)} URLs (domain filter: {domain})")
                    if len(all_results) >= num_links:
                        return all_results[:num_links]
        except Exception as e:
            print(f"❌ Bing error: {e}")
        # 5. Yahoo
        try:
            print("[ENGINE] Trying Yahoo...")
            yahoo_url = f"https://search.yahoo.com/search?p={encoded_keyword}"
            async with session.get(yahoo_url) as response:
                print(f"[ENGINE] Yahoo HTTP status: {response.status}")
                if response.status in (429, 403, 503):
                    print(f"[ENGINE] Yahoo rate-limited or blocked (status {response.status})")
                if response.status == 200:
                    html_content = await response.text()
                    soup = BeautifulSoup(html_content, 'html.parser')
                    yahoo_links = soup.find_all('div', class_='dd algo Algo')
                    for div in yahoo_links:
                        a = div.find('a')
                        if a:
                            url = a.get('href', '')
                            title = a.get_text(strip=True)
                            if domain and domain not in url:
                                continue
                            all_results.append({"url": url, "title": title})
                    print(f"[ENGINE] Yahoo found {len(yahoo_links)} URLs (domain filter: {domain})")
                    if len(all_results) >= num_links:
                        return all_results[:num_links]
        except Exception as e:
            print(f"❌ Yahoo error: {e}")
        # Remove duplicates, keep order
        seen = set()
        unique_results = []
        for item in all_results:
            url = item["url"]
            if url and url not in seen:
                unique_results.append(item)
                seen.add(url)
        return unique_results[:num_links]

    async def scrape_content_enhanced(self, 
                                    keyword: str, 
                                    question_history: list = None,
                                    context_suffix: Optional[str] = None,
                                    priority_websites: List[WebsiteOption] = [WebsiteOption.ALL],
                                    enable_fallback: bool = True,
                                    max_results: int = 10,
                                    num_links: int = 3,
                                    other_sources_count: int = 10) -> tuple[list, list, bool, list]:
        if context_suffix:
            keyword = f"{keyword} {context_suffix}"
        results = []
        priority_sites_used = []
        fallback_used = False
        other_sources = []
        print(f"\n🚀 STARTING ENHANCED SCRAPING PROCESS")
        print(f"🔍 Search keyword: '{keyword}'")
        print(f"📋 Priority websites: {[w.value for w in priority_websites]}")
        all_urls_titles = []
        if priority_websites and priority_websites != [WebsiteOption.ALL]:
            print(f"[STRICT PRIORITY] Only scraping specified sites: {[w.value for w in priority_websites]}")
            session = await self.get_session()
            for site in priority_websites:
                if site == WebsiteOption.GOOGLE_SCHOLAR:
                    url = f"https://scholar.google.com/scholar?q={quote(keyword)}"
                    gs_results = await self._scrape_google_scholar(url, "google_scholar", session, num_links=num_links)
                    results.extend(gs_results)
                    priority_sites_used.append("google_scholar")
                else:
                    domain = SITE_DOMAIN_MAP.get(site)
                    if domain:
                        print(f"[STRICT PRIORITY] Searching for URLs from domain: {domain}")
                        all_results = await self._scrape_search_engine_urls(keyword, num_links * 4, domain=domain)  # Multi-engine fallback
                        # For other_sources: get titles for these URLs
                        for item in all_results[:other_sources_count]:
                            all_urls_titles.append({"url": item["url"], "title": item["title"]})
                        filtered_urls = [item["url"] for item in all_results if domain in item["url"]]
                        print(f"[STRICT PRIORITY] URLs to deep scrape for {site.value}: {filtered_urls}")
                        # Fallback: try next best URLs if content is too short
                        used_urls = set()
                        quality_results = []
                        for url in filtered_urls:
                            if len(quality_results) >= num_links:
                                break
                            result = await self._extract_main_content(url, session, site.value)
                            used_urls.add(url)
                            if result and result.get("content") and len(result["content"].split()) >= MIN_CONTENT_WORDS:
                                quality_results.append(result)
                                priority_sites_used.append(site.value)
                            else:
                                print(f"[QUALITY CHECK] Content too short for {url}, trying next best URL.")
                        # If not enough quality results, try next best from all_results (not already used)
                        if len(quality_results) < num_links:
                            extra_needed = num_links - len(quality_results)
                            extra_urls = [item["url"] for item in all_results if item["url"] not in used_urls][:extra_needed]
                            print(f"[QUALITY CHECK] Filling with extra URLs: {extra_urls}")
                            for url in extra_urls:
                                if len(quality_results) >= num_links:
                                    break
                                result = await self._extract_main_content(url, session, site.value)
                                used_urls.add(url)
                                if result and result.get("content") and len(result["content"].split()) >= MIN_CONTENT_WORDS:
                                    quality_results.append(result)
                                    priority_sites_used.append(site.value)
                                else:
                                    print(f"[QUALITY CHECK] Content too short for {url}, skipping.")
                        results.extend(quality_results)
                    else:
                        print(f"[STRICT PRIORITY] No domain mapping for {site.value}, skipping.")
        else:
            # Use search engines to collect URLs
            print("[PRIORITIZED SEARCH ENGINE SCRAPING]")
            all_results = await self._scrape_search_engine_urls(keyword, num_links * 2)
            # For other_sources: get titles for these URLs
            for item in all_results[:other_sources_count]:
                all_urls_titles.append({"url": item["url"], "title": item["title"]})
            prioritized = prioritize_urls([item["url"] for item in all_results], num_links, question=keyword)
            print(f"[PRIORITIZED] URLs to deep scrape: {prioritized}")
            session = await self.get_session()
            tasks = [self._extract_main_content(url, session, "prioritized") for url in prioritized]
            main_results = await asyncio.gather(*tasks)
            for result in main_results:
                results.append(result)
            priority_sites_used = [r["url"] for r in main_results if r]
        valid_results = [r for r in results if r and r.get("content") and not r.get("error")]
        print(f"📊 Valid results from priority sites: {len(valid_results)}")
        if len(valid_results) < max_results and enable_fallback and (not priority_websites or priority_websites == [WebsiteOption.ALL]):
            print(f"🔄 Using fallback search...")
            fallback_needed = max_results - len(results)
            if fallback_needed > 0:
                fallback_results = await self.search_google_fallback(keyword, fallback_needed)
                results.extend(fallback_results)
                fallback_used = True
        results = results[:max_results]
        print(f"\n📊 ENHANCED SCRAPING SUMMARY")
        print(f"✅ Total results: {len(results)}")
        print(f"🎯 Priority sites used: {priority_sites_used}")
        print(f"🔄 Fallback used: {fallback_used}")
        print(f"📄 Valid content results: {len([r for r in results if r and r.get('content')])}")
        return results, priority_sites_used, fallback_used, all_urls_titles[:other_sources_count]

scrapermodule = WebScraperService() 