
import streamlit as st
from pathlib import Path

from agents import ask_agent
from tools import process_uploaded_files, get_document_sources


# ==================================================
# PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="AI Document Intelligence",
    page_icon="✦",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ==================================================
# CUSTOM CSS
# ==================================================

st.markdown("""
<style>

.stApp {
    background: radial-gradient(
        circle at 15% 10%,
        #182044 0%,
        #0b1020 38%,
        #080b16 100%
    );
    color: #f1f5ff;
}

header[data-testid="stHeader"] {
    background: transparent;
}

.block-container {
    padding-top: 2rem;
    max-width: 1250px;
}

[data-testid="stSidebar"] {
    background: #0b1020;
    border-right: 1px solid #252e49;
}

[data-testid="stSidebar"] * {
    color: #e3eaff;
}

.hero {
    padding: 35px;
    border-radius: 24px;
    background: linear-gradient(
        120deg,
        rgba(91, 75, 210, 0.28),
        rgba(20, 170, 190, 0.13)
    );
    border: 1px solid rgba(142, 150, 255, 0.25);
    margin-bottom: 25px;
}

.hero h1 {
    font-size: 36px;
    font-weight: 800;
    margin-bottom: 10px;
    background: linear-gradient(
        90deg,
        #ffffff,
        #8ca9ff,
        #54e4e5
    );
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}

.hero p {
    color: #aebbd8;
    font-size: 15px;
}

.section-heading {
    font-size: 21px;
    font-weight: 700;
    margin: 18px 0;
    color: #edf2ff;
}

.metric-card {
    background: rgba(24, 34, 61, 0.75);
    border: 1px solid #303c60;
    border-radius: 17px;
    padding: 19px;
    transition: 0.25s ease;
}

.metric-card:hover {
    border-color: #7787ff;
    transform: translateY(-3px);
}

.metric-label {
    color: #9baacb;
    font-size: 13px;
}

.metric-value {
    color: #ffffff;
    font-size: 25px;
    font-weight: 800;
    margin-top: 7px;
}

div.stButton > button {
    background: linear-gradient(
        90deg,
        #6558e8,
        #318fcf
    );
    color: white;
    border: none;
    border-radius: 12px;
    padding: 12px 20px;
    font-weight: 700;
    transition: 0.25s ease;
}

div.stButton > button:hover {
    transform: translateY(-2px);
    box-shadow: 0 5px 22px rgba(91, 100, 255, 0.35);
    color: white;
    border: none;
}

[data-testid="stChatMessage"] {
    background: rgba(24, 34, 61, 0.65);
    border: 1px solid #293654;
    border-radius: 17px;
    padding: 15px;
    margin-bottom: 12px;
}

[data-testid="stChatInput"] {
    border: 1px solid #5965a0;
    border-radius: 15px;
}

[data-testid="stFileUploader"] {
    background: rgba(24, 34, 61, 0.5);
    border: 1px dashed #6675b9;
    border-radius: 16px;
    padding: 15px;
}

.stExpander {
    border: 1px solid #344267;
    border-radius: 12px;
}

hr {
    border-color: #293654;
}

</style>
""", unsafe_allow_html=True)


# ==================================================
# SESSION STATE
# ==================================================

if "document_ready" not in st.session_state:
    st.session_state.document_ready = False

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

if "uploaded_names" not in st.session_state:
    st.session_state.uploaded_names = []


# ==================================================
# SIDEBAR
# ==================================================

with st.sidebar:

    st.markdown(
        "## ✦ DOC INTELLIGENCE"
    )

    st.caption("AI POWERED DOCUMENT WORKSPACE")

    st.divider()

    st.markdown("### NAVIGATION")

    st.markdown("✦ Overview")
    st.markdown("▣ Document Library")
    st.markdown("◉ AI Assistant")

    st.divider()

    st.markdown("### SYSTEM STATUS")

    if st.session_state.document_ready:
        st.success("Knowledge Base Active")
    else:
        st.info("Waiting for Documents")

    st.caption("Powered by LangChain + Gemini + FAISS")

    st.divider()

    st.caption("AI DOCUMENT INTELLIGENCE")
    st.caption("Personal AI Workspace | 2026")


# ==================================================
# HERO SECTION
# ==================================================

st.html("""
<div class="hero">

    <h1>AI Document Intelligence</h1>

    <p>
        Your intelligent workspace to upload, analyze,
        understand and interact with your documents.
    </p>

    <p>
        ✦ Powered by Gemini AI |
        LangChain Agents |
        FAISS
    </p>

</div>
""")


# ==================================================
# DASHBOARD METRICS
# ==================================================

col1, col2, col3 = st.columns(3)

with col1:

    st.html(f"""
    <div class="metric-card">
        <div class="metric-label">UPLOADED DOCUMENTS</div>
        <div class="metric-value">
            {len(st.session_state.uploaded_names)}
        </div>
    </div>
    """)

