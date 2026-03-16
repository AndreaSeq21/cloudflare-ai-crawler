"""
Cloudflare Browser Rendering Crawl API integration.
Crawls websites and extracts structured content using Cloudflare's API.
"""

import requests
import time
import os
import logging
from dotenv import load_dotenv

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

load_dotenv()

ACCOUNT_ID = os.getenv("CLOUDFLARE_ACCOUNT_ID")
API_TOKEN = os.getenv("CLOUDFLARE_API_TOKEN")


def start_crawl(url: str, limit: int = 5, depth: int = 1) -> str:
    """
    Start a Cloudflare crawl job for the given URL.

    Args:
        url: The URL to crawl
        limit: Maximum number of pages to crawl
        depth: Crawl depth (1 = single page, 2 = page + links, etc.)

    Returns:
        The crawl job ID
    """
    if not ACCOUNT_ID or not API_TOKEN:
        raise ValueError(
            "CLOUDFLARE_ACCOUNT_ID and CLOUDFLARE_API_TOKEN must be set in .env"
        )

    endpoint = (
        f"https://api.cloudflare.com/client/v4/accounts/{ACCOUNT_ID}"
        "/browser-rendering/crawl"
    )
    headers = {
        "Authorization": f"Bearer {API_TOKEN}",
        "Content-Type": "application/json",
    }
    payload = {
        "url": url,
        "limit": limit,
        "depth": depth,
        "formats": ["markdown"],
    }

    logger.info(f"Starting crawl for {url} with limit={limit}, depth={depth}")

    try:
        response = requests.post(endpoint, headers=headers, json=payload, timeout=30)
        response.raise_for_status()
        data = response.json()

        if not data.get("success"):
            raise Exception(f"API Error: {data.get('errors', 'Unknown error')}")

        # The result is the crawl ID string directly
        crawl_id = data.get("result")
        if isinstance(crawl_id, dict):
            crawl_id = crawl_id.get("id")
        
        logger.info(f"Crawl started with ID: {crawl_id}")
        return crawl_id

    except requests.exceptions.RequestException as e:
        logger.error(f"Request error: {e}")
        raise


def get_results(crawl_id: str, max_retries: int = 60, retry_interval: int = 5):
    """
    Poll for crawl results until completion.

    Args:
        crawl_id: The crawl job ID
        max_retries: Maximum number of retry attempts
        retry_interval: Seconds to wait between retries

    Returns:
        List of crawled pages with content
    """
    if not ACCOUNT_ID or not API_TOKEN:
        raise ValueError(
            "CLOUDFLARE_ACCOUNT_ID and CLOUDFLARE_API_TOKEN must be set in .env"
        )

    # Use limit=1 for status polling, then fetch full results
    endpoint_check = (
        f"https://api.cloudflare.com/client/v4/accounts/{ACCOUNT_ID}"
        f"/browser-rendering/crawl/{crawl_id}?limit=1"
    )
    endpoint_results = (
        f"https://api.cloudflare.com/client/v4/accounts/{ACCOUNT_ID}"
        f"/browser-rendering/crawl/{crawl_id}"
    )
    headers = {"Authorization": f"Bearer {API_TOKEN}"}

    retry_count = 0

    while retry_count < max_retries:
        try:
            # First poll for status with minimal data
            response = requests.get(endpoint_check, headers=headers, timeout=30)
            response.raise_for_status()
            data = response.json()

            if not data.get("success"):
                raise Exception(f"API Error: {data.get('errors', 'Unknown error')}")

            result = data.get("result", {})
            status = result.get("status")
            logger.info(f"Crawl status: {status}")

            if status == "completed":
                # Fetch full results
                response_full = requests.get(
                    endpoint_results, headers=headers, timeout=30
                )
                response_full.raise_for_status()
                data_full = response_full.json()

                if not data_full.get("success"):
                    raise Exception(
                        f"API Error: {data_full.get('errors', 'Unknown error')}"
                    )

                records = data_full.get("result", {}).get("records", [])
                # Filter only completed records
                pages = [
                    {
                        "url": record.get("url"),
                        "markdown": record.get("markdown", ""),
                        "status": record.get("status"),
                        "metadata": record.get("metadata", {}),
                    }
                    for record in records
                    if record.get("status") == "completed"
                ]
                logger.info(f"Crawl completed. Retrieved {len(pages)} completed pages.")
                return pages

            elif status in ["errored", "cancelled_due_to_timeout", "cancelled_by_user"]:
                error = result.get("error", f"Crawl {status}")
                logger.error(f"Crawl failed: {error}")
                raise Exception(f"Crawl failed: {error}")

            # Still processing, wait and retry
            logger.info(
                f"Crawling in progress... (attempt {retry_count + 1}/{max_retries})"
            )
            time.sleep(retry_interval)
            retry_count += 1

        except requests.exceptions.RequestException as e:
            logger.error(f"Request error: {e}")
            raise

    raise TimeoutError(
        f"Crawl did not complete after {max_retries * retry_interval} seconds"
    )


def crawl_and_process(url: str, limit: int = 5) -> list:
    """
    Convenience function to crawl a URL and return results.

    Args:
        url: The URL to crawl
        limit: Maximum number of pages to crawl

    Returns:
        List of crawled pages with markdown content
    """
    try:
        crawl_id = start_crawl(url, limit=limit)
        pages = get_results(crawl_id)
        return pages
    except Exception as e:
        logger.error(f"Error during crawl: {e}")
        raise


if __name__ == "__main__":
    # Get URL and limit from user input
    try:
        url = input("Enter the URL to crawl: ").strip()
        if not url:
            logger.error("URL cannot be empty")
            exit(1)
        
        # Validate URL has protocol
        if not url.startswith(("http://", "https://")):
            url = "https://" + url
        
        limit_input = input("Enter the number of pages to crawl (default: 3): ").strip()
        limit = int(limit_input) if limit_input else 3
        
        logger.info(f"Starting crawl for {url} with limit={limit}")

        crawl_id = start_crawl(url, limit=limit)
        pages = get_results(crawl_id)

        logger.info(f"\n{'='*60}")
        logger.info(f"Crawl Results ({len(pages)} pages)")
        logger.info(f"{'='*60}\n")

        for i, page in enumerate(pages, 1):
            logger.info(f"Page {i}:")
            logger.info(f"URL: {page['url']}")
            # Display first 300 characters of markdown
            content_preview = page.get("markdown", "")[:300]
            logger.info(f"Content: {content_preview}...")
            logger.info(f"{'-'*60}\n")

    except ValueError:
        logger.error("Invalid limit. Please enter a valid number.")
        exit(1)
    except Exception as e:
        logger.error(f"Crawl failed: {e}")
        exit(1)
