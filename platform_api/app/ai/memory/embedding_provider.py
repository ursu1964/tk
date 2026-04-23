from __future__ import annotations

import json
import math
import re
from abc import ABC, abstractmethod
from typing import Any
from urllib import error, request

from app.core.config import settings

TOKEN_RE = re.compile(r"[a-z0-9]{3,}")
STOPWORDS = {
    "and",
    "the",
    "for",
    "with",
    "from",
    "that",
    "this",
    "was",
    "were",
    "have",
    "has",
    "had",
    "are",
    "but",
    "not",
    "you",
    "your",
    "our",
    "their",
    "incident",
    "ticket",
    "system",
    "case",
    "memory",
    "action",
    "result",
}


def build_embedding_text(*parts: Any) -> str:
    values: list[str] = []
    for part in parts:
        if part in (None, ""):
            continue
        if isinstance(part, str):
            values.append(part)
        elif isinstance(part, (int, float, bool)):
            values.append(str(part))
        elif isinstance(part, dict):
            values.extend(build_embedding_text(*part.values()).split())
        elif isinstance(part, (list, tuple, set)):
            values.extend(build_embedding_text(*list(part)).split())
        else:
            values.append(str(part))
    return " ".join(values)


def _normalize(text: str) -> list[str]:
    return [token for token in TOKEN_RE.findall(text.lower()) if token not in STOPWORDS]


def _hash_vector(text: str, *, dim: int = 16) -> list[float]:
    tokens = _normalize(text)
    if not tokens:
        return [0.0] * dim
    vector = [0.0] * dim
    for token in tokens:
        bucket = sum(ord(ch) for ch in token) % dim
        vector[bucket] += 1.0
    norm = math.sqrt(sum(value * value for value in vector)) or 1.0
    return [round(value / norm, 6) for value in vector]


class EmbeddingProvider(ABC):
    name = "base"
    version = "1"
    kind = "heuristic"

    @abstractmethod
    def embed_text(self, text: str) -> list[float]:
        raise NotImplementedError


class HashEmbeddingProvider(EmbeddingProvider):
    name = "hash"
    version = "1"
    kind = "heuristic"

    def embed_text(self, text: str) -> list[float]:
        return _hash_vector(text)


class OpenAIEmbeddingProvider(EmbeddingProvider):
    name = "openai"
    kind = "semantic"

    def __init__(self, *, api_key: str, model: str, base_url: str, timeout_seconds: int = 20) -> None:
        self.api_key = api_key
        self.model = model
        self.base_url = base_url.rstrip("/")
        self.timeout_seconds = timeout_seconds
        self.version = model

    def embed_text(self, text: str) -> list[float]:
        payload = json.dumps({"model": self.model, "input": text}).encode("utf-8")
        req = request.Request(
            f"{self.base_url}/embeddings",
            data=payload,
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
            },
            method="POST",
        )
        try:
            with request.urlopen(req, timeout=self.timeout_seconds) as resp:
                body = json.loads(resp.read().decode("utf-8"))
        except (error.URLError, TimeoutError, ValueError, OSError, json.JSONDecodeError):
            return _hash_vector(text)
        data = body.get("data") if isinstance(body, dict) else None
        if isinstance(data, list) and data:
            vector = data[0].get("embedding") if isinstance(data[0], dict) else None
            if isinstance(vector, list):
                result: list[float] = []
                for value in vector:
                    try:
                        result.append(float(value))
                    except (TypeError, ValueError):
                        continue
                if result:
                    return result
        return _hash_vector(text)


def get_embedding_provider() -> EmbeddingProvider:
    provider_name = str(settings.EMBEDDING_PROVIDER or "hash").strip().lower()
    if provider_name == "openai" and settings.EMBEDDING_API_KEY:
        return OpenAIEmbeddingProvider(
            api_key=str(settings.EMBEDDING_API_KEY),
            model=str(settings.EMBEDDING_MODEL or "text-embedding-3-small"),
            base_url=str(settings.EMBEDDING_API_BASE_URL or "https://api.openai.com/v1"),
            timeout_seconds=int(settings.EMBEDDING_TIMEOUT_SECONDS or 20),
        )
    return HashEmbeddingProvider()


def build_embedding_bundle(*parts: Any) -> dict[str, Any]:
    text = build_embedding_text(*parts)
    provider = get_embedding_provider()
    vector = provider.embed_text(text)
    model_name = getattr(provider, "model", None) or f"{provider.name}_v{provider.version}"
    return {
        "global_embedding": vector,
        "embedding_model": model_name,
        "embedding_version": provider.version,
        "embedding_kind": provider.kind,
        "embedding_provider": provider.name,
        "embedding_text": text,
    }
