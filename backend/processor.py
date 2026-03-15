"""
Content processor module for POC.
Processes crawled content and prepares it for embeddings and storage.
"""

import logging
from typing import List, Dict, Optional
import re

logger = logging.getLogger(__name__)


class ContentProcessor:
    """Process crawled content for AI analysis and embedding."""

    @staticmethod
    def extract_text_sections(markdown: str, max_sections: int = 5) -> List[str]:
        """
        Extract major text sections from markdown content.

        Args:
            markdown: Markdown content
            max_sections: Maximum number of sections to extract

        Returns:
            List of text sections
        """
        # Split by headers (# ## ###)
        sections = re.split(r'\n#+\s+', markdown)
        sections = [s.strip() for s in sections if s.strip()]

        return sections[:max_sections]

    @staticmethod
    def clean_text(text: str) -> str:
        """
        Clean text by removing extra whitespace and special characters.

        Args:
            text: Raw text

        Returns:
            Cleaned text
        """
        # Remove multiple newlines
        text = re.sub(r'\n\n+', '\n', text)
        # Remove extra spaces
        text = re.sub(r' +', ' ', text)
        return text.strip()

    @staticmethod
    def extract_metadata(page: Dict) -> Dict:
        """
        Extract metadata from a crawled page.

        Args:
            page: Page dictionary with url and markdown

        Returns:
            Metadata dictionary
        """
        url = page.get('url', '')
        markdown = page.get('markdown', '')

        # Extract title from markdown or URL
        title_match = re.search(r'^#\s+(.+?)(?:\n|$)', markdown)
        title = title_match.group(1) if title_match else url.split('/')[-1] or 'Unknown'

        # Extract word count
        word_count = len(markdown.split())

        # Extract sections
        sections = ContentProcessor.extract_text_sections(markdown)

        return {
            'url': url,
            'title': title,
            'word_count': word_count,
            'sections_count': len(sections),
            'sections': sections,
        }

    @staticmethod
    def process_pages(pages: List[Dict]) -> List[Dict]:
        """
        Process a list of crawled pages.

        Args:
            pages: List of crawled pages

        Returns:
            List of processed pages with metadata
        """
        processed = []

        for page in pages:
            try:
                metadata = ContentProcessor.extract_metadata(page)
                processed.append({
                    **page,
                    'metadata': metadata,
                    'cleaned_text': ContentProcessor.clean_text(page.get('markdown', '')),
                })
                logger.info(f"Processed: {metadata['title']} ({metadata['word_count']} words)")
            except Exception as e:
                logger.error(f"Error processing page {page.get('url')}: {e}")

        return processed


if __name__ == "__main__":
    # Test the processor
    from crawler.cloudflare_crawl_mock import MOCK_PYTHON_DOCS

    logger.basicConfig(level=logging.INFO)

    logger.info("=" * 70)
    logger.info("CONTENT PROCESSOR - POC TEST")
    logger.info("=" * 70)

    processor = ContentProcessor()
    processed = processor.process_pages(MOCK_PYTHON_DOCS)

    logger.info(f"\nProcessed {len(processed)} pages:\n")

    for page in processed:
        metadata = page['metadata']
        logger.info(f"Title: {metadata['title']}")
        logger.info(f"URL: {metadata['url']}")
        logger.info(f"Words: {metadata['word_count']}")
        logger.info(f"Sections: {metadata['sections_count']}")
        logger.info(f"Content Preview: {page['cleaned_text'][:150]}...")
        logger.info("")
