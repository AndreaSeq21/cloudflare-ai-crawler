"""
Simple test to verify Browser Rendering API works with your token
Run this after updating your API token in .env
"""

import logging
import os
from dotenv import load_dotenv
from crawler.cloudflare_crawl import start_crawl, get_results

logging.basicConfig(
    level=logging.INFO,
    format='%(levelname)s: %(message)s'
)
logger = logging.getLogger(__name__)

load_dotenv()


def test_browser_rendering():
    """Test Browser Rendering API."""
    
    logger.info("=" * 70)
    logger.info("Browser Rendering API - Quick Test")
    logger.info("=" * 70)
    
    ACCOUNT_ID = os.getenv("CLOUDFLARE_ACCOUNT_ID")
    API_TOKEN = os.getenv("CLOUDFLARE_API_TOKEN")
    
    if not ACCOUNT_ID or not API_TOKEN:
        logger.error("Missing CLOUDFLARE_ACCOUNT_ID or CLOUDFLARE_API_TOKEN")
        return False
    
    try:
        # Test crawl a simple site
        test_url = "https://example.com"
        logger.info(f"\nCrawling: {test_url}")
        logger.info("Starting crawl job...")
        
        # Start the crawl
        crawl_id = start_crawl(test_url, limit=1, depth=1)
        logger.info(f"✓ Crawl started with ID: {crawl_id}")
        
        # Wait for results
        logger.info("Waiting for crawl to complete (this may take a minute)...")
        pages = get_results(crawl_id, max_retries=20, retry_interval=5)
        
        logger.info(f"\n✓ SUCCESS! Retrieved {len(pages)} pages")
        
        for i, page in enumerate(pages, 1):
            logger.info(f"\nPage {i}:")
            logger.info(f"  URL: {page['url']}")
            logger.info(f"  Status: {page['status']}")
            if 'metadata' in page:
                logger.info(f"  Title: {page['metadata'].get('title', 'N/A')}")
            content_length = len(page.get('markdown', ''))
            logger.info(f"  Content: {content_length} characters")
        
        logger.info("\n" + "=" * 70)
        logger.info("✓ Browser Rendering API is working correctly!")
        logger.info("=" * 70)
        return True
        
    except Exception as e:
        logger.error(f"\n✗ Error: {e}")
        
        if "401" in str(e) or "Unauthorized" in str(e):
            logger.error("\nStill getting 401? Your token may not have Browser Rendering permission.")
            logger.error("Follow the setup guide: BROWSER_RENDERING_SETUP.md")
        
        return False


if __name__ == "__main__":
    success = test_browser_rendering()
    exit(0 if success else 1)
