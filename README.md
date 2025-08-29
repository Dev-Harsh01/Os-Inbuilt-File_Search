# 📂 Gemini RAG Document Finder – Detailed Documentation

Welcome to the documentation for the **Gemini RAG Document Finder** project. This system enables users to upload PDF, Word, and Excel files, index and search their content with semantic understanding, and retrieve relevant answers using Google Gemini's generative AI. Below, you'll find a comprehensive explanation of each code file, their responsibilities, functional flows, and API interactions.

---

## 🔥 High-Level Architecture Overview

This project is architected as a **Retrieval-Augmented Generation (RAG)** system powered by Google Gemini and LangChain, with a Streamlit front-end. Here’s a high-level view:


## 📁 File-by-File Documentation

---

### 1. `gemini_helper.py`

#### **Purpose**
This module is responsible for interacting with the Google Gemini generative model. It forms a prompt using the user's query and document context, sends it to Gemini, and returns a detailed, context-aware response.

#### **Core Functionality**

- **Google Gemini Configuration**:  
  Configures the Gemini API with an API key.
- **`query_gemini()`**:  
  Takes relevant document chunks and a user query, constructs a prompt, and sends it to Gemini for a generative answer.

#### **Detailed Flow**

```mermaid
sequenceDiagram
    participant User
    participant App as app.py
    participant GeminiHelper as gemini_helper.py
    participant GeminiAPI as Google Gemini

    User->>App: Submit natural language query
    App->>GeminiHelper: query_gemini(context_chunks, user_query)
    GeminiHelper->>GeminiAPI: Send prompt (context + user query)
    GeminiAPI-->>GeminiHelper: Gemini-generated response
    GeminiHelper-->>App: Return response text
    App-->>User: Display Gemini answer
```

#### **Key Function: `query_gemini()`**

```python
def query_gemini(context_chunks, user_query):
    """Sends context and query to Gemini and returns the model's response."""
    # Model selection
    model = genai.GenerativeModel("gemini-1.5-flash")
    # Prompt construction
    context_text = "\n\n".join([f"From {doc.metadata.get('file_path')}:\n{doc.page_content}" for doc in context_chunks])
    prompt = f"""
        You are a smart document finder. The user asked: {user_query}
        Here are the most relevant document excerpts:
        {context_text}
        Please:
        1. Identify the most likely file(s) they are referring to.
        2. Explain why it matches.
        3. Provide the file path(s).
        4. If relevant, summarize the content briefly.
    """
    # Model invocation
    response = model.generate_content(prompt)
    return response.text
```

#### **What this does:**
- Collects the most relevant chunks found via similarity search.
- Forms a prompt that asks Gemini to identify, explain, and summarize file matches.
- Calls the Gemini API and retrieves a textual answer.

---

### 2. `app.py`

#### **Purpose**
This is the entry-point Streamlit web application. It handles UI, file uploads, index creation/updating, and user queries, orchestrating the entire workflow.

#### **UI & Workflow Components**

- **File Upload**: Accepts PDF, DOCX, XLSX files.
- **Indexing**: Button to build/update semantic search index.
- **Query Input**: Allows users to enter a search question.
- **Results Display**: Shows Gemini's answer and matched file previews.

#### **Detailed UI & Data Flow**



#### **Key Features & Interactions**

- **Ensures upload folder exists** using `os.makedirs`.
- **Handles multiple file uploads** and writes them to disk.
- **Indexing**: On button press, calls `create_or_update_vectorstore` to build or update the semantic index.
- **Searching**:  
  - Loads vectorstore, searches for top 3 similar chunks.
  - Sends these to Gemini for final reasoning.
  - Displays Gemini's answer plus snippet previews from files.

#### **Main UI Logic (Simplified)**

```python
# FILE UPLOAD
uploaded_files = st.file_uploader(..., accept_multiple_files=True)
if uploaded_files:
    # Save each file
    ...

# INDEX BUILDING
if st.button("🔍 Build/Update Index"):
    vs = create_or_update_vectorstore()
    ...

# QUERY SEARCH
query = st.text_input("Enter your search query:")
if query:
    vs = load_vectorstore()
    results = vs.similarity_search(query, k=3)
    gemini_response = query_gemini(results, query)
    ...
```

#### **What this does:**
- Makes it easy for users to ingest files and build the search index.
- Abstracts all backend logic—users only see a simple, interactive app.

---

### 3. `vectorstor_manger.py`

#### **Purpose**
Handles all operations around the semantic vector store (FAISS). This includes document splitting, creating/updating the index, and loading for similarity search.

#### **Core Functions**

| Function                      | Purpose                                                                                         |
|-------------------------------|-------------------------------------------------------------------------------------------------|
| `split_documents(docs)`       | Splits documents into manageable chunks for embedding                                           |
| `create_or_update_vectorstore()` | Builds or updates the FAISS index with new/changed documents in the upload folder              |
| `load_vectorstore()`          | Loads an existing FAISS index from disk                                                         |

#### **Process Diagram: Indexing & Search**

