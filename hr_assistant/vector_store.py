"""
    08 · vector_store — store chunk embeddings in Qdrant Cloud and search them.

    Covers retrieval, metadata filtering, and hybrid (dense + sparse) search.

    DENSE - NORMAL VECTOR SEARCH
    SPARSE - KEYWORD SEARCH

    Two entry points:
    - build_vector_store(chunks, ...)  — embed + upsert. Only ingestion (09) calls this.
    - load_vector_store(name)          — connect to an EXISTING collection, no
                                        embedding. pipeline / evaluation use this.
"""

import uuid
import logging
from functools import lru_cache
from langchain_qdrant import FastEmbedSparse, QdrantVectorStore, RetrievalMode
from qdrant_client import QdrantClient
from qdrant_client.models import FieldCondition, Filter, MatchAny, PayloadSchemaType

# Payload- actual schema of our data, 
# page content and metdata are stored in the payload
# and the vector is stored in the vector field

from hr_assistant import config
from hr_assistant.embeddings import get_embeddings_model

_ID_NAMESPACE = uuid.UUID("2193637a-4937-4d7f-90a8-88abac9d7c2d")
_SPARSE_MODEL = "Qdrant/bm25"
logger = logging.getLogger(__name__)

@lru_cache(maxsize=1)
def _qdrant_client() -> QdrantClient:
    """
        One client for the process — collection_exists() is called a few
        times per startup and QdrantClient holds a connection pool.
    """
    logger.info("Creating Qdrant client")
    return QdrantClient(url=config.QDRANT_URL, api_key=config.QDRANT_API_KEY)


def collection_exists(collection_name: str) -> bool:
    """
        True only if the collection exists AND has at least one point in it.
    """
    logger.debug("Checking Qdrant collection state")
    client = _qdrant_client()
    if not client.collection_exists(collection_name):
        logger.info("Qdrant collection does not exist")
        return False
    populated = client.count(collection_name).count > 0
    logger.info("Qdrant collection populated: %s", populated)
    return populated


def load_vector_store(
        collection_name: str = config.QDRANT_COLLECTION_NAME,
        hybrid: bool = True
    ) -> QdrantVectorStore:
    
    """
        Connect to an existing Qdrant collection — no embedding, no upsert.
        Raises if the collection isn't there yet; the fix is always to run the
        ingestion pipeline once (`python ingest.py`).
    """

    logger.info("Loading Qdrant vector store (hybrid=%s)", hybrid)
    if not collection_exists(collection_name):
        raise RuntimeError(
            f"Qdrant collection '{collection_name}' is missing or empty. "
            f"Run `python ingest.py` once to ingest the corpus."
        )

    kwargs = dict(
        collection_name=collection_name,
        embedding=get_embeddings_model(),
        url=config.QDRANT_URL,
        api_key=config.QDRANT_API_KEY
    )
    if hybrid:
        kwargs["sparse_embedding"] = FastEmbedSparse(model_name=_SPARSE_MODEL)
        kwargs["retrieval_mode"] = RetrievalMode.HYBRID
    else:
        kwargs["retrieval_mode"] = RetrievalMode.DENSE

    store = QdrantVectorStore.from_existing_collection(**kwargs)
    logger.info("Qdrant vector store loaded")
    return store



def _stable_chunk_id(chunk) -> str:
    """Deterministic point ID from (source, chunk text) — the same chunk
    always maps to the same Qdrant point ID. Without this,
    QdrantVectorStore.from_documents generates a fresh random ID every call,
    so re-running `ingest.py` would INSERT duplicate copies instead of
    overwriting. With stable IDs, re-ingestion is a true upsert."""
    logger.debug("Generating stable chunk ID")
    key = f"{chunk.metadata.get('source', '')}::{chunk.page_content}"
    return str(uuid.uuid5(_ID_NAMESPACE, key))


def build_vector_store(
        chunks, hybrid: bool = True, collection_name: str = config.QDRANT_COLLECTION_NAME
        ) -> QdrantVectorStore:
    
    """
        Embed every chunk and upsert into a Qdrant Cloud collection.

        hybrid=True (the default, matching load_vector_store) also computes
        sparse (keyword/BM25) vectors — a DENSE-only collection built here
        can't later be opened in hybrid mode. collection_name defaults to the
        clean HR collection; ingestion also builds the mixed
        config.QDRANT_NOISY_COLLECTION_NAME.
    """
    logger.info("Building Qdrant vector store for %d chunk(s) (hybrid=%s)", len(chunks), hybrid)
    embeddings_model = get_embeddings_model()

    kwargs = dict(
        documents=chunks,
        embedding=embeddings_model,
        ids=[_stable_chunk_id(c) for c in chunks],
        url=config.QDRANT_URL,
        api_key=config.QDRANT_API_KEY,
        collection_name=collection_name,
    )

    if hybrid:
        kwargs["sparse_embedding"] = FastEmbedSparse(model_name=_SPARSE_MODEL)
        kwargs["retrieval_mode"] = RetrievalMode.HYBRID
    else:
        kwargs["retrieval_mode"] = RetrievalMode.DENSE

    store = QdrantVectorStore.from_documents(**kwargs)

    # Qdrant's query_points API (used under hybrid/dense search alike)
    # requires a payload index to filter on a field — without this,
    # get_retriever's filter_categories fails with "Index required but not
    # found". Idempotent, safe to call every time.
    store.client.create_payload_index(
        collection_name=collection_name,
        field_name="metadata.policy_category",
        field_schema=PayloadSchemaType.KEYWORD,
    )

    logger.info("Qdrant vector store build complete")
    return store


def get_retriever(
    vector_store: QdrantVectorStore,
    k: int = config.TOP_K_RESULTS,
    filter_categories: set[str] | list[str] | None = None,
):
    """
        Turn a vector store into a retriever.

        filter_categories restricts results to an allow-list of policy
        categories — pass a single-element set for one category, or
        config.HR_POLICY_CATEGORIES for the hard scope guardrail in
        hr_assistant/tools.py's guarded search tool.
    """
    logger.info("Creating retriever (k=%d, category_filter=%s)", k, bool(filter_categories))
    search_kwargs = {"k": k}

    if filter_categories:
        search_kwargs["filter"] = Filter(
            must=[FieldCondition(key="metadata.policy_category", match=MatchAny(any=list(filter_categories)))]
        )

    retriever = vector_store.as_retriever(search_kwargs=search_kwargs)
    logger.info("Retriever created")
    return retriever
