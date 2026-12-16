from database import DocumentStore
from document_pipeline import chunk_text, prepare_document


def test_chunks_overlap_to_keep_context():
    chunks = chunk_text("one two three four five six seven eight", chunk_words=4, overlap_words=1)

    assert chunks == [
        "one two three four",
        "four five six seven",
        "seven eight",
    ]


def test_empty_text_returns_no_chunks():
    assert chunk_text("   ") == []


def test_search_returns_cited_passage():
    store = DocumentStore(":memory:")
    prepared = prepare_document(
        "warranty.md",
        b"# Warranty\nThe sample appliance warranty lasts for two years.",
        category="Home",
    )

    indexed = store.index_document(prepared)
    results = store.search("appliance warranty", category="Home")

    assert indexed["chunks"] == 1
    assert results[0]["filename"] == "warranty.md"
    assert "warranty" in results[0]["excerpt"].lower()


def test_reindexing_a_filename_replaces_old_content():
    store = DocumentStore(":memory:")
    store.index_document(prepare_document("notes.txt", b"Original bicycle chain notes."))
    store.index_document(prepare_document("notes.txt", b"Updated boiler maintenance notes."))

    assert store.search("bicycle") == []
    assert len(store.search("boiler maintenance")) == 1
    assert len(store.list_documents()) == 1


def test_delete_removes_document_from_search():
    store = DocumentStore(":memory:")
    indexed = store.index_document(prepare_document("manual.md", b"Clean the filter monthly."))

    assert store.delete_document(indexed["id"]) is True
    assert store.search("filter") == []
    assert store.delete_document(indexed["id"]) is False
