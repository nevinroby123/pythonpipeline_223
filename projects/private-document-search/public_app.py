"""Read-only public demo over fictional sample documents."""

from pathlib import Path

import streamlit as st

from database import DocumentStore
from document_pipeline import prepare_document

SAMPLE_DIRECTORY = Path(__file__).parent / "sample_docs"


@st.cache_resource
def create_sample_store():
    """Create an in-memory search index from the bundled fictional documents."""
    store = DocumentStore(":memory:")
    for sample_file in sorted(SAMPLE_DIRECTORY.glob("*.md")):
        prepared = prepare_document(
            sample_file.name,
            sample_file.read_bytes(),
            category="Sample library",
        )
        store.index_document(prepared)
    return store


st.set_page_config(page_title="Private Document Search Demo", page_icon="🔎", layout="wide")
st.title("Private Document Search")
st.caption("Search a small example library and jump directly to the matching passage.")
st.info("Public demo: fictional sample documents only. It does not accept uploads or save visitor data.")

store = create_sample_store()
documents = store.list_documents()
metrics = st.columns(2)
metrics[0].metric("Sample documents", len(documents))
metrics[1].metric(
    "Searchable passages",
    sum(document["chunk_count"] for document in documents),
)

query = st.text_input(
    "Search the sample library",
    placeholder="Try: warranty period, chain lubricant, or meter reading",
)
if query.strip():
    results = store.search(query, limit=10)
    if not results:
        st.info("No matches found. Try another word from the sample documents.")
    else:
        st.write(f"{len(results)} matching passage(s)")
        for result in results:
            with st.container(border=True):
                st.markdown(f"**{result['filename']}** · passage {result['chunk_index']}")
                st.write(result["excerpt"])
else:
    st.write("Try a sample search:")
    st.markdown("- **warranty period** — example coverage notes")
    st.markdown("- **chain lubricant** — bicycle care notes")
    st.markdown("- **standing charge** — example energy statement notes")

st.caption("All indexed content in this public page is fictional. Full-text search uses SQLite FTS5.")
