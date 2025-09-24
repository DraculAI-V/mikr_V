from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from typing import Optional
import time
import os
from session_manager import session_manager
from scraper_service_module import scrapermodule 
from shared import WebsiteOption, ENHANCED_WEBSITE_CONFIGS
from schemas import (
    QuestionRequest, 
    ScrapingResponse,
    ScrapingResult,
    WebsiteInfo,
    AvailableWebsitesResponse,
    OtherSource
)

app = FastAPI(title="Enhanced Web Scraper API", version="2.0.0")
# Add the CORS middleware to your FastAPI app
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows only specified origins
    allow_credentials=True,
    allow_methods=["*"],  # Allows all HTTP methods (GET, POST, etc.)
    allow_headers=["*"],  # Allows all headers
)


@app.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        "message": "Enhanced Web Scraper API v2.0",
        "version": "2.0.0",
        "features": [
            "Reliable async HTTP scraping",
            "No Scrapy/Twisted reactor issues",
            "Priority website selection",
            "Fallback search capability",
            "Concurrent scraping",
            "Detailed logging"
        ],
        "endpoints": {
            "scrape": "/scrape - POST endpoint to scrape web content",
            "websites": "/websites - GET endpoint to list available websites",
            "health": "/health - GET endpoint for health check"
        }
    }

@app.get("/websites", response_model=AvailableWebsitesResponse)
async def get_available_websites():
    """Get list of available websites for prioritization"""
    websites = []
    
    websites.append(WebsiteInfo(
        code="all",
        name="All Available Sites",
        description="Use all available priority sites (default behavior)"
    ))
    
    for website_code, config in ENHANCED_WEBSITE_CONFIGS.items():
        if website_code != WebsiteOption.ALL:
            websites.append(WebsiteInfo(
                code=website_code.value,
                name=config["name"],
                description=f"Search specifically in {config['name']} ({len(config['urls'])} sites)"
            ))
    
    return AvailableWebsitesResponse(websites=websites)

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "timestamp": time.time()}

@app.post("/scrape", response_model=ScrapingResponse)
async def scrape_question(request: QuestionRequest):
    try:
        if not request.question.strip():
            raise HTTPException(status_code=400, detail="Question cannot be empty")
        session_id = request.session_id or session_manager.generate_session_id()
        session_manager.cleanup_expired_sessions()
        question_history = []
        if request.use_question_history:
            question_history = session_manager.get_question_history(session_id)
        session_manager.add_question(session_id, request.question)
        keyword = request.question.strip()
        print(f"\n" + "="*80)
        print(f"🔍 NEW SCRAPING REQUEST")
        print(f"🆔 Session ID: {session_id}")
        print(f"📝 Question: '{keyword}'")
        print(f"📚 Question History: {question_history}")
        print(f"🎯 Context: '{request.context_suffix}'")
        print(f"📋 Priority websites: {[w.value for w in request.priority_websites]}")
        print(f"📊 Max results: {request.max_results}")
        print(f"🔄 Fallback enabled: {request.enable_fallback}")
        print(f"⏰ Timestamp: {time.strftime('%Y-%m-%d %H:%M:%S')}")
        print("="*80)
        raw_results, priority_sites_used, fallback_used, other_sources_raw = await scrapermodule.scrape_content_enhanced(
            keyword=keyword,
            question_history=question_history,
            context_suffix=request.context_suffix,
            priority_websites=request.priority_websites,
            enable_fallback=request.enable_fallback,
            max_results=request.max_results,
            num_links=request.num_links or 3,
            other_sources_count=request.other_sources_count or 10
        )
        formatted_results = [ScrapingResult(**item) for item in raw_results if item]
        has_content = any(result.content for result in formatted_results)
        has_errors = any(result.error for result in formatted_results)
        if has_content:
            status = "success"
        elif has_errors:
            status = "partial_failure"
        else:
            status = "no_results"
        print(f"\n📊 FINAL RESPONSE SUMMARY")
        print(f"✅ Status: {status}")
        print(f"📄 Total results: {len(formatted_results)}")
        print(f"🎯 Priority sites used: {priority_sites_used}")
        print(f"🔄 Fallback used: {fallback_used}")
        print(f"⏰ Processing completed at: {time.strftime('%Y-%m-%d %H:%M:%S')}")
        print("="*80 + "\n")
        other_sources = [OtherSource(**item) for item in other_sources_raw if item.get("url")]
        return ScrapingResponse(
            query=keyword,
            session_id=session_id,
            question_history=question_history,
            results=formatted_results,
            total_results=len(formatted_results),
            status=status,
            priority_sites_used=priority_sites_used,
            fallback_used=fallback_used,
            other_sources=other_sources
        )
    except Exception as e:
        print(f"❌ ERROR in scrape_question: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Internal server error: {str(e)}"
        )

