
from pathlib import Path
from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings
from pypdf import PdfReader
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from config import GOOGLE_API_KEY
from docx import Document as DocxDocument
from langchain_core.documents import Document


def load_document(file_path):

    file_path = Path(file_path)
    extension = file_path.suffix.lower()

    documents = []

    # PDF Loading
    if extension == ".pdf":

        reader = PdfReader(str(file_path))

        for page_number, page in enumerate(reader.pages):

            text = page.extract_text() or ""

            if text.strip():
                documents.append(
                    Document(
                        page_content=text,
                        metadata={
                            "source": file_path.name,
                            "page": page_number + 1
                        }
                    )
                )

    # TXT Loading
    elif extension == ".txt":

        text = file_path.read_text(encoding="utf-8")

        documents.append(
            Document(
                page_content=text,
                metadata={"source": file_path.name}
            )
        )

    # DOCX Loading
    elif extension == ".docx":

        doc = DocxDocument(str(file_path))

        text = "\n".join(
            paragraph.text for paragraph in doc.paragraphs
            if paragraph.text.strip()
        )

        documents.append(
            Document(
                page_content=text,
                metadata={"source": file_path.name}
            )
        )

    else:
        raise ValueError("Unsupported file format!")

    return documents


from langchain_text_splitters import RecursiveCharacterTextSplitter


def split_documents(documents):

    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=50,
        length_function=len
    )

    chunks = text_splitter.split_documents(documents)

    return chunks


def create_embeddings():

    embeddings = HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2",
        model_kwargs={"device": "cpu"},
        encode_kwargs={"normalize_embeddings": True}
    )

    return embeddings


def create_vector_store(chunks, embeddings):

    vector_store = FAISS.from_documents(
        documents=chunks,
        embedding=embeddings
    )

    vector_store.save_local("vectorstore")

    return vector_store


def create_retriever(vector_store):

    retriever = vector_store.as_retriever(
        search_type="similarity",
        search_kwargs={"k": 3}
    )

    return retriever



def create_rag_chain():

    llm = ChatGoogleGenerativeAI(
        model="gemini-3.5-flash",
        google_api_key=GOOGLE_API_KEY,
        temperature=0
    )

    prompt = ChatPromptTemplate.from_template("""
    You are an intelligent document assistant.

    Answer the question using ONLY the provided context.

    If the answer is not available in the context,
    clearly say that the information is not available
    in the uploaded documents.

    Context:
    {context}

    Question:
    {question}

    Answer:
    """)

    chain = prompt | llm | StrOutputParser()

    return chain


def ask_question(question, retriever, rag_chain):

    documents = retriever.invoke(question)

    if not documents:
        return {
            "answer": "No relevant information found.",
            "sources": []
        }

    context = "\n\n".join(
        doc.page_content for doc in documents
    )

    answer = rag_chain.invoke({
        "context": context,
        "question": question
    })

    sources = [
        doc.metadata for doc in documents
    ]

    return {
        "answer": answer,
        "sources": sources
    }

