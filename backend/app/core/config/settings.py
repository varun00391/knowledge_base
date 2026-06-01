from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

ROOT_DIR = Path(__file__).resolve().parents[3]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=str(ROOT_DIR / ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "KnowledgeOS"
    app_env: str = "development"
    log_level: str = "INFO"

    backend_host: str = "0.0.0.0"
    backend_port: int = 8000
    cors_origins: str = "http://localhost:3000"

    mongodb_url: str = "mongodb://localhost:27017"
    mongodb_db_name: str = "knowledgeos"

    redis_url: str = "redis://localhost:6379/0"

    minio_endpoint: str = "localhost:9000"
    minio_access_key: str = "minioadmin"
    minio_secret_key: str = "minioadmin"
    minio_bucket: str = "knowledgeos-files"
    minio_secure: bool = False

    qdrant_host: str = "localhost"
    qdrant_port: int = 6333
    qdrant_collection: str = "knowledgeos_vectors"
    qdrant_vector_size: int = 1024

    typesense_host: str = "localhost"
    typesense_port: int = 8108
    typesense_api_key: str = "knowledgeos-typesense-key"
    typesense_collection: str = "knowledgeos_chunks"

    embedding_model: str = "BAAI/bge-m3"
    embedding_device: str = "cpu"
    embedding_batch_size: int = 32

    chunk_size_tokens: int = 800
    chunk_overlap_tokens: int = 100

    # LLM (default: Groq; swap provider via LLM_PROVIDER)
    llm_provider: str = "groq"
    llm_api_key: str = ""
    llm_base_url: str = ""
    llm_model: str = ""
    groq_api_key: str = ""
    groq_model: str = "llama-3.3-70b-versatile"
    openai_api_key: str = ""
    openai_model: str = "gpt-4o-mini"
    azure_openai_api_key: str = ""
    azure_openai_base_url: str = ""
    azure_openai_model: str = "gpt-4o-mini"
    ollama_base_url: str = "http://localhost:11434/v1"
    ollama_model: str = "llama3.2"

    # Phase 2 RAG
    rag_retrieval_limit: int = 20
    rag_top_k: int = 10
    rag_rerank_top_k: int = 5
    rag_rrf_k: int = 60
    rag_max_context_tokens: int = 8000
    rag_enable_llm_router: bool = True
    rag_enable_answer_validation: bool = True
    rag_enable_llm_compression: bool = True
    reranker_model: str = "cross-encoder/ms-marco-MiniLM-L-6-v2"
    rag_cross_encoder_enabled: bool = True

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]


settings = Settings()
