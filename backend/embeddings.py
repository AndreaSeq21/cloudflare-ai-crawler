"""
Embedding generation module using OpenAI API.
Converts text content into vector embeddings for semantic search.
"""

import logging
import os
from typing import List, Dict, Optional
from dotenv import load_dotenv
from openai import OpenAI, RateLimitError, AuthenticationError

load_dotenv()

logger = logging.getLogger(__name__)

# Initialize OpenAI client
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
if OPENAI_API_KEY:
    client = OpenAI(api_key=OPENAI_API_KEY)
else:
    client = None


class EmbeddingGenerator:
    """Generate embeddings using OpenAI's embedding models."""

    # Using text-embedding-3-small (cheaper and faster)
    DEFAULT_MODEL = "text-embedding-3-small"
    # Dimension: 1536 for small model

    def __init__(self, model: str = DEFAULT_MODEL):
        """
        Initialize the embedding generator.

        Args:
            model: OpenAI embedding model to use
        """
        if not OPENAI_API_KEY:
            raise ValueError(
                "OPENAI_API_KEY must be set in .env"
            )
        if not client:
            raise ValueError("OpenAI client not initialized")

        self.model = model
        self.client = client
        logger.info(f"Initialized EmbeddingGenerator with model: {model}")

    def generate_embedding(self, text: str) -> Optional[List[float]]:
        """
        Generate a single embedding for text.

        Args:
            text: Text to embed

        Returns:
            Embedding vector or None if failed
        """
        try:
            if not text or len(text.strip()) == 0:
                logger.warning("Empty text provided for embedding")
                return None

            # Truncate text to avoid token limits (max ~8000 tokens)
            max_chars = 30000
            if len(text) > max_chars:
                logger.warning(
                    f"Text truncated from {len(text)} to {max_chars} characters"
                )
                text = text[:max_chars]

            response = self.client.embeddings.create(
                input=text,
                model=self.model
            )

            embedding = response.data[0].embedding
            logger.debug(f"Generated embedding with dimension: {len(embedding)}")
            return embedding

        except RateLimitError:
            logger.error("OpenAI rate limit reached")
            return None
        except AuthenticationError:
            logger.error("OpenAI authentication failed - check API key")
            return None
        except Exception as e:
            logger.error(f"Error generating embedding: {e}")
            return None

    def generate_embeddings_batch(
        self, texts: List[str], batch_size: int = 10
    ) -> List[Dict]:
        """
        Generate embeddings for multiple texts in batches.

        Args:
            texts: List of texts to embed
            batch_size: Number of texts per batch

        Returns:
            List of dictionaries with text and embedding
        """
        results = []

        for i in range(0, len(texts), batch_size):
            batch = texts[i : i + batch_size]
            logger.info(f"Processing batch {i // batch_size + 1}")

            try:
                # Truncate texts
                batch_truncated = [
                    text[:30000] if len(text) > 30000 else text
                    for text in batch
                ]

                response = self.client.embeddings.create(
                    input=batch_truncated,
                    model=self.model
                )

                for j, item in enumerate(response.data):
                    results.append({
                        "text": batch[j],
                        "embedding": item.embedding,
                        "index": item.index,
                    })

            except Exception as e:
                logger.error(f"Error in batch {i // batch_size + 1}: {e}")
                continue

        logger.info(f"Generated {len(results)} embeddings from {len(texts)} texts")
        return results

    def embed_processed_pages(
        self, processed_pages: List[Dict]
    ) -> List[Dict]:
        """
        Generate embeddings for processed pages.

        Args:
            processed_pages: List of processed page dictionaries with 'cleaned_text'

        Returns:
            List of pages with embeddings added
        """
        pages_with_embeddings = []

        for page in processed_pages:
            url = page.get("url", "")
            cleaned_text = page.get("cleaned_text", "")

            logger.info(f"Generating embedding for: {url}")

            embedding = self.generate_embedding(cleaned_text)

            if embedding:
                pages_with_embeddings.append({
                    **page,
                    "embedding": embedding,
                    "embedding_model": self.model,
                    "embedding_dimension": len(embedding),
                })
            else:
                logger.warning(f"Failed to generate embedding for: {url}")

        return pages_with_embeddings

    def embed_text_sections(self, sections: List[str]) -> List[Dict]:
        """
        Generate embeddings for individual text sections.
        Useful for creating more granular embeddings.

        Args:
            sections: List of text sections

        Returns:
            List of dictionaries with section text and embedding
        """
        results = []
        batch_size = 10

        for i in range(0, len(sections), batch_size):
            batch = sections[i : i + batch_size]

            try:
                response = self.client.embeddings.create(
                    input=batch,
                    model=self.model
                )

                for j, item in enumerate(response.data):
                    results.append({
                        "text": batch[j],
                        "embedding": item.embedding,
                        "section_index": i + j,
                    })

            except Exception as e:
                logger.error(f"Error embedding section batch: {e}")
                continue

        logger.info(f"Generated embeddings for {len(results)} sections")
        return results


if __name__ == "__main__":
    # Test the embedding generator with mock data
    logging.basicConfig(level=logging.INFO)

    logger.info("=" * 70)
    logger.info("EMBEDDING GENERATOR - POC TEST")
    logger.info("=" * 70)

    # Sample texts
    sample_texts = [
        "Python is a high-level programming language known for its simplicity.",
        "JavaScript is commonly used for web development.",
        "Machine learning involves training algorithms on data.",
    ]

    try:
        generator = EmbeddingGenerator()

        logger.info("\n[TEST 1] Single Embedding\n")
        embedding = generator.generate_embedding(sample_texts[0])
        if embedding:
            logger.info(f"Generated embedding dimension: {len(embedding)}")
            logger.info(f"First 5 values: {embedding[:5]}")

        logger.info("\n[TEST 2] Batch Embeddings\n")
        results = generator.generate_embeddings_batch(sample_texts)
        logger.info(f"Generated {len(results)} embeddings")
        for result in results:
            logger.info(f"  Text: {result['text'][:50]}...")
            logger.info(f"  Dimension: {len(result['embedding'])}\n")

    except ValueError as e:
        logger.error(f"Configuration error: {e}")
        logger.info(
            "\nTo use real embeddings, set OPENAI_API_KEY in .env"
        )
