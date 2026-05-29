import requests
from bs4 import BeautifulSoup
from typing import List, Dict, Any
import time
import os
import importlib.util
from pathlib import Path

# --- Built-in Tools ---

def web_search(query: str, max_results: int = 5) -> List[Dict[str, str]]:
    """Perform a web search with DuckDuckGo Lite and Google News RSS fallback."""
    results = _ddg_lite_search(query, max_results)
    
    # If no results or error, fallback to Google News RSS
    if not results or (len(results) == 1 and "error" in results[0]):
        print(f"DDG search failed for '{query}', trying Google News fallback...")
        news_results = _google_news_fallback(query, max_results)
        if news_results:
            return news_results
            
    return results

def _ddg_lite_search(query: str, max_results: int = 5) -> List[Dict[str, str]]:
    """Perform a web search using DuckDuckGo Lite."""
    url = "https://html.duckduckgo.com/html/"
    params = {"q": query}
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }
    
    try:
        session = requests.Session()
        response = session.post(url, data=params, headers=headers, timeout=10)
        if response.status_code == 202:
            response = session.get(url, params=params, headers=headers, timeout=10)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, "html.parser")
        
        results = []
        for result in soup.find_all("div", class_="result")[:max_results]:
            title_tag = result.find("a", class_="result__a")
            snippet_tag = result.find("a", class_="result__snippet")
            
            if title_tag:
                results.append({
                    "title": title_tag.get_text().strip(),
                    "url": title_tag.get("href"),
                    "snippet": snippet_tag.get_text().strip() if snippet_tag else ""
                })
        
        return results
    except Exception as e:
        return [{"error": f"DDG Search failed: {str(e)}"}]

def _google_news_fallback(query: str, max_results: int = 5) -> List[Dict[str, str]]:
    """Fallback search using Google News RSS."""
    import urllib.parse
    encoded_query = urllib.parse.quote(query)
    url = f"https://news.google.com/rss/search?q={encoded_query}&hl=en-US&gl=US&ceid=US:en"
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }
    
    try:
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, "html.parser")
        
        results = []
        for item in soup.find_all("item")[:max_results]:
            title = item.find("title").get_text() if item.find("title") else "No title"
            link = item.find("link").next_sibling.strip() if item.find("link") and item.find("link").next_sibling else "No link"
            if not link or "http" not in link:
                link = item.find("link").get_text() if item.find("link") else "No link"
            description = item.find("description").get_text() if item.find("description") else ""
            results.append({
                "title": title,
                "url": link,
                "snippet": BeautifulSoup(description, "html.parser").get_text() if description else ""
            })
        return results
    except Exception as e:
        return []

def rss_reader(url: str, max_items: int = 5) -> List[Dict[str, str]]:
    """Parse an RSS feed and return the latest items."""
    headers = { "User-Agent": "Mozilla/5.0" }
    try:
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        try:
            soup = BeautifulSoup(response.text, "xml")
        except:
            soup = BeautifulSoup(response.text, "html.parser")

        items = []
        for item in soup.find_all("item")[:max_items]:
            items.append({
                "title": item.title.get_text() if item.title else "No title",
                "link": item.link.get_text() if item.link else "No link",
                "description": item.description.get_text() if item.description else "No description",
                "pubDate": item.pubDate.get_text() if item.pubDate else "No date"
            })
        return items
    except Exception as e:
        return [{"error": f"RSS feed reading failed: {str(e)}"}]

def read_web_page(url: str, max_chars: int = 10000) -> Dict[str, Any]:
    """Fetches a web page and returns the cleaned-up text content."""
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }
    try:
        response = requests.get(url, headers=headers, timeout=15)
        response.raise_for_status()

        soup = BeautifulSoup(response.text, "html.parser")

        # Remove noise
        for element in soup(["script", "style", "nav", "footer", "header"]):
            element.decompose()

        # Get text and clean whitespace
        text = soup.get_text(separator=" ")
        lines = [line.strip() for line in text.splitlines() if line.strip()]
        cleaned_text = " ".join(lines)

        return {
            "url": url,
            "title": soup.title.string if soup.title else "No Title",
            "content": cleaned_text[:max_chars],
            "truncated": len(cleaned_text) > max_chars
        }
    except Exception as e:
        return {"error": f"Failed to read web page: {str(e)}"}

