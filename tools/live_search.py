"""
JARVIS GOAT — Real-time Web Search
Gets current/live information from the internet for factual questions.
Uses DuckDuckGo Instant Answers + scraping for real-time data.
"""

import asyncio
import urllib.parse
import json
from typing import Optional

from utils.logger import logger
from utils.error_handler import handle_errors

try:
    import requests
    _REQUESTS = True
except ImportError:
    _REQUESTS = False


class LiveSearch:
    """Get real-time information from the web for factual queries."""

    HEADERS = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                       "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }

    @staticmethod
    def is_factual_query(text: str) -> bool:
        """Check if a query needs real-time/current data."""
        factual_keywords = [
            "who is", "kaun hai", "current", "aaj", "today",
            "latest", "score", "weather", "mausam", "price",
            "kya hai", "batao", "chief minister", "cm", "president",
            "prime minister", "pm", "capital", "population",
            "news", "khabar", "result", "winner", "election",
            "temperature", "time in", "date", "how many",
            "kitna", "kahan", "where is", "when is", "kab",
            "stock", "share price", "crypto", "bitcoin",
            "match", "ipl", "world cup", "trending",
            "salary", "net worth",
        ]
        text_lower = text.lower()
        return any(kw in text_lower for kw in factual_keywords)

    @staticmethod
    @handle_errors(user_message="Search mein problem, Boss.")
    async def search(query: str, max_results: int = 3) -> Optional[str]:
        """
        Search the web and return summarized results.
        Uses DuckDuckGo API + HTML fallback.
        """
        if not _REQUESTS:
            return None

        logger.info(f"Live search: '{query}'")

        # Try DuckDuckGo Instant Answer API first (fast)
        result = await LiveSearch._ddg_instant(query)
        if result:
            return result

        # Fallback: DuckDuckGo HTML search
        result = await LiveSearch._ddg_html_search(query, max_results)
        if result:
            return result

        return None

    @staticmethod
    async def _ddg_instant(query: str) -> Optional[str]:
        """DuckDuckGo Instant Answer API — fast factual answers."""
        try:
            encoded = urllib.parse.quote(query)
            url = f"https://api.duckduckgo.com/?q={encoded}&format=json&no_html=1"

            response = await asyncio.get_event_loop().run_in_executor(
                None,
                lambda: requests.get(url, headers=LiveSearch.HEADERS, timeout=5)
            )

            if response.status_code != 200:
                return None

            data = response.json()

            # Check for direct answer
            if data.get("AbstractText"):
                source = data.get("AbstractSource", "")
                return f"{data['AbstractText']} (Source: {source})"

            # Check for answer box
            if data.get("Answer"):
                return str(data["Answer"])

            # Check for definition
            if data.get("Definition"):
                return data["Definition"]

            # Check related topics
            if data.get("RelatedTopics"):
                topics = data["RelatedTopics"][:3]
                texts = []
                for t in topics:
                    if isinstance(t, dict) and t.get("Text"):
                        texts.append(t["Text"])
                if texts:
                    return "\n".join(texts)

            return None

        except Exception as e:
            logger.warning(f"DDG instant failed: {e}")
            return None

    @staticmethod
    async def _ddg_html_search(query: str, max_results: int = 3) -> Optional[str]:
        """Fallback: scrape DuckDuckGo HTML search results."""
        try:
            encoded = urllib.parse.quote(query)
            url = f"https://html.duckduckgo.com/html/?q={encoded}"

            response = await asyncio.get_event_loop().run_in_executor(
                None,
                lambda: requests.get(url, headers=LiveSearch.HEADERS, timeout=8)
            )

            if response.status_code != 200:
                return None

            # Simple HTML parsing without BeautifulSoup
            text = response.text
            results = []

            # Extract snippets from result divs
            import re
            snippets = re.findall(
                r'class="result__snippet"[^>]*>(.*?)</a>',
                text, re.DOTALL
            )

            for snippet in snippets[:max_results]:
                # Clean HTML tags
                clean = re.sub(r'<[^>]+>', '', snippet).strip()
                if clean and len(clean) > 20:
                    results.append(clean)

            if results:
                return "\n".join(results)

            return None

        except Exception as e:
            logger.warning(f"DDG HTML search failed: {e}")
            return None

    @staticmethod
    @handle_errors(user_message="Wikipedia search mein problem, Boss.")
    async def search_wikipedia(query: str) -> Optional[str]:
        """Search Wikipedia for factual info."""
        try:
            encoded = urllib.parse.quote(query)
            url = f"https://en.wikipedia.org/api/rest_v1/page/summary/{encoded}"

            response = await asyncio.get_event_loop().run_in_executor(
                None,
                lambda: requests.get(url, headers=LiveSearch.HEADERS, timeout=5)
            )

            if response.status_code == 200:
                data = response.json()
                extract = data.get("extract", "")
                if extract:
                    return extract[:500]

            return None

        except Exception as e:
            logger.warning(f"Wikipedia search failed: {e}")
            return None
