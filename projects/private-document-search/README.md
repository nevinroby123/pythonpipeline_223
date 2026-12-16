# Private Document Search

A local-first document knowledge base for finding the right passage in manuals, bills, notes, and other household files. Search results show the source file and page or passage number.

## Public demo

The read-only public demo will search fictional sample files only. It has no upload controls and does not store visitor data. The live link will be added after deployment.

## Architecture

```mermaid
flowchart LR
    Files[PDF, DOCX, TXT, Markdown, CSV] --> Extract[Text extraction]
    Extract --> Chunk[Overlapping passage chunks]
    Chunk --> SQLite[(Local SQLite + FTS5)]
    Search[Search query] --> FTS[BM25 full-text retrieval]
    SQLite --> FTS
    FTS --> Results[Passages with source references]
    API[FastAPI] --> SQLite
    UI[Streamlit UI] --> SQLite
```

- **Ingestion pipeline** extracts text, keeps PDF page references, and splits long files into overlapping passages.
- **SQLite FTS5** indexes passages and ranks matches with BM25. Queries are tokenized and safely quoted before search.
- **FastAPI** provides endpoints to index text, list files, search, and remove a document.
- **Streamlit** provides a private local interface for importing files and reviewing cited passages.
- **Docker Compose** runs the UI and API against one local database volume.

This is lexical full-text search, not a generative AI assistant. It returns passages from the source documents, so users can verify the context themselves.

## Run locally

Requires Python 3.10 or later.

1. Open a terminal in this folder.
2. Install application dependencies:

        python -m pip install -r requirements.txt

3. Start the private dashboard:

        streamlit run app.py

4. To use the API, start it in a second terminal:

        uvicorn api:app --reload

Open the dashboard at http://localhost:8501 and the interactive API documentation at http://localhost:8000/docs.

The first run creates knowledge_base.sqlite3 beside the app. Uploaded files are processed locally; the original binary file is not retained, but extracted text and document names are stored in the database. That database is excluded from Git.

## Supported files

- PDF with selectable text
- DOCX
- Plain text
- Markdown
- CSV

Scanned image PDFs are not OCR-processed. Search works on extracted words, phrases, and tokens. The index uses OR between query words, then BM25 ranking to order matching passages.

## API examples

Index plain text:

        curl -X POST http://localhost:8000/documents -H "Content-Type: application/json" -d '{"filename":"manual.md","category":"Home","text":"Check the filter once a month."}'

Search indexed passages:

        curl "http://localhost:8000/search?q=filter+monthly&limit=5"

List indexed documents:

        curl http://localhost:8000/documents

Use the Swagger UI at /docs to explore the endpoints.

## Docker Compose

With Docker installed, run the dashboard and API with a shared local database volume:

        docker compose up --build

- Dashboard: http://localhost:8501
- API docs: http://localhost:8000/docs

Compose binds both services to the local computer only. Stop with Ctrl+C; the named volume keeps the local index between runs.

## Tests

Install the development dependencies and run the test suite:

        python -m pip install -r requirements-dev.txt
        python -m pytest

## Privacy

The editable app is intended for local use. It processes personal files on the machine running Streamlit and stores extracted text in that machine's local database. Do not expose the upload-enabled app or unauthenticated API to a public network. The public demo is a separate read-only app with fictional sample documents bundled in the repository.
