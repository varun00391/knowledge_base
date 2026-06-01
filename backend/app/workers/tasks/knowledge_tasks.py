"""Knowledge preparation pipeline tasks: metadata → structure → chunking → enrichment → mapping → parallel indexing."""

from datetime import datetime, timezone

from app.core.constants import FileStatus
from app.core.logging.setup import get_logger
from app.services.knowledge.chunking_service import create_chunks
from app.services.knowledge.metadata_enrichment import enrich_chunks
from app.services.knowledge.metadata_extractor import extract_metadata
from app.services.knowledge.parent_child_mapper import build_relationships
from app.services.knowledge.structure_extractor import extract_structure
from app.services.storage_service import StorageService
from app.workers.celery_app import celery_app
from app.workers.db import get_sync_database

logger = get_logger(__name__)


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


@celery_app.task(name="app.workers.tasks.knowledge_tasks.run_knowledge_pipeline", bind=True, max_retries=2)
def run_knowledge_pipeline(self, file_id: str) -> dict:
    """Run the full knowledge preparation pipeline after normalization.

    Steps: metadata extraction → structure extraction → chunking →
    metadata enrichment → parent-child mapping → parallel indexing dispatch.
    """
    db = get_sync_database()
    files_col = db.files
    extracted_col = db.extracted_content
    metadata_col = db.document_metadata
    structure_col = db.document_structure
    chunks_col = db.chunks
    relationships_col = db.relationships

    file_doc = files_col.find_one({"file_id": file_id})
    if file_doc is None:
        logger.error("File %s not found for knowledge pipeline", file_id)
        return {"file_id": file_id, "status": "not_found"}

    extracted = extracted_col.find_one({"file_id": file_id})
    if extracted is None:
        logger.error("No extracted content for file %s", file_id)
        _set_failed(files_col, file_id, "No extracted content available")
        return {"file_id": file_id, "status": "failed"}

    normalized_content = extracted.get("normalized_content")
    extraction_metadata = extracted.get("extraction_metadata", {})
    storage = StorageService()

    try:
        # --- Metadata Extraction ---
        files_col.update_one(
            {"file_id": file_id},
            {"$set": {"status": FileStatus.METADATA_EXTRACTING, "updated_at": _utc_now()}},
        )
        file_bytes = storage.download_file(file_doc["storage_path"])
        doc_metadata = extract_metadata(file_bytes, file_doc, extraction_metadata)
        metadata_col.update_one(
            {"file_id": file_id},
            {"$set": {**doc_metadata, "updated_at": _utc_now()}, "$setOnInsert": {"created_at": _utc_now()}},
            upsert=True,
        )
        logger.info("Metadata extracted for file %s", file_id)

        # --- Structure Extraction ---
        files_col.update_one(
            {"file_id": file_id},
            {"$set": {"status": FileStatus.STRUCTURE_EXTRACTING, "updated_at": _utc_now()}},
        )
        structure = extract_structure(file_bytes, file_doc, normalized_content)
        structure_col.update_one(
            {"file_id": file_id},
            {"$set": {**structure, "updated_at": _utc_now()}, "$setOnInsert": {"created_at": _utc_now()}},
            upsert=True,
        )
        logger.info("Structure extracted for file %s (%d sections)", file_id, structure.get("section_count", 0))

        # --- Chunking ---
        files_col.update_one(
            {"file_id": file_id},
            {"$set": {"status": FileStatus.CHUNKING, "updated_at": _utc_now()}},
        )
        chunks = create_chunks(file_id, file_doc["project_id"], structure)
        logger.info("Created %d chunks for file %s", len(chunks), file_id)

        # --- Metadata Enrichment ---
        files_col.update_one(
            {"file_id": file_id},
            {"$set": {"status": FileStatus.ENRICHING, "updated_at": _utc_now()}},
        )
        enriched_chunks = enrich_chunks(chunks, file_doc, doc_metadata, structure)
        logger.info("Enriched %d chunks for file %s", len(enriched_chunks), file_id)

        # --- Parent-Child Mapping ---
        relationships = build_relationships(file_doc, structure, enriched_chunks)

        # Clean up old data for this file, then insert fresh
        chunks_col.delete_many({"file_id": file_id})
        relationships_col.delete_many({"$or": [
            {"parent_id": file_id},
            {"metadata.file_id": file_id},
        ]})

        if enriched_chunks:
            chunks_for_db = []
            for c in enriched_chunks:
                chunk_doc = {k: v for k, v in c.items() if k != "embedding"}
                chunks_for_db.append(chunk_doc)
            chunks_col.insert_many(chunks_for_db)

        if relationships:
            relationships_col.insert_many(relationships)

        logger.info("Stored %d chunks, %d relationships for file %s", len(enriched_chunks), len(relationships), file_id)

        # --- Parallel Indexing ---
        files_col.update_one(
            {"file_id": file_id},
            {"$set": {"status": FileStatus.INDEXING, "updated_at": _utc_now()}},
        )

        from celery import group
        indexing_group = group(
            index_vectors.s(file_id),
            index_bm25.s(file_id),
        )
        indexing_group.apply_async()
        logger.info("Dispatched parallel indexing for file %s", file_id)

        return {"file_id": file_id, "status": "indexing", "chunks": len(enriched_chunks)}

    except Exception as exc:
        logger.exception("Knowledge pipeline failed for file %s", file_id)
        _set_failed(files_col, file_id, str(exc))
        raise self.retry(exc=exc, countdown=5 * (self.request.retries + 1)) from exc


