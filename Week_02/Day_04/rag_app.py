import os  # Read environment variables for API keys and runtime configuration.
import tempfile  # Write uploaded PDFs to temporary files for PyPDFLoader.
from dotenv import load_dotenv
import streamlit as st  # Render the interactive web UI and manage session state.
from langchain_community.document_loaders import PyPDFLoader  # Extract text and page metadata from PDF files.
from langchain_community.vectorstores import FAISS  # Store and search document embeddings in memory.
from langchain_core.output_parsers import StrOutputParser  # Convert LLM chat responses into plain strings.
from langchain_core.prompts import ChatPromptTemplate  # Structure grounded RAG instructions and context.
from langchain_huggingface import HuggingFaceEmbeddings  # Compute local embeddings using Hugging Face models.
from langchain_openai import ChatOpenAI  # Generate answers using OpenAI chat models.
from langchain_text_splitters import RecursiveCharacterTextSplitter  # Split page documents into overlapping chunks.

EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"  # Default local Hugging Face embedding model.
LLM_MODEL = "gpt-4o-mini"  # Default OpenAI chat model for grounded synthesis.

load_dotenv()

@st.cache_resource(show_spinner="Loading Hugging Face embedding model...")
def get_embeddings() -> HuggingFaceEmbeddings:
    """Create and cache the Hugging Face embedding client across reruns."""
    return HuggingFaceEmbeddings(  # Initialize normalized local embeddings for cosine-style similarity.
        model_name=EMBEDDING_MODEL,
        encode_kwargs={"normalize_embeddings": True},
    )


def load_and_chunk_pdfs(uploaded_files, chunk_size: int, chunk_overlap: int) -> list:
    """Load multiple PDFs, attach original filenames, and split into chunks."""
    splitter = RecursiveCharacterTextSplitter(  # Keep chunks compact enough to avoid noisy multi-page citations.
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        add_start_index=True,
    )
    all_chunks = []  # Accumulate chunks from every uploaded PDF into one list.

    with tempfile.TemporaryDirectory() as tmp_dir:  # Automatically clean up temporary PDF files after indexing.
        for uploaded_file in uploaded_files:
            temp_path = os.path.join(tmp_dir, uploaded_file.name)  # Preserve the original filename for citations.
            with open(temp_path, "wb") as f:
                f.write(uploaded_file.getbuffer())  # Persist uploaded bytes so PyPDFLoader can read them.

            pages = PyPDFLoader(temp_path).load()  # Extract one Document per PDF page with 0-based page metadata.
            for page in pages:
                page.metadata["source_file"] = uploaded_file.name  # Store clean filename instead of temp path.
                page.metadata["page_number"] = page.metadata.get("page", 0) + 1  # Convert to human 1-based page number.

            all_chunks.extend(splitter.split_documents(pages))  # Append chunks while preserving page metadata.

    return all_chunks


def build_vector_store(chunks: list, embeddings: HuggingFaceEmbeddings) -> FAISS:
    """Build a single FAISS vector index from all chunks."""
    return FAISS.from_documents(chunks, embeddings)  # Embed and index all documents into one FAISS store.


def format_context(docs: list) -> str:
    """Format retrieved chunks with explicit file and page labels for the LLM."""
    blocks = []  # Collect labeled excerpts so the model can cite accurately and spot conflicts.
    for i, doc in enumerate(docs, start=1):
        source_file = doc.metadata.get("source_file", "unknown.pdf")  # Fallback if metadata is missing.
        page_number = doc.metadata.get("page_number", "?")  # Fallback page label.
        blocks.append(f"[{i}] File: {source_file} | Page: {page_number}\n{doc.page_content}")
    return "\n\n---\n\n".join(blocks)


def answer_question(question: str, vector_store: FAISS, top_k: int) -> tuple[str, list]:
    """Retrieve relevant chunks across all PDFs and generate a cited answer."""
    api_key = os.getenv("OPENAI_API_KEY")  # Read the OpenAI key strictly from the environment.
    if not api_key:
        raise RuntimeError("OPENAI_API_KEY environment variable is not set.")

    docs = vector_store.similarity_search(question, k=top_k)  # Query the single FAISS index across all files.
    context = format_context(docs)  # Attach file and page headers to every retrieved chunk.

    prompt = ChatPromptTemplate.from_messages([  # Enforce grounding, conflict disclosure, and inline citations.
        (
            "system",
            "You are a precise research assistant answering questions across multiple PDFs. "
            "Use ONLY the provided context. Cite sources inline as (filename, p. X). "
            "If documents disagree or state different numbers/policies, explicitly state the conflict "
            "and quote each side with its file and page instead of silently picking one. "
            "If the answer is not in the context, say so clearly.",
        ),
        (
            "human",
            "Question: {question}\n\nRetrieved Context:\n{context}",
        ),
    ])

    llm = ChatOpenAI(model=LLM_MODEL, temperature=0, api_key=api_key)  # Deterministic synthesis for factual QA.
    chain = prompt | llm | StrOutputParser()  # Compose prompt, OpenAI model, and string parser.
    answer = chain.invoke({"question": question, "context": context})  # Run RAG generation.
    return answer, docs


