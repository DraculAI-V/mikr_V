from typing import Optional,List
from pydantic import BaseModel
from shared import WebsiteOption

class QuestionRequest(BaseModel):
    question: str
    session_id: Optional[str] = None
    context_suffix: Optional[str] = "Minsitry of shipping, ports and waterways"
    max_results: Optional[int] = 10
    priority_websites: Optional[List[WebsiteOption]] = [WebsiteOption.ALL]
    enable_fallback: Optional[bool] = True
    use_question_history: Optional[bool] = True
    num_links: Optional[int] = 3  # Number of links to scrape per engine
    other_sources_count: Optional[int] = 10  # Number of other sources to return

class ScrapingResult(BaseModel):
    url: Optional[str] = None
    title: Optional[str] = None
    logo: Optional[str] = None
    description: Optional[str] = None
    content: Optional[str] = None
    error: Optional[str] = None
    source: Optional[str] = None

class OtherSource(BaseModel):
    url: str
    title: str

class ScrapingResponse(BaseModel):
    query: str
    session_id: str
    question_history: list
    results: List[ScrapingResult]
    total_results: int
    status: str
    priority_sites_used: List[str]
    fallback_used: bool
    other_sources: List[OtherSource]

class WebsiteInfo(BaseModel):
    code: str
    name: str
    description: str

class AvailableWebsitesResponse(BaseModel):
    websites: List[WebsiteInfo]