```mermaid
flowchart LR
    subgraph Indexing
        D[load_documents] --> S[split_documents]
        S --> E[HuggingFace Embeddings]
        E --> F[FAISS Index]
    end
    subgraph Search
        Q[User Query] --> L[load_vectorstore]
        L --> SS[FAISS.similarity_search]
        SS --> R[Top K Results]
    end
```

#### **Main Workflow**

- **Uses HuggingFace Embeddings**:  
  For semantic understanding: `'sentence-transformers/all-MiniLM-L6-v2'`.
- **Chunking**:  
  Documents are split into ~500-character chunks (with overlap) to boost retrieval granularity.
- **Indexing**:  
  All chunks are added to a local FAISS vector index.
- **Update Logic**:  
  If an index exists, new chunks are appended; otherwise, a new index is created.
- **Search**:  
  When queried, retrieves the most similar chunks for downstream reasoning.

---

### 4. `document_loader.py`

#### **Purpose**
Abstracts the process of loading supported documents from the upload folder, using LangChain document loaders for each type.

#### **File Type Handling**

| File Extension | Loader Used                   | Notes                        |
|----------------|------------------------------|------------------------------|
| `.pdf`         | `PyPDFLoader`                | Handles multi-page PDFs      |
| `.docx`        | `UnstructuredWordDocumentLoader` | For Word documents           |
| `.xlsx`        | `UnstructuredExcelLoader`    | For Excel spreadsheets       |

#### **Loading Process**

- Iterates over all files in the upload folder.
- For each supported file type:
    - Loads using the appropriate loader.
    - Attaches `file_path` as metadata for downstream traceability.
    - Aggregates all loaded `Document` objects for further processing.
- Skips unsupported types and logs errors.

#### **Sample Logic**

```python
for file in os.listdir(folder_path):
    file_path = os.path.join(folder_path, file)
    if file.lower().endswith(".pdf"):
        loader = PyPDFLoader(file_path)
    elif file.lower().endswith(".docx"):
        loader = UnstructuredWordDocumentLoader(file_path)
    elif file.lower().endswith(".xlsx"):
        loader = UnstructuredExcelLoader(file_path)
    else:
        continue
    loaded_docs = loader.load()
    for d in loaded_docs:
        d.metadata["file_path"] = file_path
    docs.extend(loaded_docs)
```

---

## 🧩 Class and Data Relationships

```mermaid
classDiagram
    class app.py {
        +UI logic
        +File upload
        +Index trigger
        +Query trigger
    }
    class vectorstor_manger.py {
        +create_or_update_vectorstore()
        +load_vectorstore()
        +split_documents()
    }
    class document_loader.py {
        +load_documents()
    }
    class gemini_helper.py {
        +query_gemini()
    }
    app.py --> "uses" vectorstor_manger.py
    vectorstor_manger.py --> "calls" document_loader.py
    app.py --> "calls" gemini_helper.py
```

---

## 🛠️ Package Installation

> The project requires packages such as `streamlit`, `langchain`, `google-generativeai`, and various document loaders.  
> (Replace `package-name` with the required package, e.g., `streamlit`.)

```packagemanagers
{
    "commands": {
        "npm": "npm install package-name",
        "yarn": "yarn add package-name",
        "pnpm": "pnpm add package-name",
        "bun": "bun add package-name"
    }
}
```

---

## 🚦 API Endpoint Documentation

> This project is a Streamlit app and does **not** expose REST API endpoints.  
> All UI interactions are handled client-side via Streamlit's event loop.

*No API blocks are necessary.*

---

## 📝 Summary Table

| File                  | Responsibility                                              | Key Functions/Classes                   |
|-----------------------|------------------------------------------------------------|-----------------------------------------|
| `gemini_helper.py`    | Connects to Gemini, forms prompts, gets generative output  | `query_gemini`                          |
| `app.py`              | Streamlit UI, orchestrates uploading, indexing, searching  | UI logic, main event loop               |
| `vectorstor_manger.py`| Handles semantic indexing and retrieval (FAISS, embedding) | `create_or_update_vectorstore`, etc.    |
| `document_loader.py`  | Loads files via LangChain loaders, adds metadata           | `load_documents`                        |

---

## 💡 Key Takeaways

- **Searches are semantic**, not keyword-based—meaningful even for paraphrased queries.
- **Gemini provides human-like, context-aware answers**, explaining reasoning and summarizing matched files.
- **Easy extensibility**: Add more loaders or embedding models as needed.
- **All logic is modularized** for clarity, maintainability, and easy enhancement.

---

## 🧠 How to Extend

- **Add support for more file types**: Just plug in new loaders in `document_loader.py`.
- **Switch embedding models**: Change the model name in `vectorstor_manger.py`.
- **Swap generative models**: Use another provider or version in `gemini_helper.py`.

---

## 🚀 Usage Example

1. Launch the app:  
   `streamlit run app.py`
2. Upload your files in the web UI.
3. Click "Build/Update Index".
4. Enter a natural language query, e.g., _"What are the main findings in the 2022 sales report?"_
5. See Gemini's smart answer and document previews below.

---

> **Gemini RAG Document Finder** combines cutting-edge retrieval and generation to make enterprise document search as simple as talking to an expert.  
> 🌟 _Happy Searching!_
