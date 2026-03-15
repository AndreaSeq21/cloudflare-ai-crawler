"""
Real Cloudflare Browser Rendering API Integration Test
Demonstrates how to use the actual Cloudflare crawler API
"""

import logging
import os
import sys
from dotenv import load_dotenv

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

load_dotenv()

# Import the crawler
from crawler.cloudflare_crawl import start_crawl, get_results


def test_real_api():
    """Test the real Cloudflare Browser Rendering API."""
    
    ACCOUNT_ID = os.getenv("CLOUDFLARE_ACCOUNT_ID")
    API_TOKEN = os.getenv("CLOUDFLARE_API_TOKEN")
    
    logger.info("=" * 70)
    logger.info("CLOUDFLARE BROWSER RENDERING API - REAL TEST")
    logger.info("=" * 70)
    
    # Validate credentials
    if not ACCOUNT_ID or not API_TOKEN:
        logger.error("Missing CLOUDFLARE_ACCOUNT_ID or CLOUDFLARE_API_TOKEN in .env")
        return False
    
    logger.info(f"\nAccount ID: {ACCOUNT_ID}")
    logger.info(f"API Token: {API_TOKEN[:20]}...")
    
    # Test URLs
    test_urls = [
        "https://example.com",
        "https://docs.python.org",
        "https://developer.mozilla.org",
    ]
    
    for test_url in test_urls:
        logger.info(f"\n{'='*70}")
        logger.info(f"Testing: {test_url}")
        logger.info(f"{'='*70}")
        
        try:
            # Step 1: Start crawl
            logger.info("\n[Step 1] Starting crawl...")
            crawl_id = start_crawl(test_url, limit=2, depth=1)
            logger.info(f"✓ Crawl ID: {crawl_id}")
            
            # Step 2: Get results
            logger.info("\n[Step 2] Polling for results...")
            pages = get_results(crawl_id, max_retries=10, retry_interval=3)
            
            logger.info(f"✓ Retrieved {len(pages)} pages")
            
            # Step 3: Display results
            logger.info("\n[Step 3] Results:")
            for i, page in enumerate(pages, 1):
                logger.info(f"\n  Page {i}:")
                logger.info(f"    URL: {page.get('url')}")
                logger.info(f"    Status: {page.get('status')}")
                markdown = page.get('markdown', '')
                logger.info(f"    Content length: {len(markdown)} chars")
                logger.info(f"    Preview: {markdown[:200]}...")
            
            return True
            
        except Exception as e:
            logger.error(f"✗ Error: {e}")
            
            # Check if it's a 401 authentication error
            if "401" in str(e) or "Unauthorized" in str(e):
                logger.error("\n" + "!" * 70)
                logger.error("AUTHENTICATION ERROR - Browser Rendering Not Enabled")
                logger.error("!" * 70)
                logger.error("\nYour Cloudflare account may not have Browser Rendering enabled.")
                logger.error("To fix this:")
                logger.error("1. Log in to https://dash.cloudflare.com")
                logger.error("2. Navigate to Workers & Pages > Browser Rendering")
                logger.error("3. Enable Browser Rendering for your account")
                logger.error("4. Create a new API token with 'Browser Rendering - Edit' permission")
                logger.error("5. Update CLOUDFLARE_API_TOKEN in .env")
                logger.error("!" * 70 + "\n")
                
                return False
            else:
                return False
    
    return True


if __name__ == "__main__":
    success = test_real_api()
    
    if not success:
        logger.warning("\nFallback to mock crawler or check Cloudflare setup")
        logger.info("\nTo use the mock crawler instead, run:")
        logger.info("  python3 -m crawler.cloudflare_crawl_mock")
        sys.exit(1)