def main() -> None:
    """Run the Streamlit Multi-PDF RAG application."""
    st.set_page_config(page_title="Multi-PDF RAG (FAISS + HuggingFace + OpenAI)", layout="wide")  # Configure page layout.
    st.title("Multi-PDF RAG Assistant")  # Display app title.
    st.caption("Upload multiple PDFs, index them into one FAISS store with Hugging Face embeddings, and query with citations.")

    st.session_state.setdefault("vector_store", None)  # Hold the single FAISS index in session state.
    st.session_state.setdefault("chunk_count", 0)  # Track how many chunks were indexed.
    st.session_state.setdefault("indexed_files", [])  # Track which PDFs are currently in the index.

    with st.sidebar:
        st.header("Index Settings")  # Group retrieval and chunking controls.
        chunk_size = st.slider("Chunk size", min_value=300, max_value=1500, value=700, step=100)  # Smaller chunks reduce multi-page sprawl.
        chunk_overlap = st.slider("Chunk overlap", min_value=0, max_value=300, value=120, step=20)  # Preserve context across chunk boundaries.
        top_k = st.slider("Retrieved chunks (k)", min_value=2, max_value=10, value=5, step=1)  # Control cross-document retrieval breadth.
        st.markdown(f"**Embeddings:** `{EMBEDDING_MODEL}`")  # Show active Hugging Face model.
        st.markdown(f"**Generator:** `{LLM_MODEL}`")  # Show active OpenAI model.
        st.markdown(f"**API Key status:** {'Set' if os.getenv('OPENAI_API_KEY') else 'Missing'}")  # Surface env var status.

    uploaded_files = st.file_uploader(  # Accept multiple PDFs in one selection.
        "Upload PDF files",
        type=["pdf"],
        accept_multiple_files=True,
    )

    if st.button("Build Vector Database", type="primary", disabled=not uploaded_files):
        with st.spinner("Chunking and embedding PDFs into FAISS..."):
            chunks = load_and_chunk_pdfs(uploaded_files, chunk_size, chunk_overlap)  # Process all PDFs together.
            embeddings = get_embeddings()  # Reuse cached Hugging Face embedding model.
            st.session_state.vector_store = build_vector_store(chunks, embeddings)  # Save single FAISS store in session state.
            st.session_state.chunk_count = len(chunks)  # Store total indexed chunk count.
            st.session_state.indexed_files = [f.name for f in uploaded_files]  # Record indexed filenames.
        st.success(f"Indexed {st.session_state.chunk_count} chunks across {len(uploaded_files)} PDF(s).")  # Report chunk count.

    if st.session_state.vector_store is not None:
        st.info(  # Summarize current vector store contents.
            f"Active FAISS store: **{st.session_state.chunk_count}** chunks from "
            f"{', '.join(st.session_state.indexed_files)}"
        )

    question = st.text_input("Ask a question across your uploaded PDFs")  # Capture user query.
    if question:
        if st.session_state.vector_store is None:
            st.warning("Upload PDFs and click **Build Vector Database** first.")  # Guard against uninitialized index.
            return

        try:
            with st.spinner("Retrieving sources and generating answer..."):
                answer, docs = answer_question(question, st.session_state.vector_store, top_k)  # Query FAISS and OpenAI.
        except RuntimeError as exc:
            st.error(str(exc))  # Surface missing OPENAI_API_KEY clearly.
            return

        st.subheader("Answer")  # Render synthesized response.
        st.write(answer)

        st.subheader("Sources")  # Display deduplicated file and page citations plus expandable previews.
        seen = set()  # Avoid duplicate citation rows for adjacent chunks on the same page.
        for doc in docs:
            source_file = doc.metadata.get("source_file", "unknown.pdf")
            page_number = doc.metadata.get("page_number", "?")
            key = (source_file, page_number)
            if key not in seen:
                seen.add(key)
                st.markdown(f"- **{source_file}** — Page **{page_number}**")
            with st.expander(f"Excerpt: {source_file} (p. {page_number})"):
                st.write(doc.page_content)


if __name__ == "__main__":
    main()  # Entry point when executed directly.