import psutil
import subprocess
import shutil

# --- Sovereign Utility Tools ---

def get_system_telemetry() -> Dict[str, Any]:
    """Retrieves real-time hardware telemetry (CPU, Memory, Disk)."""
    try:
        cpu_pct = psutil.cpu_percent(interval=1)
        mem = psutil.virtual_memory()
        disk = shutil.disk_usage("/")
        
        return {
            "status": "success",
            "cpu_usage_pct": cpu_pct,
            "memory": {
                "total_gb": mem.total / (1024**3),
                "available_gb": mem.available / (1024**3),
                "percent": mem.percent
            },
            "disk": {
                "total_gb": disk.total / (1024**3),
                "free_gb": disk.free / (1024**3),
                "percent_used": (disk.used / disk.total) * 100
            },
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        return {"status": "error", "message": str(e)}

def audit_code_integrity(code: str) -> Dict[str, Any]:
    """Performs static analysis on code to identify security risks or inefficiencies."""
    # Note: In a production environment, this would run bandit/ruff
    # For now, we perform a deep regex scan and syntax validation
    issues = []
    
    # 1. Syntax Check
    try:
        compile(code, "<string>", "exec")
    except SyntaxError as e:
        return {"status": "invalid", "error": f"Syntax Error: {e.msg} at line {e.lineno}"}

    # 2. Security Patterns (Simplified Bandit)
    security_patterns = {
        r"eval\(": "Use of eval() detected (High Risk)",
        r"exec\(": "Use of exec() detected (High Risk)",
        r"os\.system\(": "Use of os.system() detected (Insecure)",
        r"subprocess\.Popen\(.*shell=True": "Shell=True in subprocess (Insecure)",
        r"pickle\.load": "Use of pickle detected (Insecure)"
    }
    
    for pattern, msg in security_patterns.items():
        if re.search(pattern, code):
            issues.append({"severity": "High", "issue": msg})
            
    return {
        "status": "success" if not issues else "warning",
        "is_safe": not any(i["severity"] == "High" for i in issues),
        "issues": issues
    }

def technical_research(topic: str) -> Dict[str, Any]:
    """Specialized web research for technical documentation and code examples."""
    query = f"{topic} official documentation code example"
    results = web_search(query, max_results=3)
    
    research_summary = []
    for res in results:
        if "error" in res: continue
        content = read_web_page(res["url"], max_chars=5000)
        research_summary.append({
            "source": res["url"],
            "title": res["title"],
            "distilled_content": content.get("content", "")
        })
        
    return {
        "topic": topic,
        "findings": research_summary,
        "timestamp": datetime.now().isoformat()
    }

# --- Dynamic Tool Loader (Evolved Tools) ---

def get_evolved_tools() -> Dict[str, Any]:
    """Dynamically loads tools from the server/tools_evolved directory."""
    evolved_tools = {}
    tools_dir = Path(__file__).parent / "tools_evolved"
    
    if not tools_dir.exists():
        return evolved_tools
        
    for file in tools_dir.glob("*.py"):
        if file.name == "__init__.py":
            continue
            
        module_name = f"tools_evolved.{file.stem}"
        spec = importlib.util.spec_from_file_location(module_name, file)
        if spec and spec.loader:
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            
            # Export all callable functions from the module
            for attr_name in dir(module):
                attr = getattr(module, attr_name)
                if callable(attr) and not attr_name.startswith("_"):
                    evolved_tools[attr_name] = attr
                    
    return evolved_tools

def execute_tool(tool_name: str, **kwargs) -> Any:
    """Central entry point to execute any tool (built-in or evolved)."""
    # 1. Check built-ins
    built_ins = {
        "web_search": web_search,
        "rss_reader": rss_reader,
        "read_web_page": read_web_page,
        "get_system_telemetry": get_system_telemetry,
        "audit_code_integrity": audit_code_integrity,
        "technical_research": technical_research
    }
    
    if tool_name in built_ins:
        return built_ins[tool_name](**kwargs)
        
    # 2. Check evolved tools
    evolved = get_evolved_tools()
    if tool_name in evolved:
        return evolved[tool_name](**kwargs)
        
    raise ValueError(f"Unknown tool: {tool_name}")
