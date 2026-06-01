"""Embedding pipeline with model abstraction layer. Default: BGE-M3."""

from abc import ABC, abstractmethod
from typing import Any

from app.core.config.settings import settings
from app.core.logging.setup import get_logger

logger = get_logger(__name__)


class BaseEmbeddingModel(ABC):
    @abstractmethod
    def embed(self, texts: list[str]) -> list[list[float]]:
        ...

    @abstractmethod
    def embed_query(self, text: str) -> list[float]:
        ...

    @property
    @abstractmethod
    def dimension(self) -> int:
        ...

    @property
    @abstractmethod
    def model_name(self) -> str:
        ...


class BGEM3Embedding(BaseEmbeddingModel):
    """BGE-M3 embedding model via sentence-transformers (FlagEmbedding)."""

    _instance: "BGEM3Embedding | None" = None
    _model: Any = None

    def __new__(cls) -> "BGEM3Embedding":
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def _load_model(self) -> None:
        if self._model is not None:
            return
        try:
            from FlagEmbedding import BGEM3FlagModel
            logger.info("Loading BGE-M3 model: %s", settings.embedding_model)
            self._model = BGEM3FlagModel(
                settings.embedding_model,
                use_fp16=(settings.embedding_device != "cpu"),
            )
            logger.info("BGE-M3 model loaded successfully")
        except ImportError:
            logger.warning("FlagEmbedding not available, falling back to sentence-transformers")
            from sentence_transformers import SentenceTransformer
            self._model = SentenceTransformer(settings.embedding_model, device=settings.embedding_device)

    def embed(self, texts: list[str]) -> list[list[float]]:
        self._load_model()
        batch_size = settings.embedding_batch_size

        all_embeddings: list[list[float]] = []
        for i in range(0, len(texts), batch_size):
            batch = texts[i : i + batch_size]
            try:
                from FlagEmbedding import BGEM3FlagModel
                if isinstance(self._model, BGEM3FlagModel):
                    result = self._model.encode(batch)
                    embeddings = result["dense_vecs"] if isinstance(result, dict) else result
                    all_embeddings.extend(embeddings.tolist() if hasattr(embeddings, "tolist") else embeddings)
                    continue
            except (ImportError, AttributeError):
                pass

            embeddings = self._model.encode(batch, normalize_embeddings=True)
            all_embeddings.extend(embeddings.tolist() if hasattr(embeddings, "tolist") else embeddings)

        return all_embeddings

    def embed_query(self, text: str) -> list[float]:
        result = self.embed([text])
        return result[0]

    @property
    def dimension(self) -> int:
        return settings.qdrant_vector_size

    @property
    def model_name(self) -> str:
        return settings.embedding_model


_embedding_model: BaseEmbeddingModel | None = None


def get_embedding_model() -> BaseEmbeddingModel:
    global _embedding_model
    if _embedding_model is None:
        _embedding_model = BGEM3Embedding()
    return _embedding_model


def generate_embeddings(chunks: list[dict[str, Any]]) -> list[dict[str, Any]]:
    model = get_embedding_model()
    texts = [chunk["content"] for chunk in chunks]

    if not texts:
        return chunks

    logger.info("Generating embeddings for %d chunks using %s", len(texts), model.model_name)
    embeddings = model.embed(texts)

    for chunk, embedding in zip(chunks, embeddings):
        chunk["embedding"] = embedding

    logger.info("Generated %d embeddings (dim=%d)", len(embeddings), model.dimension)
    return chunks
