import json
from fastapi import APIRouter, HTTPException, status, Depends
from fastapi.responses import StreamingResponse, FileResponse
import torch
import sys
import logging

from pathlib import Path
# from core.chatbot import ChatBot  # Import chatbot logic
from core.chat_conversional import ChatBot
from core.schema.schemas import Item ,FileRequest ,KeywordRequest# Import the schema
from typing import Optional
from config.config import chatbotSettings
#from verify_main import verify_token
from multiprocessing import Process, Manager, set_start_method
from core.google_spider import GoogleSearchSpider
from scrapy.crawler import CrawlerProcess
from scrapy.utils.project import get_project_settings
import asyncio 


def run_scrapy_spider(keyword: str, shared_list):
    try:
        process = CrawlerProcess(get_project_settings())
        process.crawl(GoogleSearchSpider, keyword=keyword, results_list=shared_list)
        process.start()
    except Exception as e:
        print(f"Error in Scrapy process: {e}")


with Manager() as manager:
    keyword = "Axiom4"
    results = manager.list()
    p = Process(target=run_scrapy_spider, args=(keyword, results))
    p.start()
    p.join()

    parsed_results = list(results)