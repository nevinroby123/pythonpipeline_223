"""Extract and split local documents into searchable passages."""

import csv
import hashlib
import io
from pathlib import Path

SUPPORTED_EXTENSIONS = {".pdf", ".docx", ".txt", ".md", ".csv"}


def extract_pages(filename, file_bytes):
    """Extract text from a supported file, keeping PDF page numbers when available."""
    extension = Path(filename).suffix.lower()
    if extension not in SUPPORTED_EXTENSIONS:
        allowed = ", ".join(sorted(SUPPORTED_EXTENSIONS))
        raise ValueError(f"Unsupported file type. Supported types: {allowed}")

    if extension == ".pdf":
        from pypdf import PdfReader

        reader = PdfReader(io.BytesIO(file_bytes))
        if reader.is_encrypted:
            raise ValueError("This PDF is password-protected and cannot be indexed.")
        pages = []
        for page_number, page in enumerate(reader.pages, start=1):
            pages.append({"page_number": page_number, "text": page.extract_text() or ""})
        return pages

    if extension == ".docx":
        from docx import Document

        document = Document(io.BytesIO(file_bytes))
        text = "\n".join(paragraph.text for paragraph in document.paragraphs)
        return [{"page_number": None, "text": text}]

    if extension == ".csv":
        decoded = file_bytes.decode("utf-8-sig")
        rows = csv.reader(io.StringIO(decoded))
        text = "\n".join(" | ".join(cell.strip() for cell in row) for row in rows)
        return [{"page_number": None, "text": text}]

    text = file_bytes.decode("utf-8-sig")
    return [{"page_number": None, "text": text}]


def chunk_text(text, chunk_words=180, overlap_words=30):
    """Split text into overlapping word windows to retain nearby context."""
    if chunk_words < 1:
        raise ValueError("chunk_words must be greater than zero.")
    if overlap_words < 0 or overlap_words >= chunk_words:
        raise ValueError("overlap_words must be smaller than chunk_words.")

    words = text.split()
    if not words:
        return []

    step = chunk_words - overlap_words
    chunks = []
    for start in range(0, len(words), step):
        chunk = " ".join(words[start : start + chunk_words])
        if chunk:
            chunks.append(chunk)
        if start + chunk_words >= len(words):
            break
    return chunks


def prepare_document(filename, file_bytes, category="General"):
    """Extract a file and return searchable chunks with their source metadata."""
    pages = extract_pages(filename, file_bytes)
    chunks = []
    for page in pages:
        page_chunks = chunk_text(page["text"])
        for chunk in page_chunks:
            chunks.append(
                {
                    "page_number": page["page_number"],
                    "chunk_index": len(chunks) + 1,
                    "content": chunk,
                }
            )

    if not chunks:
        raise ValueError("No searchable text was found in this file.")

    return {
        "filename": Path(filename).name,
        "category": category.strip() or "General",
        "file_hash": hashlib.sha256(file_bytes).hexdigest(),
        "chunks": chunks,
        "character_count": sum(len(page["text"]) for page in pages),
    }
