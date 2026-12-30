"""
    07 · embeddings — turn text into vectors using Jina.
    Jina uses a plain API key (JINA_API_KEY), not GCP's ADC-based auth — a
    deliberate multi-vendor choice.
"""

import logging

from hr_assistant import config
# Embeddings
import os
# from langchain_voyageai import VoyageAIEmbeddings
# from langchain_huggingface import HuggingFaceEmbeddings
from google import genai
from google.genai import types
from langchain_google_genai import GoogleGenerativeAIEmbeddings

# Inside your embedding loader function:

logger = logging.getLogger(__name__)

# embeddings = HuggingFaceEmbeddings(
#     model_name="../models/qwen3_0.6b",
#     model_kwargs={"local_files_only": True},
# )
def get_embeddings_model():
    """Return a Jina embeddings model. Reads JINA_API_KEY from the environment."""
    logger.info("Loading local embeddings model")

    return GoogleGenerativeAIEmbeddings(
        model="gemini-embedding-2-preview", # or config.EMBEDDING_MODEL_NAME
        google_api_key=config.GOOGLE_API_KEY,
        output_dimensionality=1024, # Optional: 768, 1536, or 3072 (default)
    )    
    # return HuggingFaceEmbeddings(
    #     model_name="../models/qwen3_0.6b",
    #     model_kwargs={"local_files_only": True},
    # )
    # return JinaEmbeddings(
    #     jina_api_key=config.JINA_API_KEY,
    #     model_name=config.EMBEDDING_MODEL_NAME,
    # )



# def get_embeddings_model():
#     """Return a Voyage AI embeddings model. Reads VOYAGE_API_KEY from the environment."""
#     api_key = os.getenv("VOYAGE_API_KEY")
#     if not api_key:
#         raise ValueError("VOYAGE_API_KEY is not set in the environment.")

#     logger.info("Loading Voyage AI embeddings model")
#     return VoyageAIEmbeddings(
#         model="voyage-4",
#         voyage_api_key=api_key,
#         # output_dimension=1024,  # optional: 256, 512, 1024, or 2048 for voyage-4 models
#     )