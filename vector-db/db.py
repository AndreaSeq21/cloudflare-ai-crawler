"""
Vector database operations for storing and retrieving embeddings.
Uses Pinecone for scalable vector search.
"""

import logging
import os
from typing import Dict, List, Optional, Tuple
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)

try:
    from pinecone import Pinecone
    PINECONE_AVAILABLE = True
except ImportError:
    PINECONE_AVAILABLE = False
    logger.warning("Pinecone not available - install with: pip install pinecone-client")


class VectorDatabase:
    """Vector database operations using Pinecone."""

    def __init__(
        self,
        api_key: Optional[str] = None,
        environment: Optional[str] = None,
        index_name: Optional[str] = None,
    ):
        """
        Initialize vector database connection.

        Args:
            api_key: Pinecone API key (defaults to env variable)
            environment: Pinecone environment (defaults to env variable)
            index_name: Index name in Pinecone (defaults to env variable)
        """
        self.api_key = api_key or os.getenv("PINECONE_API_KEY")
        self.environment = environment or os.getenv("PINECONE_ENVIRONMENT")
        self.index_name = index_name or os.getenv("PINECONE_INDEX_NAME", "cloudflare-ai-crawler")

        if not self.api_key:
            raise ValueError("PINECONE_API_KEY must be set in .env or provided")

        if PINECONE_AVAILABLE:
            try:
                self.client = Pinecone(api_key=self.api_key)
                self.index = self.client.Index(self.index_name)
                logger.info(f"Connected to Pinecone index: {self.index_name}")
            except Exception as e:
                logger.error(f"Failed to connect to Pinecone: {e}")
                self.index = None
        else:
            self.index = None

    def store_embedding(
        self, embedding_id: str, embedding: List[float], metadata: Dict
    ) -> bool:
        """
        Store an embedding in the vector database.

        Args:
            embedding_id: Unique identifier for the embedding
            embedding: Vector embedding (list of floats)
            metadata: Associated metadata (url, title, etc.)

        Returns:
            True if successful, False otherwise
        """
        if not self.index:
            logger.warning("[MOCK] Would store embedding (Pinecone not available)")
            return True

        try:
            # Prepare metadata
            meta = {
                **metadata,
                "id": embedding_id,
            }

            # Upsert to Pinecone
            self.index.upsert(
                vectors=[
                    (embedding_id, embedding, meta)
                ]
            )

            logger.info(f"Stored embedding: {embedding_id}")
            return True

        except Exception as e:
            logger.error(f"Error storing embedding {embedding_id}: {e}")
            return False

    def store_embeddings_batch(
        self, embeddings_data: List[Tuple[str, List[float], Dict]]
    ) -> int:
        """
        Store multiple embeddings in batch.

        Args:
            embeddings_data: List of (id, embedding, metadata) tuples

        Returns:
            Number of embeddings stored
        """
        if not self.index:
            logger.warning(
                f"[MOCK] Would store {len(embeddings_data)} embeddings (Pinecone not available)"
            )
            return len(embeddings_data)

        try:
            vectors = [
                (emb_id, embedding, {"id": emb_id, **metadata})
                for emb_id, embedding, metadata in embeddings_data
            ]

            # Pinecone upsert (handles both create and update)
            self.index.upsert(vectors=vectors)

            logger.info(f"Stored {len(vectors)} embeddings in batch")
            return len(vectors)

        except Exception as e:
            logger.error(f"Error storing embeddings batch: {e}")
            return 0

    def query_embeddings(
        self, query_vector: List[float], top_k: int = 10, filter_metadata: Optional[Dict] = None
    ) -> List[Dict]:
        """
        Query embeddings from the vector database using semantic similarity.

        Args:
            query_vector: Query embedding vector
            top_k: Number of top results to return
            filter_metadata: Optional metadata filter

        Returns:
            List of matching embeddings with metadata and scores
        """
        if not self.index:
            logger.warning("[MOCK] Would query embeddings (Pinecone not available)")
            return []

        try:
            results = self.index.query(
                vector=query_vector,
                top_k=top_k,
                include_metadata=True,
            )

            matches = []
            for match in results.get("matches", []):
                matches.append({
                    "id": match.get("id"),
                    "score": match.get("score"),
                    "metadata": match.get("metadata", {}),
                })

            logger.info(f"Found {len(matches)} matching embeddings")
            return matches

        except Exception as e:
            logger.error(f"Error querying embeddings: {e}")
            return []

    def delete_embedding(self, embedding_id: str) -> bool:
        """
        Delete an embedding from the database.

        Args:
            embedding_id: ID of embedding to delete

        Returns:
            True if successful, False otherwise
        """
        if not self.index:
            logger.warning(f"[MOCK] Would delete embedding {embedding_id}")
            return True

        try:
            self.index.delete(ids=[embedding_id])
            logger.info(f"Deleted embedding: {embedding_id}")
            return True

        except Exception as e:
            logger.error(f"Error deleting embedding {embedding_id}: {e}")
            return False

    def delete_embeddings_by_metadata(self, metadata_filter: Dict) -> int:
        """
        Delete embeddings matching metadata criteria.

        Args:
            metadata_filter: Metadata filter criteria

        Returns:
            Number of embeddings deleted
        """
        if not self.index:
            logger.warning("[MOCK] Would delete embeddings by metadata filter")
            return 0

        try:
            # Note: Pinecone doesn't have direct delete-by-metadata
            # This would need to be implemented with query + delete loop
            logger.info(f"Would delete embeddings matching: {metadata_filter}")
            return 0

        except Exception as e:
            logger.error(f"Error deleting embeddings: {e}")
            return 0

    def get_index_stats(self) -> Dict:
        """
        Get statistics about the index.

        Returns:
            Dictionary with index statistics
        """
        if not self.index:
            return {"status": "not_connected"}

        try:
            stats = self.index.describe_index_stats()
            return {
                "dimension": stats.get("dimension"),
                "index_fullness": stats.get("index_fullness"),
                "total_vector_count": stats.get("total_vector_count"),
                "namespaces": stats.get("namespaces", {}),
            }

        except Exception as e:
            logger.error(f"Error getting index stats: {e}")
            return {"error": str(e)}
