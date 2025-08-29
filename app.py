import os
import streamlit as st
from vectorstor_manger import create_or_update_vectorstore, load_vectorstore, UPLOAD_FOLDER
from gemini_helper import query_gemini

# Ensure upload folder exists
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

st.set_page_config(page_title="Gemini RAG Document Finder", layout="wide")
st.title("📂 Gemini-Powered RAG Document Finder")
st.write("Search your PDF, Word, and Excel files using **natural language**, powered by **Google Gemini**.")

# File uploader
uploaded_files = st.file_uploader("Upload your documents", type=["pdf", "docx", "xlsx"], accept_multiple_files=True)
if uploaded_files:
    for file in uploaded_files:
        with open(os.path.join(UPLOAD_FOLDER, file.name), "wb") as f:
            f.write(file.getbuffer())
    st.success(f"✅ Uploaded {len(uploaded_files)} file(s).")

# Build/Update index
if st.button("🔍 Build/Update Index"):
    with st.spinner("Indexing documents..."):
        vs = create_or_update_vectorstore()
    if vs:
        st.success("✅ Index updated successfully!")
    else:
        st.warning("⚠️ No documents found to index.")

# Search
query = st.text_input("Enter your search query:")
if query:
    vs = load_vectorstore()
    if vs:
        results = vs.similarity_search(query, k=3)

        st.subheader("📄 Search Results (Gemini Answer):")
        with st.spinner("Thinking..."):
            gemini_response = query_gemini(results, query)
        st.write(gemini_response)

        st.subheader("📂 Matched Files Preview:")
        for res in results:
            st.markdown(f"**File:** {res.metadata.get('file_path')}")
            st.markdown(f"**Preview:** {res.page_content[:200]}...")
            st.markdown("---")
    else:
        st.warning("⚠️ No index found. Please upload and index documents first.")
