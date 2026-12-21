"""Provider interface and Ollama implementation for repository intelligence."""

import logging
from typing import Protocol

import httpx

from app.core.config import Settings, get_settings

logger = logging.getLogger(__name__)


class LLMServiceError(Exception):
    pass


class LanguageModelProvider(Protocol):
    def chat(
        self,
        messages: list[dict[str, str]],
        *,
        model: str,
    ) -> str: ...
    
    def health_check(self) -> dict[str, str | bool]: ...


class OllamaProvider:
    def __init__(self, settings: Settings) -> None:
        self.base_url = settings.ollama_base_url.rstrip("/")
        self.timeout = settings.llm_timeout_seconds
        self.code_model = settings.ollama_code_model
        self.reasoning_model = settings.ollama_reasoning_model

    def chat(
        self,
        messages: list[dict[str, str]],
        *,
        model: str,
    ) -> str:
        try:
            response = httpx.post(
                f"{self.base_url}/api/chat",
                json={
                    "model": model,
                    "messages": messages,
                    "stream": False,
                },
                timeout=self.timeout,
            )
            response.raise_for_status()
            payload = response.json()
        except httpx.HTTPStatusError as exc:
            if exc.response.status_code == 404:
                raise LLMServiceError(
                    f"Ollama could not find model '{model}'. Pull the model and try again."
                ) from None
            raise LLMServiceError(
                f"Ollama returned an error (HTTP {exc.response.status_code})."
            ) from None
        except httpx.RequestError:
            raise LLMServiceError(
                "Could not reach Ollama. Start Ollama and verify CODEMIND_OLLAMA_BASE_URL."
            ) from None
        except ValueError:
            raise LLMServiceError("Ollama returned an invalid response.") from None

        message = payload.get("message") if isinstance(payload, dict) else None
        content = message.get("content") if isinstance(message, dict) else None
        if not isinstance(content, str) or not content.strip():
            raise LLMServiceError("Ollama returned an empty response.")
        return content.strip()
    
    def health_check(self) -> dict[str, str | bool]:
        """
        Check Ollama availability and model status.
        
        Returns:
            Dict with status, available models, and any issues
        """
        try:
            # Check if Ollama is running
            response = httpx.get(f"{self.base_url}/api/tags", timeout=5)
            response.raise_for_status()
            data = response.json()
            
            available_models = []
            if isinstance(data, dict) and "models" in data:
                for model in data.get("models", []):
                    if isinstance(model, dict) and "name" in model:
                        # Store full model name including tag
                        available_models.append(model["name"])
            
            # Check if required models are available
            # Match with or without explicit tag
            code_model_available = any(
                model.startswith(self.code_model) or model == self.code_model
                for model in available_models
            )
            reasoning_model_available = any(
                model.startswith(self.reasoning_model) or model == self.reasoning_model
                for model in available_models
            )
            
            status = "healthy" if code_model_available else "degraded"
            
            return {
                "status": status,
                "available": True,
                "base_url": self.base_url,
                "code_model": self.code_model,
                "code_model_available": code_model_available,
                "reasoning_model": self.reasoning_model,
                "reasoning_model_available": reasoning_model_available,
                "available_models": available_models,
                "message": (
                    "All models available" if code_model_available and reasoning_model_available
                    else f"Missing models. Pull with: ollama pull {self.code_model}"
                ),
            }
        except httpx.RequestError:
            logger.warning("Ollama health check failed: could not connect")
            return {
                "status": "unavailable",
                "available": False,
                "base_url": self.base_url,
                "message": "Ollama is not running. Start it with: ollama serve",
            }
        except Exception as exc:
            logger.error(f"Ollama health check failed: {exc}")
            return {
                "status": "error",
                "available": False,
                "base_url": self.base_url,
                "message": f"Health check error: {str(exc)[:200]}",
            }


def get_language_model_provider(
    settings: Settings | None = None,
) -> LanguageModelProvider:
    configured = settings or get_settings()
    if configured.llm_provider.lower() == "ollama":
        return OllamaProvider(configured)
    raise LLMServiceError(
        f"Unsupported CODEMIND_LLM_PROVIDER '{configured.llm_provider}'. "
        "Currently supported provider: ollama."
    )


def code_model(settings: Settings | None = None) -> str:
    return (settings or get_settings()).ollama_code_model


def reasoning_model(settings: Settings | None = None) -> str:
    return (settings or get_settings()).ollama_reasoning_model

