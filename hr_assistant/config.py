"""
    01- Config - every settings read from .env file. Everything imports this.
    config.py holds values only (keys,urls,model ids,size). The
    system-prompt text lives next door in prompt.py (02)
"""

import os 
from dotenv import load_dotenv
import logging

load_dotenv()


GUARDRAIL_HISTORY_TURNS = int(os.getenv("GUARDRAIL_HISTORY_TURNS", "6"))

## RELIABILITY — semantic cache

SEMANTIC_CACHE_THRESHOLD = 0.93  # cosine similarity above this = cache hit

# Bound the in-memory cache: a long-lived process shouldn't grow forever,
# and a stale answer (policy changed + re-ingested) shouldn't be served
# indefinitely. Past MAX_ENTRIES the oldest entry is evicted; entries older
# than TTL_SECONDS are ignored on lookup (0 = never expire).
SEMANTIC_CACHE_MAX_ENTRIES = int(os.getenv("SEMANTIC_CACHE_MAX_ENTRIES", "500"))
SEMANTIC_CACHE_TTL_SECONDS = int(os.getenv("SEMANTIC_CACHE_TTL_SECONDS", "3600"))


HR_POLICY_CATEGORIES = {
    "Leave", "Work From Home", "Probation", "Notice Period", "Reimbursement",
    "Code of Conduct", "Holidays", "Maternity Paternity", "Travel Expense", "Exit Process",
}
VOYAGE_RERANKER_API_KEY = os.getenv("VOYAGE_RERANKER_API_KEY")
VOYAGE_RERANKER_MODEL_NAME = "rerank-2.5-lite"

GEMINY_API_KEY = os.getenv("GEMINY_API_KEY")
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

# GCP 
LLM_MODEL_NAME = os.getenv("LLM_MODEL_NAME", "gemini-3.5-flash-lite")
PROJECT_ID = os.getenv("PROJECT_ID")
PROJECT_NAME = os.getenv("PROJECT_NAME")
LOCATION = os.getenv("LOCATION")
GCS_BUCKET_NAME = os.getenv("GCS_BUCKET_NAME")

# Qdrant
QDRANT_API_KEY = os.getenv("QDRANT_API_KEY")
QDRANT_URL = os.getenv("QDRANT_URL")
QDRANT_COLLECTION_NAME = os.getenv("QDRANT_COLLECTION_NAME")
QDRANT_NOISY_COLLECTION_NAME = os.getenv("QDRANT_NOISY_COLLECTION_NAME")

# API Keys
JINA_API_KEY = os.getenv("JINA_API_KEY")


# Raw zone- original files untouched ingestion uploads the local data/tree here
GQS_PREFIX = "raw/hr_policies/"
NOISE_GQS_PREFIX = "raw/other_data/"

PROCESSED_HR_PREFIX = "processed/hr_policies/"
PROCESSED_NOISE_PREFIX = "processed/other_data/"

PROJECT_NAME = os.getenv("PROJECT_NAME","hr_assistant")
CHUNK_SIZE = 500
CHUNK_OVERLAP = 60

TOP_K_RESULTS = 5
RERANK_CANDIDATE_K = 12

RELEVANCE_THRESHOLD = 0.35

LANGSMITH_TRACING = os.getenv("LANGSMITH_TRACING", "true")
LANGSMITH_ENDPOINT = os.getenv("LANGSMITH_ENDPOINT", "https://api.smith.langchain.com")
LANGSMITH_API_KEY = os.getenv("LANGSMITH_API_KEY")
LANGSMITH_PROJECT = os.getenv("LANGSMITH_PROJECT", "Hr-rag")


# System-prompt text: hr_assistant/prompts.py (02).

logger = logging.getLogger(__name__)

def check_api_keys() -> None:
    """Stop early with a clear message if a required key/config is missing."""
    logger.info("checking api keys")
    missing = [
        name for name, value in [
            ("PROJECT_ID", PROJECT_ID),
            ("JINA_API_KEY", JINA_API_KEY),
            ("QDRANT_URL", QDRANT_URL),
            ("QDRANT_API_KEY", QDRANT_API_KEY),
            ("GCS_BUCKET_NAME", GCS_BUCKET_NAME),
        ]
        if not value
    ]
    if missing:
        logger.error("API key check failed; missing %d required value(s)", len(missing))
        raise ValueError(f"Missing required .env values: {', '.join(missing)}")
    logger.info("API key check passed")



GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GROQ_BASE_URL = os.getenv("GROQ_BASE_URL","https://api.groq.com/openai/v1")
JUDGE_MODEL_NAME = os.getenv("JUDGE_MODEL_NAME", "openai/gpt-oss-120b")

def check_api_keys() -> None:
    
    """Stop early with a clear message if a required key/config is missing."""

    missing = [
        name for name, value in [
            ("PROJECT_ID", PROJECT_ID),
            ("QDRANT_URL", QDRANT_URL),
            ("QDRANT_API_KEY", QDRANT_API_KEY),
            ("GCS_BUCKET_NAME", GCS_BUCKET_NAME),
        ]
        if not value
    ]
    if missing:
        raise ValueError(f"Missing required .env values: {', '.join(missing)}")