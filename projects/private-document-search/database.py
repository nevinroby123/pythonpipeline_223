"""SQLite metadata storage and full-text search for indexed documents."""

from contextlib import contextmanager
import os
from pathlib import Path
import re
import sqlite3
import threading

DEFAULT_DATABASE = Path(__file__).with_name("knowledge_base.sqlite3")
DATABASE_PATH = os.environ.get("KNOWLEDGE_DATABASE_PATH", str(DEFAULT_DATABASE))


class DocumentStore:
    """Store extracted document passages and search them with SQLite FTS5."""

    def __init__(self, database_path=DATABASE_PATH):
        self.database_path = str(database_path)
        self._lock = threading.RLock()
        self._memory_connection = None
        if self.database_path == ":memory:":
            self._memory_connection = sqlite3.connect(":memory:", check_same_thread=False)
            self._memory_connection.row_factory = sqlite3.Row
        else:
            Path(self.database_path).parent.mkdir(parents=True, exist_ok=True)
        self._initialize()

    @contextmanager
    def _connection(self):
        """Open a short-lived disk connection or reuse the private memory database."""
        with self._lock:
            if self._memory_connection is not None:
                try:
                    self._memory_connection.execute("PRAGMA foreign_keys = ON")
                    yield self._memory_connection
                    self._memory_connection.commit()
                except Exception:
                    self._memory_connection.rollback()
                    raise
            else:
                connection = sqlite3.connect(self.database_path, timeout=5)
                connection.row_factory = sqlite3.Row
                connection.execute("PRAGMA busy_timeout = 5000")
                connection.execute("PRAGMA foreign_keys = ON")
                try:
                    yield connection
                    connection.commit()
                except Exception:
                    connection.rollback()
                    raise
                finally:
                    connection.close()

    def _initialize(self):
        """Create document tables and the full-text search index."""
        with self._connection() as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS documents (
                    id INTEGER PRIMARY KEY,
                    filename TEXT NOT NULL UNIQUE,
                    category TEXT NOT NULL,
                    file_hash TEXT NOT NULL,
                    indexed_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                )
                """
            )
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS chunks (
                    id INTEGER PRIMARY KEY,
                    document_id INTEGER NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
                    chunk_index INTEGER NOT NULL,
                    page_number INTEGER,
                    content TEXT NOT NULL
                )
                """
            )
            connection.execute(
                """
                CREATE VIRTUAL TABLE IF NOT EXISTS chunks_fts USING fts5(
                    chunk_id UNINDEXED,
                    document_id UNINDEXED,
                    filename UNINDEXED,
                    category UNINDEXED,
                    page_number UNINDEXED,
                    chunk_index UNINDEXED,
                    content,
                    tokenize='porter unicode61'
                )
                """
            )

    def index_document(self, prepared_document):
        """Replace a same-named document and index each extracted passage."""
        filename = prepared_document["filename"]
        category = prepared_document["category"]
        chunks = prepared_document["chunks"]
        if not chunks:
            raise ValueError("The document has no searchable passages.")

        with self._connection() as connection:
            old_document = connection.execute(
                "SELECT id FROM documents WHERE filename = ?", (filename,)
            ).fetchone()
            if old_document:
                old_id = old_document["id"]
                connection.execute("DELETE FROM chunks_fts WHERE document_id = ?", (old_id,))
                connection.execute("DELETE FROM documents WHERE id = ?", (old_id,))

            cursor = connection.execute(
                "INSERT INTO documents (filename, category, file_hash) VALUES (?, ?, ?)",
                (filename, category, prepared_document["file_hash"]),
            )
            document_id = cursor.lastrowid

            for chunk in chunks:
                cursor = connection.execute(
                    """
                    INSERT INTO chunks (document_id, chunk_index, page_number, content)
                    VALUES (?, ?, ?, ?)
                    """,
                    (
                        document_id,
                        chunk["chunk_index"],
                        chunk["page_number"],
                        chunk["content"],
                    ),
                )
                connection.execute(
                    """
                    INSERT INTO chunks_fts
                    (chunk_id, document_id, filename, category, page_number, chunk_index, content)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        cursor.lastrowid,
                        document_id,
                        filename,
                        category,
                        chunk["page_number"],
                        chunk["chunk_index"],
                        chunk["content"],
                    ),
                )

        return {"id": document_id, "filename": filename, "chunks": len(chunks)}

    def search(self, query, category=None, limit=10):
        """Return passages ordered by SQLite's BM25 relevance ranking."""
        terms = re.findall(r"\w+", query, flags=re.UNICODE)
        if not terms:
            return []
        match_expression = " OR ".join(f'"{term}"' for term in terms)
        safe_limit = max(1, min(int(limit), 50))

        sql = """
            SELECT document_id, filename, category, page_number, chunk_index,
                   snippet(chunks_fts, 6, '⟦', '⟧', ' … ', 18) AS excerpt
            FROM chunks_fts
            WHERE chunks_fts MATCH ?
        """
        parameters = [match_expression]
        if category and category != "All":
            sql += " AND category = ?"
            parameters.append(category)
        sql += " ORDER BY bm25(chunks_fts) LIMIT ?"
        parameters.append(safe_limit)

        with self._connection() as connection:
            rows = connection.execute(sql, parameters).fetchall()
        return [dict(row) for row in rows]

    def list_documents(self):
        """List indexed files with their passage counts."""
        with self._connection() as connection:
            rows = connection.execute(
                """
                SELECT documents.id, documents.filename, documents.category,
                       documents.indexed_at, COUNT(chunks.id) AS chunk_count
                FROM documents
                LEFT JOIN chunks ON chunks.document_id = documents.id
                GROUP BY documents.id
                ORDER BY documents.filename COLLATE NOCASE
                """
            ).fetchall()
        return [dict(row) for row in rows]

    def delete_document(self, document_id):
        """Remove a document and its searchable passages."""
        with self._connection() as connection:
            row = connection.execute(
                "SELECT id FROM documents WHERE id = ?", (document_id,)
            ).fetchone()
            if not row:
                return False
            connection.execute("DELETE FROM chunks_fts WHERE document_id = ?", (document_id,))
            connection.execute("DELETE FROM documents WHERE id = ?", (document_id,))
        return True

    def close(self):
        """Close the in-memory connection, if this store uses one."""
        with self._lock:
            if self._memory_connection is not None:
                self._memory_connection.close()
                self._memory_connection = None


_store = None
_store_lock = threading.Lock()


def get_store():
    """Return one process-wide store for the configured local database."""
    global _store
    if _store is None:
        with _store_lock:
            if _store is None:
                _store = DocumentStore()
    return _store
