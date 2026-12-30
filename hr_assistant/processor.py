"""
    05 · processor — parse raw binary formats to plain text, once.
        raw/<prefix>/file.pdf|docx|pptx  --parse-->  processed/<prefix>/file.json

    Called by the ingestion pipeline (09) so PDFs/DOCX/PPTX are parsed a single
    time, not on every vector-store rebuild. document_loader.py (04) then reads
    the JSON back. .txt needs no parsing and is handled directly in (04).
"""

import os
import io
import json
import logging

from docx import Document as DocxReader
from google.cloud import storage
from pptx import Presentation
from pypdf import PdfReader

from hr_assistant import config
from hr_assistant.document_loader import extract_policy_category

logger = logging.getLogger(__name__)

_RAW_TO_PROCESSED = {
    config.GQS_PREFIX: config.PROCESSED_HR_PREFIX,
    config.NOISE_GQS_PREFIX: config.PROCESSED_NOISE_PREFIX
}

def _parse_pdf(raw_byes: bytes) ->str:
    logger.debug("Parsing PDF (%d bytes)", len(raw_byes))
    reader = PdfReader(io.BytesIO(raw_byes))
    text = "\n".join(page.extract_text() or "" for page in reader.pages)
    logger.debug("PDF parsing complete (%d characters)", len(text))
    return text

def _parse_docx(raw_bytes: bytes) ->str:
    logger.debug("Parsing DOCX (%d bytes)", len(raw_bytes))
    reader = DocxReader(io.BytesIO(raw_bytes))
    text = "\n".join(p.text for p in reader.paragraphs)
    logger.debug("DOCX parsing complete (%d characters)", len(text))
    return text

def _parse_pptx(raw_bytes: bytes) -> str:
    logger.debug("Parsing PPTX (%d bytes)", len(raw_bytes))
    prs = Presentation(io.BytesIO(raw_bytes))
    lines = []
    for slide in prs.slides:
        if slide.shapes.title is not None:
            lines.append(slide.shapes.title.text)
        for shape in slide.shapes:
            if shape.has_text_frame and shape != slide.shapes.title:
                lines.append(shape.text_frame.text)
    text = "\n".join(lines)
    logger.debug("PPTX parsing complete (%d characters)", len(text))
    return text


_PARSERS = {".pdf": _parse_pdf, ".docx": _parse_docx, ".pptx": _parse_pptx}


def parse_blob(blob) -> str:
    """Download a blob and return its plain text, dispatching on extension.
    .txt decodes directly; other formats go through the matching parser."""
    ext = "." + blob.name.rsplit(".", 1)[-1].lower() if "." in blob.name else ""
    logger.info("Parsing GCS blob with extension %s", ext or "(none)")
    if ext == ".txt":
        text = blob.download_as_text()
        logger.debug("Text blob parsing complete (%d characters)", len(text))
        return text
    parser = _PARSERS.get(ext)
    if parser is None:
        raise ValueError(f"No parser registered for file extension {ext!r} ({blob.name})")
    text = parser(blob.download_as_bytes())
    logger.debug("Blob parsing complete (%d characters)", len(text))
    return text



def process_raw_to_json(bucket_name: str = config.GCS_BUCKET_NAME) -> int:
    """Parse every raw file (any format) and write it as a processed JSON
    record in GCS. Returns how many records were written.

    The record holds exactly what load_processed_documents_from_gcs() reads
    back: source, policy_category, text, raw_gcs_path.
    """
    logger.info("Processing raw GCS documents")
    client = storage.Client(project=config.PROJECT_ID)
    bucket = client.bucket(bucket_name)

    count = 0
    for raw_prefix, processed_prefix in _RAW_TO_PROCESSED.items():
        for blob in bucket.list_blobs(prefix=raw_prefix):
            filename = blob.name.rsplit("/", 1)[-1]
            if "." not in filename:
                continue
            text = parse_blob(blob)
            record = {
                "source": filename,
                "policy_category": extract_policy_category(text),
                "text": text,
                "raw_gcs_path": f"gs://{bucket_name}/{blob.name}",
            }

            processed_name = filename.rsplit(".", 1)[0] + ".json"
            processed_blob = bucket.blob(f"{processed_prefix}{processed_name}")
            processed_blob.upload_from_string(
                json.dumps(record, indent=2), content_type="application/json"
            )
            logger.info("  %s  ->  %s", blob.name, processed_blob.name)
            count += 1

    logger.info("Processed %d document(s) into JSON", count)
    return count
