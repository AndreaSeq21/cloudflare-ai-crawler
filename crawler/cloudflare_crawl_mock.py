"""
Mock Cloudflare Browser Rendering Crawl API for POC testing.
Simulates API responses while developing the full pipeline.
"""

import json
import logging
from typing import List, Dict
import time

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


# Mock data for Python docs
MOCK_PYTHON_DOCS = [
    {
        "url": "https://docs.python.org",
        "markdown": """# Python Documentation

Welcome to the Python documentation. This site hosts the official Python documentation.

## Table of Contents
- Getting Started
- Library Reference
- Language Reference
- Python HOWTOs

Python is a high-level, interpreted programming language known for its simplicity and readability.

## Key Features
- Simple syntax
- Extensive standard library
- Dynamic typing
- Garbage collection
- Cross-platform support

Learn more about Python at python.org""",
    },
    {
        "url": "https://docs.python.org/3/",
        "markdown": """# Python 3 Documentation

Official documentation for Python 3.x series.

## What's New in Python 3.12
- New features and improvements
- Performance enhancements
- Security updates

## Getting Started with Python 3

### Installation
Download Python 3 from python.org and follow the installation guide for your platform.

### Running Python
```
python --version
```

## Learning Resources
- Tutorial
- Library Reference
- Language Reference
- Module Index""",
    },
    {
        "url": "https://docs.python.org/3/library/",
        "markdown": """# Python Standard Library

The Python standard library is a collection of modules and packages that provide useful functionality.

## Popular Modules
- `os` - Operating system interfaces
- `sys` - System-specific parameters
- `json` - JSON encoder/decoder
- `requests` - HTTP library
- `asyncio` - Asynchronous programming
- `unittest` - Testing framework

## Documentation Structure
Each module has comprehensive documentation with examples and API references.""",
    },
]

# Mock data for MDN docs
MOCK_MDN_DOCS = [
    {
        "url": "https://developer.mozilla.org",
        "markdown": """# MDN Web Docs

Resources for developers, by developers.

MDN Web Docs is a community-driven resource for web developers.

## Topics Covered
- HTML
- CSS
- JavaScript
- Web APIs
- HTML Elements
- CSS Reference
- JavaScript Reference

## Getting Started
Whether you're new to web development or an experienced developer, you'll find helpful resources here.""",
    },
    {
        "url": "https://developer.mozilla.org/en-US/docs/Web/HTML",
        "markdown": """# HTML: HyperText Markup Language

HTML is the standard markup language for creating web pages.

## HTML Basics
- Elements
- Attributes
- Forms
- Semantics
- Accessibility

## Common HTML Elements
- `<html>` - Root element
- `<head>` - Document metadata
- `<body>` - Document content
- `<div>` - Generic container
- `<a>` - Hyperlinks
- `<img>` - Images
- `<p>` - Paragraphs""",
    },
    {
        "url": "https://developer.mozilla.org/en-US/docs/Web/JavaScript",
        "markdown": """# JavaScript Reference

JavaScript is a programming language commonly used for web development.

## Key Concepts
- Variables and Data Types
- Functions
- Objects and Arrays
- Promises and Async/Await
- DOM Manipulation
- Event Handling

## Getting Started
Learn JavaScript fundamentals and advanced concepts to build interactive web applications.""",
    },
]


def start_crawl_mock(url: str, limit: int = 5, depth: int = 1) -> str:
    """
    Mock: Start a Cloudflare crawl job for the given URL.

    Args:
        url: The URL to crawl
        limit: Maximum number of pages to crawl
        depth: Crawl depth

    Returns:
        A mock crawl job ID
    """
    logger.info(f"[MOCK] Starting crawl for {url} with limit={limit}, depth={depth}")

    # Simulate different crawls based on URL
    if "python.org" in url:
        crawl_id = "mock_crawl_python_12345"
    elif "developer.mozilla.org" in url or "mdn" in url.lower():
        crawl_id = "mock_crawl_mdn_67890"
    else:
        crawl_id = f"mock_crawl_{int(time.time())}"

    logger.info(f"[MOCK] Crawl started with ID: {crawl_id}")
    return crawl_id


def get_results_mock(crawl_id: str, max_retries: int = 3) -> List[Dict]:
    """
    Mock: Poll for crawl results (instant for mock).

    Args:
        crawl_id: The crawl job ID
        max_retries: Maximum number of retry attempts

    Returns:
        List of crawled pages with markdown content
    """
    logger.info(f"[MOCK] Fetching results for crawl: {crawl_id}")

    # Return mock data based on crawl ID
    if "python" in crawl_id:
        pages = MOCK_PYTHON_DOCS
    elif "mdn" in crawl_id:
        pages = MOCK_MDN_DOCS
    else:
        pages = []

    logger.info(f"[MOCK] Crawl completed. Retrieved {len(pages)} pages.")
    return pages


def crawl_and_process_mock(url: str, limit: int = 5) -> List[Dict]:
    """
    Mock convenience function to crawl a URL and return results.

    Args:
        url: The URL to crawl
        limit: Maximum number of pages to crawl

    Returns:
        List of crawled pages with markdown content
    """
    try:
        crawl_id = start_crawl_mock(url, limit=limit)
        pages = get_results_mock(crawl_id)
        return pages
    except Exception as e:
        logger.error(f"[MOCK] Error during crawl: {e}")
        raise


if __name__ == "__main__":
    # Example usage with mock data
    logger.info("=" * 70)
    logger.info("CLOUDFLARE AI CRAWLER - MOCK POC")
    logger.info("=" * 70)

    # Test 1: Crawl Python docs
    logger.info("\n[TEST 1] Crawling Python Documentation\n")
    url1 = "https://docs.python.org"
    crawl_id1 = start_crawl_mock(url1, limit=3)
    pages1 = get_results_mock(crawl_id1)

    logger.info(f"\nResults from {url1}:")
    logger.info(f"Found {len(pages1)} pages\n")
    for i, page in enumerate(pages1, 1):
        logger.info(f"  [{i}] {page['url']}")
        logger.info(f"      Preview: {page['markdown'][:100]}...")
    logger.info("")

    # Test 2: Crawl MDN docs
    logger.info("\n[TEST 2] Crawling MDN Documentation\n")
    url2 = "https://developer.mozilla.org"
    crawl_id2 = start_crawl_mock(url2, limit=3)
    pages2 = get_results_mock(crawl_id2)

    logger.info(f"\nResults from {url2}:")
    logger.info(f"Found {len(pages2)} pages\n")
    for i, page in enumerate(pages2, 1):
        logger.info(f"  [{i}] {page['url']}")
        logger.info(f"      Preview: {page['markdown'][:100]}...")
    logger.info("")

    logger.info("=" * 70)
    logger.info(f"Mock Crawl Summary: {len(pages1) + len(pages2)} total pages crawled")
    logger.info("=" * 70)
