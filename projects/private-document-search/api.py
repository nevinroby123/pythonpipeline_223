"""Local REST API for indexing text and searching document passages."""

from pathlib import Path

from fastapi import FastAPI, HTTPException, Query, status
from pydantic import BaseModel, Field

from database import get_store
from document_pipeline import prepare_document

app = FastAPI(
    title="Private Document Search API",
    description="Local API for indexing text documents and finding source passages.",
    version="1.0.0",
)


class DocumentInput(BaseModel):
    """Text content to add to the local knowledge base."""

    filename: str = Field(min_length=1, max_length=255)
    category: str = Field(default="General", max_length=80)
    text: str = Field(min_length=1, max_length=1_000_000)


@app.get("/health")
def health():
    """Confirm that the local API is responding."""
    return {"status": "ok"}


@app.get("/documents")
def list_documents():
    """List indexed document names and passage counts."""
    return get_store().list_documents()


@app.post("/documents", status_code=status.HTTP_201_CREATED)
def add_document(document: DocumentInput):
    """Index plain text supplied in a JSON request."""
    try:
        filename = Path(document.filename).name
        if Path(filename).suffix.lower() not in {".txt", ".md"}:
            filename = f"{Path(filename).stem}.txt"
        prepared = prepare_document(filename, document.text.encode("utf-8"), document.category)
        return get_store().index_document(prepared)
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error


@app.get("/search")
def search_documents(
    q: str = Query(min_length=1, max_length=500, description="Words to search for"),
    category: str | None = Query(default=None, max_length=80),
    limit: int = Query(default=10, ge=1, le=50),
):
    """Search the local full-text index and return cited passages."""
    return get_store().search(q, category=category, limit=limit)


@app.delete("/documents/{document_id}")
def delete_document(document_id: int):
    """Delete one indexed document by its local database ID."""
    if not get_store().delete_document(document_id):
        raise HTTPException(status_code=404, detail="Document not found.")
    return {"deleted": True, "document_id": document_id}
