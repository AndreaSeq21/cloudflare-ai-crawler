"""
Main Cloudflare crawler implementation.
"""

import logging
import requests
from typing import Dict, List, Optional
from bs4 import BeautifulSoup
import cloudflare

logger = logging.getLogger(__name__)


class CloudflareCrawler:
    """Web crawler integrated with Cloudflare services."""

    def __init__(self, api_token: str, zone_id: str):
        """
        Initialize the Cloudflare crawler.

        Args:
            api_token: Cloudflare API token
            zone_id: Cloudflare zone ID
        """
        self.api_token = api_token
        self.zone_id = zone_id
        self.session = requests.Session()

    def crawl_url(self, url: str) -> Optional[Dict]:
        """
        Crawl a URL and extract content.

        Args:
            url: URL to crawl

        Returns:
            Dictionary containing crawled content or None if failed
        """
        try:
            response = self.session.get(url, timeout=10)
            response.raise_for_status()

            soup = BeautifulSoup(response.content, "lxml")

            return {
                "url": url,
                "title": soup.title.string if soup.title else "",
                "content": soup.get_text(),
                "status_code": response.status_code,
            }
        except Exception as e:
            logger.error(f"Error crawling {url}: {e}")
            return None

    def crawl_urls(self, urls: List[str]) -> List[Dict]:
        """
        Crawl multiple URLs.

        Args:
            urls: List of URLs to crawl

        Returns:
            List of crawled content dictionaries
        """
        results = []
        for url in urls:
            result = self.crawl_url(url)
            if result:
                results.append(result)
        return results
