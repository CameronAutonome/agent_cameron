# core/tools/web_tools.py
"""
Safe web tools for Cameron
"""

import aiohttp
from bs4 import BeautifulSoup
from typing import Dict, Any
import re

class WebTools:
    def __init__(self):
        self.session = None
    
    async def ensure_session(self):
        if self.session is None:
            self.session = aiohttp.ClientSession()
    
    async def web_search(self, query: str, num_results: int = 5) -> Dict[str, Any]:
        """Perform a web search"""
        await self.ensure_session()
        try:
            async with self.session.get(
                f"https://html.duckduckgo.com/html/?q={query}",
                headers={"User-Agent": "Cameron-Agent"}
            ) as resp:
                html = await resp.text()
                soup = BeautifulSoup(html, 'html.parser')
                
                results = []
                for result in soup.select('.result')[:num_results]:
                    title = result.select_one('.result__title')
                    snippet = result.select_one('.result__snippet')
                    link = result.select_one('.result__url')
                    
                    if title and link:
                        results.append({
                            "title": title.get_text().strip(),
                            "url": link.get('href', ''),
                            "snippet": snippet.get_text().strip() if snippet else ""
                        })
                
                return {"success": True, "results": results}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    async def close(self):
        if self.session:
            await self.session.close()


# Global instance
web_tools = WebTools()