@celery_app.task(name="app.workers.tasks.knowledge_tasks.index_vectors", bind=True, max_retries=2)
def index_vectors(self, file_id: str) -> dict:
    """Branch A: Embedding generation → Qdrant vector storage."""
    db = get_sync_database()

    try:
        chunks = list(db.chunks.find({"file_id": file_id}))
        if not chunks:
            logger.warning("No chunks found for vector indexing: %s", file_id)
            return {"file_id": file_id, "vectors": 0}

        for c in chunks:
            c.pop("_id", None)

        from app.services.knowledge.embedding_service import generate_embeddings
        from app.services.knowledge.qdrant_service import ensure_collection, upsert_vectors

        ensure_collection()
        embedded_chunks = generate_embeddings(chunks)
        count = upsert_vectors(embedded_chunks)

        logger.info("Indexed %d vectors for file %s", count, file_id)
        _check_and_complete(db, file_id, "vectors_done")
        return {"file_id": file_id, "vectors": count}

    except Exception as exc:
        logger.exception("Vector indexing failed for file %s", file_id)
        raise self.retry(exc=exc, countdown=10 * (self.request.retries + 1)) from exc


@celery_app.task(name="app.workers.tasks.knowledge_tasks.index_bm25", bind=True, max_retries=2)
def index_bm25(self, file_id: str) -> dict:
    """Branch B: BM25 keyword indexing → Typesense."""
    db = get_sync_database()

    try:
        chunks = list(db.chunks.find({"file_id": file_id}))
        if not chunks:
            logger.warning("No chunks found for BM25 indexing: %s", file_id)
            return {"file_id": file_id, "bm25": 0}

        for c in chunks:
            c.pop("_id", None)

        from app.services.knowledge.typesense_service import ensure_collection, index_chunks

        ensure_collection()
        count = index_chunks(chunks)

        logger.info("Indexed %d BM25 chunks for file %s", count, file_id)
        _check_and_complete(db, file_id, "bm25_done")
        return {"file_id": file_id, "bm25": count}

    except Exception as exc:
        logger.exception("BM25 indexing failed for file %s", file_id)
        raise self.retry(exc=exc, countdown=10 * (self.request.retries + 1)) from exc


def _check_and_complete(db, file_id: str, completed_branch: str) -> None:
    """Mark file as completed once both indexing branches finish.

    Uses an atomic MongoDB update with an indexing_progress tracking field.
    """
    result = db.files.find_one_and_update(
        {"file_id": file_id},
        {
            "$addToSet": {"indexing_progress": completed_branch},
            "$set": {"updated_at": _utc_now()},
        },
        return_document=True,
    )

    if result is None:
        return

    progress = set(result.get("indexing_progress", []))
    if "vectors_done" in progress and "bm25_done" in progress:
        db.files.update_one(
            {"file_id": file_id},
            {
                "$set": {"status": FileStatus.COMPLETED, "updated_at": _utc_now()},
                "$unset": {"error_message": "", "indexing_progress": ""},
            },
        )
        logger.info("File %s fully indexed and marked completed", file_id)


def _set_failed(files_col, file_id: str, error: str) -> None:
    files_col.update_one(
        {"file_id": file_id},
        {"$set": {"status": FileStatus.FAILED, "error_message": error, "updated_at": _utc_now()}},
    )