with col2:

    st.html(f"""
    <div class="metric-card">
        <div class="metric-label">CHAT MESSAGES</div>
        <div class="metric-value">
            {len(st.session_state.chat_history)}
        </div>
    </div>
    """)

with col3:

    status = (
        "ACTIVE"
        if st.session_state.document_ready
        else "IDLE"
    )

    st.html(f"""
    <div class="metric-card">
        <div class="metric-label">AI SYSTEM STATUS</div>
        <div class="metric-value">{status}</div>
    </div>
    """)


st.markdown("<br>", unsafe_allow_html=True)


# ==================================================
# DOCUMENT UPLOAD SECTION
# ==================================================

st.markdown(
    '<div class="section-heading">▣ Document Workspace</div>',
    unsafe_allow_html=True
)

with st.container(border=True):

    st.markdown("### Upload Your Knowledge")

    st.caption(
        "Upload PDF, DOCX and TXT files to build your AI knowledge base."
    )

    uploaded_files = st.file_uploader(
        "Drag and drop your documents here",
        type=["pdf", "txt", "docx"],
        accept_multiple_files=True,
        key="document_uploader"
    )

    if uploaded_files:

        st.markdown("### Selected Documents")

        for uploaded_file in uploaded_files:

            file_size = round(
                uploaded_file.size / 1024,
                2
            )

            st.write(
                f"📄 **{uploaded_file.name}** · {file_size} KB"
            )

    if st.button(
        "✦ Process Documents",
        disabled=not uploaded_files,
        use_container_width=True
    ):

        upload_dir = Path("uploads")
        upload_dir.mkdir(exist_ok=True)

        file_paths = []

        try:

            st.session_state.document_ready = False

            with st.spinner(
                "Analyzing and indexing your documents..."
            ):

                for uploaded_file in uploaded_files:

                    safe_name = Path(
                        uploaded_file.name
                    ).name

                    file_path = upload_dir / safe_name

                    file_path.write_bytes(
                        uploaded_file.getvalue()
                    )

                    file_paths.append(str(file_path))

                total_chunks = process_uploaded_files(
                    file_paths
                )

                st.session_state.document_ready = True

                st.session_state.chat_history = []

                st.session_state.uploaded_names = [
                    Path(path).name
                    for path in file_paths
                ]

            st.success(
                f"Successfully processed {len(file_paths)} documents "
                f"and created {total_chunks} chunks!"
            )

        except Exception as error:

            st.error(
                f"Processing failed: {error}"
            )

            st.exception(error)


# ==================================================
# DOCUMENT LIBRARY
# ==================================================

if st.session_state.document_ready:

    st.markdown(
        '<div class="section-heading">▣ Your Document Library</div>',
        unsafe_allow_html=True
    )

    with st.container(border=True):

        for name in st.session_state.uploaded_names:

            st.markdown(
                f"📄 **{name}** · :green[● Indexed]"
            )


st.markdown("<br>", unsafe_allow_html=True)


# ==================================================
# AI CHAT SECTION
# ==================================================

st.markdown(
    '<div class="section-heading">◉ AI Intelligence Assistant</div>',
    unsafe_allow_html=True
)

with st.container(border=True):

    st.markdown("### Chat with Your Documents")

    st.caption(
        "Ask questions and get intelligent answers from your knowledge base."
    )

    if not st.session_state.document_ready:

        st.info(
            "Your AI assistant is waiting. "
            "Upload and process documents first."
        )

    else:

        # Display previous chat messages

        for message in st.session_state.chat_history:

            with st.chat_message(message["role"]):

                st.markdown(message["content"])

                if message["role"] == "assistant":

                    sources = message.get("sources", [])

                    with st.expander("View Answer Sources"):

                        if sources:

                            for source in sources:

                                page = source.get("page")

                                if page is not None:

                                    st.write(
                                        f"📄 {source['file']} | "
                                        f"Page {page}"
                                    )

                                else:

                                    st.write(
                                        f"📄 {source['file']}"
                                    )

                        else:

                            st.write("No sources found.")

        # Chat input

        question = st.chat_input(
            "Ask anything about your uploaded documents..."
        )

        if question:

            # Save user message

            st.session_state.chat_history.append({
                "role": "user",
                "content": question
            })

            # Generate AI response

            with st.spinner(
                "AI is analyzing your question..."
            ):

                try:

                    answer = ask_agent(question)

                    sources = get_document_sources(question)

                except Exception as error:

                    answer = f"Error: {error}"
                    sources = []

            # Save AI response

            st.session_state.chat_history.append({
                "role": "assistant",
                "content": answer,
                "sources": sources
            })

            # Refresh application

            st.rerun()


# ==================================================
# FOOTER
# ==================================================

st.divider()

st.html("""
<div style="
    text-align: center;
    padding: 20px;
    color: #8291b2;
">

    <p style="font-weight:700;">
        ✦ AI DOCUMENT INTELLIGENCE
    </p>

    <small>
        Intelligent Documents. Smarter Decisions.
    </small>

</div>
""")
