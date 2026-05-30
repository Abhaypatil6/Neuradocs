from dataclasses import dataclass

import httpx
from bs4 import BeautifulSoup

from src.core.config import Settings
from src.utils.retry import retryable


@dataclass
class CrawledDocument:
    url: str
    title: str
    html: str
    text: str


class WebCrawler:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings

    @retryable()
    async def fetch(self, url: str) -> CrawledDocument:
        headers = {"User-Agent": self.settings.user_agent}
        timeout = httpx.Timeout(self.settings.http_timeout_seconds)
        limits = httpx.Limits(max_keepalive_connections=10, max_connections=20)
        async with httpx.AsyncClient(
            headers=headers,
            timeout=timeout,
            follow_redirects=True,
            max_redirects=self.settings.http_max_redirects,
            limits=limits,
        ) as client:
            response = await client.get(url)
            response.raise_for_status()

        soup = BeautifulSoup(response.text, "lxml")
        title = soup.title.string.strip() if soup.title and soup.title.string else url
        text = soup.get_text(separator=" ", strip=True)
        return CrawledDocument(url=url, title=title, html=response.text, text=text)
