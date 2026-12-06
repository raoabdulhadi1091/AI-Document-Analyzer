
from pathlib import Path
from langchain_core.tools import tool

from rag import (
    load_document,
    split_documents,
    create_embeddings,
    create_vector_store,
    create_retriever
)

vector_store = None
retriever = None


def process_uploaded_files(file_paths):

    global vector_store, retriever

    all_documents = []

    for file_path in file_paths:
        documents = load_document(file_path)
        all_documents.extend(documents)

    if not all_documents:
        raise ValueError("No readable content found in uploaded files.")

    chunks = split_documents(all_documents)

    if not chunks:
        raise ValueError("No text chunks found in uploaded documents.")

    embeddings = create_embeddings()

    vector_store = create_vector_store(chunks, embeddings)

    retriever = create_retriever(vector_store)

    return len(chunks)


@tool
def document_search(question: str) -> str:
    """Search all uploaded documents for relevant information."""

    if retriever is None:
        return "Please upload documents first."

    results = retriever.invoke(question)

    if not results:
        return "No relevant information found."

    return "\n\n".join(
        f"Source: {doc.metadata.get('source', 'Unknown')}\n"
        f"Content: {doc.page_content}"
        for doc in results
    )


@tool
def document_summary() -> str:
    """Retrieve relevant information from uploaded documents."""

    if retriever is None:
        return "Please upload documents first."

    results = retriever.invoke("Give an overview of the uploaded documents.")

    return "\n\n".join(
        doc.page_content for doc in results
    )


document_tools = [
    document_search,
    document_summary
]

def get_document_sources(question):

    if retriever is None:
        return []

    results = retriever.invoke(question)

    sources = []

    for doc in results:

        source = doc.metadata.get("source", "Unknown")
        page = doc.metadata.get("page")

        source_info = {
            "file": source,
            "page": page
        }

        if source_info not in sources:
            sources.append(source_info)

    return sources
