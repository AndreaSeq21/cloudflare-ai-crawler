"""
Hybrid Cloudflare crawler with fallback to mock.
Attempts real API, falls back to mock if not available.
"""

import logging
import os
from typing import List, Dict, Optional
from dotenv import load_dotenv
from crawler.cloudflare_crawl import start_crawl, get_results, crawl_and_process
from crawler.cloudflare_crawl_mock import (
    start_crawl_mock,
    get_results_mock,
    crawl_and_process_mock,
)

logger = logging.getLogger(__name__)

load_dotenv()

ACCOUNT_ID = os.getenv("CLOUDFLARE_ACCOUNT_ID")
API_TOKEN = os.getenv("CLOUDFLARE_API_TOKEN")


class HybridCrawler:
    """
    Crawler that attempts real Cloudflare API, falls back to mock.
    Useful for development and testing.
    """

    def __init__(self, prefer_real: bool = True, allow_fallback: bool = True):
        """
        Initialize hybrid crawler.

        Args:
            prefer_real: Try real API first if True
            allow_fallback: Fall back to mock if real API fails
        """
        self.prefer_real = prefer_real
        self.allow_fallback = allow_fallback
        self.using_mock = False

    def crawl_and_process(self, url: str, limit: int = 5) -> List[Dict]:
        """
        Crawl URL with fallback to mock.

        Args:
            url: URL to crawl
            limit: Maximum pages to crawl

        Returns:
            List of crawled pages
        """
        if self.prefer_real and ACCOUNT_ID and API_TOKEN:
            try:
                logger.info("Attempting real Cloudflare API crawl...")
                result = crawl_and_process(url, limit=limit)
                self.using_mock = False
                logger.info("✓ Real API crawl successful")
                return result

            except Exception as e:
                error_msg = str(e).lower()

                # Check if it's an authentication error
                if "401" in str(e) or "authentication" in error_msg or "unauthorized" in error_msg:
                    logger.warning(
                        f"Real API authentication failed: {e}"
                    )
                    logger.warning(
                        "Browser Rendering API may not be enabled on your account."
                    )

                    if self.allow_fallback:
                        logger.info("Falling back to mock crawler...")
                        self.using_mock = True
                        return crawl_and_process_mock(url, limit=limit)
                    else:
                        raise

                else:
                    logger.error(f"Real API error: {e}")

                    if self.allow_fallback:
                        logger.info("Falling back to mock crawler...")
                        self.using_mock = True
                        return crawl_and_process_mock(url, limit=limit)
                    else:
                        raise

        else:
            logger.info("Using mock crawler (credentials not available)")
            self.using_mock = True
            return crawl_and_process_mock(url, limit=limit)

    def get_status(self) -> Dict:
        """Get current crawler status."""
        return {
            "using_mock": self.using_mock,
            "prefer_real": self.prefer_real,
            "allow_fallback": self.allow_fallback,
            "credentials_available": bool(ACCOUNT_ID and API_TOKEN),
        }


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)

    logger.info("=" * 70)
    logger.info("HYBRID CRAWLER TEST")
    logger.info("=" * 70)

    crawler = HybridCrawler(prefer_real=True, allow_fallback=True)

    logger.info("\nCrawler Status:")
    status = crawler.get_status()
    for key, value in status.items():
        logger.info(f"  {key}: {value}")

    logger.info("\nAttempting to crawl https://example.com...")
    pages = crawler.crawl_and_process("https://example.com", limit=2)

    logger.info(f"\n✓ Retrieved {len(pages)} pages")
    logger.info(f"Using mock: {crawler.using_mock}")

    for i, page in enumerate(pages[:2], 1):
        logger.info(f"\n[{i}] {page.get('url')}")