@app.get("/scrape/{keyword}")
async def scrape_keyword_get(
    keyword: str, 
    context_suffix: Optional[str] = None,
    priority_websites: Optional[str] = "all",
    enable_fallback: Optional[bool] = True
):
    """
    Alternative GET endpoint for scraping based on keyword
    priority_websites should be comma-separated values like: "ministry_ports,mospi,imf"
    """
    if priority_websites:
        website_list = []
        for website in priority_websites.split(","):
            website = website.strip()
            try:
                website_list.append(WebsiteOption(website))
            except ValueError:
                print(f"⚠️ Invalid website option: {website}")
                continue
        if not website_list:
            website_list = [WebsiteOption.ALL]
    else:
        website_list = [WebsiteOption.ALL]
    
    request = QuestionRequest(
        question=keyword,
        context_suffix=context_suffix,
        max_results=10,
        priority_websites=website_list,
        enable_fallback=enable_fallback
    )
    return await scrape_question(request)

@app.get("/session/{session_id}")
async def get_session_info(session_id: str):
    session_manager.cleanup_expired_sessions()
    if session_id not in session_manager.sessions:
        raise HTTPException(status_code=404, detail="Session not found")
    session = session_manager.sessions[session_id]
    return {
        "session_id": session_id,
        "question_history": [q['question'] for q in session['questions']],
        "created_at": session['created_at'].isoformat(),
        "last_accessed": session['last_accessed'].isoformat(),
        "total_questions": len(session['questions'])
    }

@app.post("/session/new")
async def create_new_session():
    session_id = session_manager.generate_session_id()
    return {"session_id": session_id}

if __name__ == "__main__":
    import uvicorn
    
    os.makedirs("results", exist_ok=True)
    
    print("🚀 Starting Enhanced Web Scraper API v2.0...")
    print("✅ Fixed Scrapy/Twisted reactor issues")
    print("✅ Using async HTTP client (aiohttp)")
    print("✅ Concurrent scraping capability")
    print("✅ Reliable repeated execution")
    
    print("\n📋 Available website options:")
    for website_code, config in ENHANCED_WEBSITE_CONFIGS.items():
        if website_code != WebsiteOption.ALL:
            print(f"   • {website_code.value}: {config['name']}")
    
    print("\n📦 Required packages:")
    print("   pip install fastapi uvicorn aiohttp beautifulsoup4")
    
    print("\n🌐 API endpoints:")
    print("   • Main API: http://localhost:8000")
    print("   • Interactive docs: http://localhost:8000/docs")
    print("   • Available websites: http://localhost:8000/websites")
    print("   • Health check: http://localhost:8000/health")
    
    print("\n🔍 Example usage:")
    print('   curl -X POST "http://localhost:8000/scrape" -H "Content-Type: application/json" \\')
    print('        -d \'{"question": "india export partners", "priority_websites": ["wits", "world_bank"]}\'')
    
    print("\n" + "="*80)
    print("🎯 TERMINAL LOGGING ENABLED")
    print("="*80 + "\n")
    
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8009,
        log_level="info",
        reload=False
    )

#print(dir(scraper_service))