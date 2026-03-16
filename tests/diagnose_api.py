"""
Diagnostic script to troubleshoot Cloudflare Browser Rendering API access
"""

import logging
import requests
import json
import os
from dotenv import load_dotenv

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

load_dotenv()

ACCOUNT_ID = os.getenv("CLOUDFLARE_ACCOUNT_ID")
API_TOKEN = os.getenv("CLOUDFLARE_API_TOKEN")


def test_endpoint(name: str, method: str, endpoint: str, payload=None) -> bool:
    """Test an API endpoint."""
    headers = {
        "Authorization": f"Bearer {API_TOKEN}",
        "Content-Type": "application/json",
    }
    
    logger.info(f"\n[Test] {name}")
    logger.info(f"  Method: {method}")
    logger.info(f"  Endpoint: {endpoint}")
    
    try:
        if method == "GET":
            response = requests.get(endpoint, headers=headers, timeout=10)
        elif method == "POST":
            response = requests.post(endpoint, headers=headers, json=payload, timeout=10)
        else:
            return False
        
        logger.info(f"  Status: {response.status_code}")
        
        if response.status_code in [200, 201, 202]:
            logger.info(f"  ✓ SUCCESS")
            data = response.json()
            if "result" in data:
                logger.info(f"  Result: {json.dumps(data['result'], indent=2)[:200]}...")
            return True
        else:
            logger.info(f"  ✗ FAILED")
            logger.info(f"  Response: {json.dumps(response.json(), indent=2)[:300]}...")
            return False
    
    except Exception as e:
        logger.error(f"  ✗ ERROR: {e}")
        return False


def main():
    logger.info("=" * 70)
    logger.info("CLOUDFLARE BROWSER RENDERING - DIAGNOSTIC")
    logger.info("=" * 70)
    
    logger.info(f"\nAccount ID: {ACCOUNT_ID}")
    logger.info(f"API Token: {API_TOKEN[:30]}...")
    
    # Test 1: Token verification
    logger.info("\n" + "=" * 70)
    logger.info("TEST 1: Token Verification")
    logger.info("=" * 70)
    
    token_endpoint = f"https://api.cloudflare.com/client/v4/accounts/{ACCOUNT_ID}/tokens/verify"
    test_endpoint("Token Verification", "GET", token_endpoint)
    
    # Test 2: Account info
    logger.info("\n" + "=" * 70)
    logger.info("TEST 2: Account Info")
    logger.info("=" * 70)
    
    account_endpoint = f"https://api.cloudflare.com/client/v4/accounts/{ACCOUNT_ID}"
    test_endpoint("Account Info", "GET", account_endpoint)
    
    # Test 3: Browser Rendering API - Simple crawl
    logger.info("\n" + "=" * 70)
    logger.info("TEST 3: Browser Rendering Crawl API")
    logger.info("=" * 70)
    
    crawl_endpoint = f"https://api.cloudflare.com/client/v4/accounts/{ACCOUNT_ID}/browser-rendering/crawl"
    crawl_payload = {
        "url": "https://example.com",
        "limit": 1,
        "depth": 1,
        "formats": ["markdown"]
    }
    
    success = test_endpoint(
        "Browser Rendering - Start Crawl",
        "POST",
        crawl_endpoint,
        crawl_payload
    )
    
    # Summary
    logger.info("\n" + "=" * 70)
    logger.info("SUMMARY")
    logger.info("=" * 70)
    
    if success:
        logger.info("\n✓ Browser Rendering API is working!")
        logger.info("You can now use the real crawler.")
    else:
        logger.error("\n✗ Browser Rendering API is not available.")
        logger.error("\nPossible reasons:")
        logger.error("1. Browser Rendering not enabled on your Cloudflare account")
        logger.error("2. API token doesn't have 'Browser Rendering' permissions")
        logger.error("3. Using a Workers Free plan (Browser Rendering requires paid plan)")
        logger.error("\nTo fix:")
        logger.error("1. Go to https://dash.cloudflare.com")
        logger.error("2. Select your account")
        logger.error("3. Navigate to 'Workers & Pages' > 'Browser Rendering'")
        logger.error("4. Enable Browser Rendering (may require Workers paid plan)")
        logger.error("5. Create API token with 'Browser Rendering - Edit' permission")
        logger.error("6. Update .env with the new token")
        logger.error("\nAlternatively, use the mock crawler for testing:")
        logger.error("  python3 -m crawler.cloudflare_crawl_mock")


if __name__ == "__main__":
    main()
