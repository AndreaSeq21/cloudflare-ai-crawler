"""
Tests for the crawler module.
"""

import pytest
from crawler.crawler import CloudflareCrawler


class TestCloudfareCrawler:
    """Test cases for CloudflareCrawler class."""

    @pytest.fixture
    def crawler(self):
        """Fixture for CloudflareCrawler instance."""
        return CloudflareCrawler(api_token="test_token", zone_id="test_zone")

    def test_crawler_initialization(self, crawler):
        """Test crawler initialization."""
        assert crawler.api_token == "test_token"
        assert crawler.zone_id == "test_zone"

    def test_crawl_url_invalid(self, crawler):
        """Test crawling an invalid URL."""
        result = crawler.crawl_url("invalid://url")
        assert result is None

    def test_crawl_urls_empty_list(self, crawler):
        """Test crawling with empty URL list."""
        results = crawler.crawl_urls([])
        assert results == []
