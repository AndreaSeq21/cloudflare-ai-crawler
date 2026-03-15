import logging
from typing import List, Dict, Optional
import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from crawler.cloudflare_crawl_mock import crawl_and_process_mock
from backend.processor import ContentProcessor
from backend.embeddings import EmbeddingGenerator

# Try to import vector DB - it might not be available
try:
    # Handle the hyphenated directory name
    import importlib.util
    spec = importlib.util.spec_from_file_location(
        "vector_db",
        str(Path(__file__).parent.parent / "vector-db" / "db.py")
    )
    vector_db_module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(vector_db_module)
    VectorDatabase = vector_db_module.VectorDatabase
except (ImportError, AttributeError, FileNotFoundError):
    logger = logging.getLogger(__name__)
    logger.warning("Vector DB module not found")
    VectorDatabase = None

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class CrawlPipeline:
    """End-to-end pipeline for content crawling and embedding."""

    def __init__(
        self,
        use_mock: bool = True,
        embedding_model: str = "text-embedding-3-small",
        pinecone_index: Optional[str] = None,
    ):
        """
        Initialize the pipeline.

        Args:
            use_mock: Use mock crawler or real API
            embedding_model: OpenAI embedding model to use
            pinecone_index: Pinecone index name (optional)
        """
        self.use_mock = use_mock
        self.processor = ContentProcessor()

        # Try to initialize embedding generator
        try:
            self.embedding_gen = EmbeddingGenerator(model=embedding_model)
            self.embeddings_enabled = True
        except ValueError:
            logger.warning("Embeddings disabled - set OPENAI_API_KEY in .env")
            self.embedding_gen = None
            self.embeddings_enabled = False

        # Try to initialize vector database
        try:
            if VectorDatabase is not None:
                self.vector_db = VectorDatabase(index_name=pinecone_index)
                self.vector_db_enabled = self.vector_db.index is not None
            else:
                self.vector_db = None
                self.vector_db_enabled = False
        except ValueError:
            logger.warning("Vector DB disabled - set PINECONE_API_KEY in .env")
            self.vector_db = None
            self.vector_db_enabled = False

    def crawl(self, url: str, limit: int = 5) -> List[Dict]:
        """
        Crawl a URL.

        Args:
            url: URL to crawl
            limit: Maximum pages to crawl

        Returns:
            List of crawled pages
        """
        logger.info(f"Crawling {url} (limit={limit})")

        if self.use_mock:
            pages = crawl_and_process_mock(url, limit=limit)
        else:
            # TODO: Use real Cloudflare API
            raise NotImplementedError("Real API crawling not yet implemented")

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

    def embed(self, processed_pages: List[Dict]) -> List[Dict]:
        """
        Generate embeddings for processed pages.

        Args:
            processed_pages: List of processed pages

        Returns:
            List of pages with embeddings
        """
        if not self.embeddings_enabled:
            logger.warning("Skipping embedding generation (not configured)")
            return processed_pages

        logger.info(f"Generating embeddings for {len(processed_pages)} pages")
        return self.embedding_gen.embed_processed_pages(processed_pages)

    def store(self, pages_with_embeddings: List[Dict]) -> int:
        """
        Store embeddings in vector database.

        Args:
            pages_with_embeddings: List of pages with embeddings

        Returns:
            Number of pages stored
        """
        if not self.vector_db_enabled:
            logger.warning("Skipping storage (vector DB not configured)")
            return 0

        logger.info(f"Storing {len(pages_with_embeddings)} pages in vector DB")

        stored_count = 0
        for i, page in enumerate(pages_with_embeddings):
            embedding_id = f"page_{i}_{hash(page['url']) % 10000}"

            metadata = {
                "url": page.get("url", ""),
                "title": page.get("metadata", {}).get("title", ""),
                "source": "cloudflare-crawler",
            }

            if "embedding" in page:
                success = self.vector_db.store_embedding(
                    embedding_id, page["embedding"], metadata
                )
                if success:
                    stored_count += 1

        logger.info(f"Stored {stored_count} embeddings")
        return stored_count

    def run(self, url: str, limit: int = 5) -> Dict:
        """
        Run the full pipeline.

        Args:
            url: URL to crawl
            limit: Maximum pages to crawl

        Returns:
            Pipeline results
        """
        logger.info("=" * 70)
        logger.info("CRAWL PIPELINE - FULL POC")
        logger.info("=" * 70)

        # Step 1: Crawl
        logger.info("\n[Step 1] CRAWLING")
        pages = self.crawl(url, limit=limit)
        logger.info(f"✓ Crawled {len(pages)} pages")

        # Step 2: Process
        logger.info("\n[Step 2] PROCESSING")
        processed = self.process(pages)
        logger.info(f"✓ Processed {len(processed)} pages")

        # Step 3: Embed
        logger.info("\n[Step 3] EMBEDDING")
        embedded = self.embed(processed)
        logger.info(f"✓ Generated embeddings for {len(embedded)} pages")

        # Step 4: Store
        logger.info("\n[Step 4] STORAGE")
        stored = self.store(embedded)
        logger.info(f"✓ Stored {stored} embeddings")

        # Summary
        logger.info("\n" + "=" * 70)
        logger.info("PIPELINE SUMMARY")
        logger.info("=" * 70)

        for i, page in enumerate(embedded[:3], 1):  # Show first 3
            metadata = page.get("metadata", {})
            logger.info(f"\n[{i}] {metadata.get('title', 'Unknown')}")
            logger.info(f"    URL: {page.get('url')}")
            logger.info(f"    Words: {metadata.get('word_count', 0)}")
            logger.info(f"    Sections: {metadata.get('sections_count', 0)}")
            if "embedding" in page:
                logger.info(f"    Embedding Dim: {page.get('embedding_dimension', 0)}")

        return {
            "success": True,
            "crawled": len(pages),
            "processed": len(processed),
            "embedded": len(embedded),
            "stored": stored,
        }


if __name__ == "__main__":
    # Run example
    pipeline = CrawlPipeline(use_mock=True)

    # Test with Python docs
    result = pipeline.run("https://docs.python.org", limit=3)

    logger.info("\nPipeline Results:")
    logger.info(f"  Crawled: {result['crawled']} pages")
    logger.info(f"  Processed: {result['processed']} pages")
    logger.info(f"  Embedded: {result['embedded']} pages")
    logger.info(f"  Stored: {result['stored']} embeddings")
