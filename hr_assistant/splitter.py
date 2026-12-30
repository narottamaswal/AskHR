"""
    06 . splitter - chop each document into small, searchable, overlapping
    chunks (config.CHUNK_SIZE / CHUNK_OVERLAP).
"""

from langchain_text_splitters import RecursiveCharacterTextSplitter
import logging
from hr_assistant import config

logger = logging.getLogger(__name__)

def split_into_chunks(documents):
    
    """
        Split documents into small overlapping chunks. Metadata (source,
        policy_category) carries over onto every chunk automatically.
    """
    
    logger.info("Splitting %d document(s) into chunks", len(documents))
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=config.CHUNK_SIZE,
        chunk_overlap=config.CHUNK_OVERLAP,
    )
    chunks = text_splitter.split_documents(documents)
    logger.info("Created %d chunk(s)", len(chunks))
    return chunks
