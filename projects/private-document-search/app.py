"""Private local interface for indexing and searching personal documents."""

import streamlit as st

from database import get_store
from document_pipeline import SUPPORTED_EXTENSIONS, prepare_document

MAX_FILE_SIZE = 20 * 1024 * 1024

st.set_page_config(page_title="Private Document Search", page_icon="🔎", layout="wide")
st.title("Private Document Search")
st.caption("Find information in manuals, bills, notes, and other personal documents.")
st.info(
    "Run this app locally. Uploaded files are processed by this app and searchable text is saved "
    "in a SQLite database on this device. The public demo is a separate sample-only page."
)

store = get_store()
documents = store.list_documents()
total_chunks = sum(document["chunk_count"] for document in documents)
metrics = st.columns(2)
metrics[0].metric("Indexed documents", len(documents))
metrics[1].metric("Searchable passages", total_chunks)

with st.expander("Add documents to your private library", expanded=not documents):
    supported = sorted(extension.lstrip(".") for extension in SUPPORTED_EXTENSIONS)
    st.write("Supported formats: " + ", ".join(supported))
    st.caption("PDFs must contain selectable text. Scanned-image PDFs are not OCR-processed.")
    category = st.text_input("Collection or category", value="General", max_chars=80)
    uploaded_files = st.file_uploader(
        "Choose files",
        type=supported,
        accept_multiple_files=True,
        key="private_documents",
    )
    if st.button("Index selected files", type="primary", disabled=not uploaded_files):
        for uploaded in uploaded_files or []:
            if uploaded.size > MAX_FILE_SIZE:
                st.error(f"{uploaded.name} is larger than the 20 MB limit.")
                continue
            try:
                prepared = prepare_document(uploaded.name, uploaded.getvalue(), category)
                result = store.index_document(prepared)
                st.success(f"Indexed {result['filename']} ({result['chunks']} passages).")
            except Exception as error:
                st.error(f"Could not index {uploaded.name}: {error}")
        st.rerun()

st.subheader("Search your library")
query = st.text_input("Search terms", placeholder="For example: filter cleaning or warranty period")
category_options = ["All"] + sorted({document["category"] for document in documents})
selected_category = st.selectbox("Collection", category_options)
if query.strip():
    results = store.search(query, category=selected_category, limit=15)
    if not results:
        st.info("No matching passages. Try a different word or collection.")
    else:
        st.write(f"{len(results)} matching passage(s)")
        for result in results:
            source = result["filename"]
            if result["page_number"]:
                source += f" · page {result['page_number']}"
            else:
                source += f" · passage {result['chunk_index']}"
            with st.container(border=True):
                st.markdown(f"**{source}** · {result['category']}")
                st.write(result["excerpt"])
else:
    st.write("Enter a few words to search across indexed documents.")
    st.caption("Search matches are ranked by SQLite's built-in BM25 full-text search.")

with st.expander("Manage indexed documents"):
    if not documents:
        st.write("No documents have been indexed yet.")
    else:
        for document in documents:
            col1, col2 = st.columns([4, 1])
            col1.write(
                f"**{document['filename']}** · {document['category']} · "
                f"{document['chunk_count']} passage(s)"
            )
            if col2.button("Remove", key=f"remove_{document['id']}"):
                store.delete_document(document["id"])
                st.rerun()

st.caption("This app stores extracted text and document names in a local SQLite database. It does not upload documents to an AI service.")
