import logging
from typing import List, Dict, Optional
import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from crawler.cloudflare_crawl_mock import crawl_and_process_mock as crawl_and_process
from backend.processor import ContentProcessor

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class CrawlPipeline:
    """End-to-end pipeline for content crawling and processing."""

    def __init__(self):
        """Initialize the pipeline."""
        self.processor = ContentProcessor()

    def crawl(self, url: str, limit: int = 5) -> List[Dict]:
        """
        Crawl a URL using Cloudflare API.

        Args:
            url: URL to crawl
            limit: Maximum pages to crawl

        Returns:
            List of crawled pages
        """
        logger.info(f"Crawling {url} (limit={limit})")
        pages = crawl_and_process(url, limit=limit)
        return pages

    def process(self, pages: List[Dict]) -> List[Dict]:
        """
        Process crawled pages.

        Args:
            pages: List of crawled pages

        Returns:
            List of processed pages with metadata
        """
        logger.info(f"Processing {len(pages)} pages")
        return self.processor.process_pages(pages)

    def run(self, url: str, limit: int = 5) -> Dict:
        """
        Run the pipeline.

        Args:
            url: URL to crawl
            limit: Maximum pages to crawl

        Returns:
            Pipeline results
        """
        logger.info("=" * 70)
        logger.info("CRAWL PIPELINE")
        logger.info("=" * 70)

        # Step 1: Crawl
        logger.info("\n[Step 1] CRAWLING")
        pages = self.crawl(url, limit=limit)
        logger.info(f"✓ Crawled {len(pages)} pages")

        # Step 2: Process
        logger.info("\n[Step 2] PROCESSING")
        processed = self.process(pages)
        logger.info(f"✓ Processed {len(processed)} pages")

        # Summary
        logger.info("\n" + "=" * 70)
        logger.info("PIPELINE SUMMARY")
        logger.info("=" * 70)

        for i, page in enumerate(processed[:3], 1):  # Show first 3
            metadata = page.get("metadata", {})
            logger.info(f"\n[{i}] {metadata.get('title', 'Unknown')}")
            logger.info(f"    URL: {page.get('url')}")
            logger.info(f"    Words: {metadata.get('word_count', 0)}")
            logger.info(f"    Sections: {metadata.get('sections_count', 0)}")

        return {
            "success": True,
            "crawled": len(pages),
            "processed": len(processed),
        }


if __name__ == "__main__":
    # Run example with real Cloudflare API
    pipeline = CrawlPipeline()

    # Test with Python docs
    result = pipeline.run("https://docs.python.org", limit=3)

    logger.info("\nPipeline Results:")
    logger.info(f"  Crawled: {result['crawled']} pages")
    logger.info(f"  Processed: {result['processed']} pages")
