import asyncio
import aiohttp
import wikipedia
from typing import Dict, List, Optional
from bs4 import BeautifulSoup
import json
import re

class InfoCollector:
    def __init__(self):
        self.session = None
        
    async def __aenter__(self):
        self.session = aiohttp.ClientSession()
        return self
        
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.session:
            await self.session.close()
    
    async def search_wikipedia(self, person_name: str) -> Dict:
        """Поиск информации в Wikipedia"""
        try:
            wikipedia.set_lang("ru")
            # Сначала ищем на русском
            try:
                page = wikipedia.page(person_name)
                content = page.content
                url = page.url
                lang = "ru"
            except:
                # Если не нашли на русском, ищем на английском
                wikipedia.set_lang("en")
                page = wikipedia.page(person_name)
                content = page.content
                url = page.url
                lang = "en"
                
            return {
                "source": "Wikipedia",
                "url": url,
                "content": content[:3000],  # Ограничиваем размер
                "language": lang,
                "title": page.title
            }
        except Exception as e:
            return {"error": f"Wikipedia search failed: {str(e)}"}
    
    async def search_google(self, person_name: str) -> List[Dict]:
        """Поиск дополнительной информации через Google (если есть API ключ)"""
        # Заглушка для Google поиска
        # В реальном проекте здесь будет интеграция с Google Custom Search API
        return []
    
    async def extract_biographical_data(self, person_name: str) -> Dict:
        """Основной метод для сбора биографической информации"""
        results = {}
        
        # Wikipedia поиск
        wiki_data = await self.search_wikipedia(person_name)
        if "error" not in wiki_data:
            results["wikipedia"] = wiki_data
        
        # Дополнительные источники можно добавить здесь
        
        return results
    
    def extract_dates_from_text(self, text: str) -> Dict:
        """Извлечение дат из текста"""
        date_patterns = [
            r'(\d{1,2})\s+(января|февраля|марта|апреля|мая|июня|июля|августа|сентября|октября|ноября|декабря)\s+(\d{4})',
            r'(\d{4})\s*[-–]\s*(\d{4})',
            r'(\d{1,2})\.(\d{1,2})\.(\d{4})',
        ]
        
        dates_found = {}
        for pattern in date_patterns:
            matches = re.findall(pattern, text)
            if matches:
                dates_found["raw_dates"] = matches
                break
                
        return dates_found
