"""Embedding service using sentence-transformers for local vector generation."""

import logging
from functools import lru_cache
from typing import Any

import numpy as np

logger = logging.getLogger(__name__)


class EmbeddingServiceError(Exception):
    """Raised when embedding generation fails."""


class EmbeddingService:
    """Local embedding service using sentence-transformers."""
    
    MODEL_NAME = "all-MiniLM-L6-v2"  # 384-dimensional embeddings, fast and efficient
    EMBEDDING_DIM = 384
    
    def __init__(self) -> None:
        self._model: Any | None = None
    
    @property
    def model(self) -> Any:
        """Lazy-load the sentence transformer model."""
        if self._model is None:
            try:
                from sentence_transformers import SentenceTransformer
                logger.info(f"Loading embedding model: {self.MODEL_NAME}")
                self._model = SentenceTransformer(self.MODEL_NAME)
                logger.info("Embedding model loaded successfully")
            except ImportError as exc:
                raise EmbeddingServiceError(
                    "sentence-transformers is not installed. "
                    "Install it with: pip install sentence-transformers"
                ) from exc
            except Exception as exc:
                raise EmbeddingServiceError(
                    f"Failed to load embedding model: {exc}"
                ) from exc
        return self._model
    
    def embed_text(self, text: str) -> list[float]:
        """
        Generate embedding vector for a single text.
        
        Args:
            text: Input text to embed
            
        Returns:
            384-dimensional embedding vector
            
        Raises:
            EmbeddingServiceError: If embedding generation fails
        """
        if not text or not text.strip():
            raise EmbeddingServiceError("Cannot embed empty text")
        
        try:
            embedding = self.model.encode(
                text,
                convert_to_numpy=True,
                normalize_embeddings=True,
                show_progress_bar=False,
            )
            return embedding.tolist()
        except Exception as exc:
            raise EmbeddingServiceError(
                f"Failed to generate embedding: {exc}"
            ) from exc
    
    def embed_batch(self, texts: list[str]) -> list[list[float]]:
        """
        Generate embeddings for multiple texts efficiently.
        
        Args:
            texts: List of input texts to embed
            
        Returns:
            List of 384-dimensional embedding vectors
            
        Raises:
            EmbeddingServiceError: If embedding generation fails
        """
        if not texts:
            return []
        
        # Filter out empty texts
        valid_texts = [text for text in texts if text and text.strip()]
        if not valid_texts:
            raise EmbeddingServiceError("Cannot embed batch with all empty texts")
        
        try:
            embeddings = self.model.encode(
                valid_texts,
                convert_to_numpy=True,
                normalize_embeddings=True,
                show_progress_bar=False,
                batch_size=32,
            )
            return embeddings.tolist()
        except Exception as exc:
            raise EmbeddingServiceError(
                f"Failed to generate batch embeddings: {exc}"
            ) from exc
    
    def cosine_similarity(
        self,
        embedding1: list[float],
        embedding2: list[float],
    ) -> float:
        """
        Calculate cosine similarity between two embeddings.
        
        Args:
            embedding1: First embedding vector
            embedding2: Second embedding vector
            
        Returns:
            Similarity score between -1 and 1 (1 = identical, 0 = orthogonal, -1 = opposite)
        """
        vec1 = np.array(embedding1)
        vec2 = np.array(embedding2)
        
        # Vectors should already be normalized, but ensure it
        norm1 = np.linalg.norm(vec1)
        norm2 = np.linalg.norm(vec2)
        
        if norm1 == 0 or norm2 == 0:
            return 0.0
        
        similarity = np.dot(vec1, vec2) / (norm1 * norm2)
        return float(similarity)


@lru_cache(maxsize=1)
def get_embedding_service() -> EmbeddingService:
    """Get cached embedding service instance."""
    return EmbeddingService()
