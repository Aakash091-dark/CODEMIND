"""Tests for embedding service."""

import pytest

from app.services.embeddings import EmbeddingService, EmbeddingServiceError


@pytest.fixture
def embedding_service():
    """Create embedding service instance."""
    return EmbeddingService()


def test_embed_text_returns_vector(embedding_service):
    """Test that embedding returns a 384-dimensional vector."""
    text = "def hello_world():\n    return 'Hello, World!'"
    embedding = embedding_service.embed_text(text)
    
    assert isinstance(embedding, list)
    assert len(embedding) == 384
    assert all(isinstance(x, float) for x in embedding)


def test_embed_text_empty_raises_error(embedding_service):
    """Test that empty text raises an error."""
    with pytest.raises(EmbeddingServiceError, match="Cannot embed empty text"):
        embedding_service.embed_text("")
    
    with pytest.raises(EmbeddingServiceError, match="Cannot embed empty text"):
        embedding_service.embed_text("   ")


def test_embed_batch_returns_multiple_vectors(embedding_service):
    """Test batch embedding returns multiple vectors."""
    texts = [
        "def function_one(): pass",
        "class MyClass: pass",
        "import numpy as np",
    ]
    embeddings = embedding_service.embed_batch(texts)
    
    assert len(embeddings) == 3
    assert all(len(emb) == 384 for emb in embeddings)


def test_embed_batch_empty_list_returns_empty(embedding_service):
    """Test that empty batch returns empty list."""
    embeddings = embedding_service.embed_batch([])
    assert embeddings == []


def test_embed_batch_all_empty_raises_error(embedding_service):
    """Test that batch with all empty texts raises error."""
    with pytest.raises(EmbeddingServiceError, match="Cannot embed batch with all empty texts"):
        embedding_service.embed_batch(["", "   ", ""])


def test_cosine_similarity_identical_vectors(embedding_service):
    """Test that identical vectors have similarity of 1.0."""
    text = "def test_function(): pass"
    embedding = embedding_service.embed_text(text)
    
    similarity = embedding_service.cosine_similarity(embedding, embedding)
    assert 0.99 <= similarity <= 1.01  # Allow small floating point error


def test_cosine_similarity_different_vectors(embedding_service):
    """Test that different vectors have similarity between -1 and 1."""
    emb1 = embedding_service.embed_text("machine learning algorithm")
    emb2 = embedding_service.embed_text("database query optimization")
    
    similarity = embedding_service.cosine_similarity(emb1, emb2)
    assert -1.0 <= similarity <= 1.0


def test_cosine_similarity_similar_texts_high_score(embedding_service):
    """Test that similar texts have high similarity."""
    emb1 = embedding_service.embed_text("calculate sum of numbers")
    emb2 = embedding_service.embed_text("compute total of values")
    
    similarity = embedding_service.cosine_similarity(emb1, emb2)
    assert similarity > 0.5  # Should be relatively similar


def test_embeddings_are_normalized(embedding_service):
    """Test that embeddings are normalized (unit vectors)."""
    import numpy as np
    
    text = "test normalization"
    embedding = embedding_service.embed_text(text)
    
    norm = np.linalg.norm(embedding)
    assert 0.99 <= norm <= 1.01  # Should be approximately 1.0


def test_model_lazy_loading(embedding_service):
    """Test that model is only loaded when needed."""
    # Model should be None initially
    assert embedding_service._model is None
    
    # First access loads the model
    _ = embedding_service.model
    assert embedding_service._model is not None
    
    # Second access reuses the model
    model_ref = embedding_service._model
    _ = embedding_service.model
    assert embedding_service._model is model_ref
