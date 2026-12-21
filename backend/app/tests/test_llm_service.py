"""Tests for LLM service."""

from unittest.mock import Mock, patch

import pytest

from app.core.config import Settings
from app.services.llm import (
    LLMServiceError,
    OllamaProvider,
    get_language_model_provider,
)


@pytest.fixture
def mock_settings():
    """Create mock settings for testing."""
    return Settings(
        secret_key="test-secret-key-at-least-32-characters-long",
        ollama_base_url="http://localhost:11434",
        ollama_code_model="qwen2.5-coder:3b",
        ollama_reasoning_model="deepseek-r1:8b",
        llm_timeout_seconds=30,
    )


@pytest.fixture
def ollama_provider(mock_settings):
    """Create Ollama provider instance."""
    return OllamaProvider(mock_settings)


def test_ollama_provider_initialization(ollama_provider, mock_settings):
    """Test Ollama provider initializes correctly."""
    assert ollama_provider.base_url == "http://localhost:11434"
    assert ollama_provider.timeout == 30
    assert ollama_provider.code_model == "qwen2.5-coder:3b"


def test_chat_success(ollama_provider):
    """Test successful chat completion."""
    with patch('httpx.post') as mock_post:
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "message": {"content": "This is a test response"}
        }
        mock_post.return_value = mock_response
        
        result = ollama_provider.chat(
            [{"role": "user", "content": "test"}],
            model="qwen2.5-coder:3b",
        )
        
        assert result == "This is a test response"
        mock_post.assert_called_once()


def test_chat_model_not_found(ollama_provider):
    """Test error when model is not found."""
    with patch('httpx.post') as mock_post:
        import httpx
        
        mock_response = Mock()
        mock_response.status_code = 404
        mock_post.side_effect = httpx.HTTPStatusError(
            "Not found",
            request=Mock(),
            response=mock_response,
        )
        
        with pytest.raises(LLMServiceError, match="could not find model"):
            ollama_provider.chat(
                [{"role": "user", "content": "test"}],
                model="nonexistent-model",
            )


def test_chat_connection_error(ollama_provider):
    """Test error when cannot connect to Ollama."""
    with patch('httpx.post') as mock_post:
        import httpx
        
        mock_post.side_effect = httpx.RequestError("Connection failed")
        
        with pytest.raises(LLMServiceError, match="Could not reach Ollama"):
            ollama_provider.chat(
                [{"role": "user", "content": "test"}],
                model="qwen2.5-coder:3b",
            )


def test_chat_invalid_response(ollama_provider):
    """Test error when response is invalid."""
    with patch('httpx.post') as mock_post:
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {"invalid": "structure"}
        mock_post.return_value = mock_response
        
        with pytest.raises(LLMServiceError, match="empty response"):
            ollama_provider.chat(
                [{"role": "user", "content": "test"}],
                model="qwen2.5-coder:3b",
            )


def test_health_check_success(ollama_provider):
    """Test successful health check."""
    with patch('httpx.get') as mock_get:
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "models": [
                {"name": "qwen2.5-coder:3b"},
                {"name": "deepseek-r1:8b"},
                {"name": "other:latest"},
            ]
        }
        mock_get.return_value = mock_response
        
        health = ollama_provider.health_check()
        
        assert health["status"] == "healthy"
        assert health["available"] is True
        assert health["code_model_available"] is True
        assert health["reasoning_model_available"] is True
        assert "qwen2.5-coder:3b" in health["available_models"]
        assert "deepseek-r1:8b" in health["available_models"]


def test_health_check_missing_model(ollama_provider):
    """Test health check when model is missing."""
    with patch('httpx.get') as mock_get:
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "models": [
                {"name": "some-other-model:latest"},
            ]
        }
        mock_get.return_value = mock_response
        
        health = ollama_provider.health_check()
        
        assert health["status"] == "degraded"
        assert health["code_model_available"] is False
        assert "Missing models" in health["message"]


def test_health_check_connection_error(ollama_provider):
    """Test health check when cannot connect."""
    with patch('httpx.get') as mock_get:
        import httpx
        
        mock_get.side_effect = httpx.RequestError("Connection failed")
        
        health = ollama_provider.health_check()
        
        assert health["status"] == "unavailable"
        assert health["available"] is False
        assert "not running" in health["message"]


def test_get_language_model_provider_ollama(mock_settings):
    """Test getting Ollama provider."""
    provider = get_language_model_provider(mock_settings)
    assert isinstance(provider, OllamaProvider)


def test_get_language_model_provider_unsupported():
    """Test error with unsupported provider."""
    settings = Settings(
        secret_key="test-secret-key-at-least-32-characters-long",
        llm_provider="unsupported",
    )
    
    with pytest.raises(LLMServiceError, match="Unsupported.*PROVIDER"):
        get_language_model_provider(settings)
