import streamlit as st
from io import BytesIO
from html import escape

from pdf_processor import extract_text_from_pdf
from qa_engine import find_answer

from reportlab.lib.pagesizes import A4
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer
)
from reportlab.lib.styles import getSampleStyleSheet


# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="PDF Assistant Pro",
    page_icon="📚",
    layout="wide"
)


# ==========================================
# PROFESSIONAL DESIGN
# ==========================================

st.markdown("""
<style>

.stApp {
    background-color: #f5f8ff;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
}

.main-title {
    font-size: 38px;
    font-weight: 800;
    color: #173b70;
}

.subtitle {
    font-size: 16px;
    color: #64748b;
}

div[data-testid="stMetric"] {
    background: white;
    padding: 20px;
    border-radius: 14px;
    border: 1px solid #e5eaf3;
    box-shadow: 0 4px 12px rgba(0,0,0,0.04);
}

.answer-card {
    background: white;
    padding: 22px;
    border-radius: 15px;
    border-left: 5px solid #2878e5;
    margin-top: 15px;
}

.feature-card {
    background: white;
    padding: 20px;
    border-radius: 14px;
    border: 1px solid #e5eaf3;
}

.stButton > button {
    background-color: #2563eb;
    color: white;
    border-radius: 9px;
    border: none;
    padding: 10px 20px;
}

.stButton > button:hover {
    background-color: #174db3;
    color: white;
}

</style>
""", unsafe_allow_html=True)


# ==========================================
# SESSION STATE
# ==========================================

defaults = {
    "pages": [],
    "filenames": [],
    "history": [],
    "last_result": None,
    "upload_signature": None
}

for key, value in defaults.items():

    if key not in st.session_state:
        st.session_state[key] = value


# ==========================================
# PDF REPORT GENERATOR
# ==========================================

def create_pdf_report(history):

    buffer = BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=40,
        leftMargin=40,
        topMargin=40,
        bottomMargin=40
    )

    styles = getSampleStyleSheet()

    story = []

    story.append(
        Paragraph(
            "PDF Assistant Pro",
            styles["Title"]
        )
    )

    story.append(
        Paragraph(
            "Question and Answer Report",
            styles["Heading2"]
        )
    )

    story.append(Spacer(1, 20))

    for index, item in enumerate(history, start=1):

        question = escape(str(item.get("question", "")))
        answer = escape(str(item.get("answer", "")))

        story.append(
            Paragraph(
                f"<b>Question {index}:</b> {question}",
                styles["Normal"]
            )
        )

        story.append(Spacer(1, 10))

        story.append(
            Paragraph(
                f"<b>Answer:</b> {answer}",
                styles["Normal"]
            )
        )

        story.append(Spacer(1, 10))

        score = item.get("score", 0)

        story.append(
            Paragraph(
                f"<b>Text Similarity:</b> {score}%",
                styles["Normal"]
            )
        )

        sources = item.get("sources", [])

        if sources:

            for source in sources:

                filename = escape(
                    str(source.get("filename", "Unknown PDF"))
                )

                page_number = source.get("page", "Unknown")

                story.append(
                    Paragraph(
                        f"Source: {filename} - Page {page_number}",
                        styles["Normal"]
                    )
                )

        else:

            story.append(
                Paragraph(
                    "Source page: " +
                    str(item.get("page") or "Not available"),
                    styles["Normal"]
                )
            )

        story.append(Spacer(1, 20))

    document.build(story)

    buffer.seek(0)

    return buffer.getvalue()


# ==========================================
# SIDEBAR NAVIGATION
# ==========================================

st.sidebar.title("📚 PDF Assistant Pro")

st.sidebar.caption(
    "Smart Document Question Answering System"
)

page = st.sidebar.radio(
    "MAIN MENU",
    [
        "🏠 Dashboard",
        "💬 Ask Questions",
        "📄 My Documents",
        "📜 Chat History"
    ]
)

st.sidebar.divider()

st.sidebar.markdown("### ✨ Features")

st.sidebar.write("📤 Multiple PDF Upload")
st.sidebar.write("🔍 Smart Text Search")
st.sidebar.write("📚 Source References")
st.sidebar.write("📥 PDF Report Download")
st.sidebar.write("📜 Chat History")


# ==========================================
# DASHBOARD
# ==========================================

if page == "🏠 Dashboard":

    st.markdown(
        '<div class="main-title">PDF Assistant Pro</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="subtitle">Your smart workspace for PDF documents.</div>',
        unsafe_allow_html=True
    )

    st.write("")

    st.subheader("📤 Upload PDF Documents")

    uploaded_files = st.file_uploader(
        "Choose PDF files",
        type=["pdf"],
        accept_multiple_files=True,
        key="pdf_uploader"
    )

    if uploaded_files:

        signature = tuple(
            (file.name, file.size)
            for file in uploaded_files
        )

        if signature != st.session_state.upload_signature:

            new_pages = []
            new_filenames = []

            with st.spinner("Extracting PDF text..."):

                for file in uploaded_files:

                    try:

                        file.seek(0)

                        extracted_pages = extract_text_from_pdf(file)

                        if not extracted_pages:
                            st.warning(
                                f"No readable text found in {file.name}."
                            )
                            continue

                        for item in extracted_pages:

                            if isinstance(item, dict):

                                page_text = str(
                                    item.get("text", "")
                                )

                                page_number = item.get(
                                    "page", 1
                                )

                            else:

                                page_text = str(item)
                                page_number = 1

                            if page_text.strip():

                                new_pages.append({
                                    "text": page_text,
                                    "page": page_number,
                                    "filename": file.name
                                })

                        if any(
                            p["filename"] == file.name
                            for p in new_pages
                        ):
                            new_filenames.append(file.name)

                    except Exception as error:

                        st.error(
                            f"Could not read {file.name}: {error}"
                        )

            st.session_state.pages = new_pages
            st.session_state.filenames = new_filenames
            st.session_state.history = []
            st.session_state.last_result = None
            st.session_state.upload_signature = signature

            if new_pages:

                st.success(
                    "Your PDF documents are ready!"
                )

    st.write("")

    total_documents = len(
        st.session_state.filenames
    )

    total_pages = len(
        st.session_state.pages
    )

    total_words = sum(
        len(str(item.get("text", "")).split())
        for item in st.session_state.pages
        if isinstance(item, dict)
    )

    col1, col2, col3 = st.columns(3)

    with col1:

        st.metric(
            "Total Documents",
            total_documents
        )

    with col2:

        st.metric(
            "Total Pages",
            total_pages
        )

    with col3:

        st.metric(
            "Total Words",
            total_words
        )

    st.write("")

    st.subheader("✨ Explore Features")

    c1, c2, c3 = st.columns(3)

    with c1:

        st.markdown("### 📄")
        st.markdown("**Multiple Documents**")
        st.caption(
            "Upload and search multiple PDF documents."
        )

    with c2:

        st.markdown("### 💬")
        st.markdown("**Question Answering**")
        st.caption(
            "Find relevant information from your PDFs."
        )

    with c3:

        st.markdown("### 📥")
        st.markdown("**PDF Reports**")
        st.caption(
            "Download your answers and chat history."
        )


# ==========================================
# ASK QUESTIONS
# ==========================================

elif page == "💬 Ask Questions":

    st.title("💬 Ask Your PDF")

    st.caption(
        "Enter a question to find relevant information in your documents."
    )

    if not st.session_state.pages:

        st.warning(
            "Please upload a PDF from the Dashboard first."
        )

    else:

        st.success(
            f"{len(st.session_state.filenames)} document(s) available."
        )

        with st.form("question_form"):

            question = st.text_input(
                "Your Question",
                placeholder="Example: Explain the main topic."
            )

            submitted = st.form_submit_button(
                "🔍 Find Answer"
            )

        if submitted:

            if not question.strip():

                st.warning(
                    "Please enter your question."
                )

            else:

                with st.spinner(
                    "Searching your PDF documents..."
                ):

                    try:

                        result = find_answer(
                            st.session_state.pages,
                            question
                        )

                        answer = str(
                            result.get(
                                "answer",
                                "No answer found."
                            )
                        )

                        score = float(
                            result.get("score", 0)
                        )

                        score = max(
                            0.0,
                            min(1.0, score)
                        )

                        page_number = result.get("page")

                        sources = result.get(
                            "sources",
                            []
                        )

                        if not sources and page_number:

                            sources = [{
                                "filename": result.get(
                                    "filename",
                                    "Unknown PDF"
                                ),
                                "page": page_number
                            }]

                        answer_data = {
                            "question": question,
                            "answer": answer,
                            "score": round(score * 100, 2),
                            "page": page_number,
                            "filename": result.get(
                                "filename"
                            ),
                            "sources": sources
                        }

                        st.session_state.last_result = answer_data

                        st.session_state.history.append(
                            answer_data
                        )

                    except Exception as error:

                        st.error(
                            f"Question processing error: {error}"
                        )

        # SHOW ANSWER

        if st.session_state.last_result:

            result = st.session_state.last_result

            st.divider()

            st.subheader("💡 Answer")

            st.markdown(
                '<div class="answer-card">',
                unsafe_allow_html=True
            )

            st.write(
                result["answer"]
            )

            st.markdown(
                '</div>',
                unsafe_allow_html=True
            )

            col1, col2 = st.columns(2)

            with col1:

                st.metric(
                    "Text Similarity",
                    f'{result["score"]}%'
                )

            with col2:

                st.metric(
                    "Best Matching Page",
                    str(result["page"])
                    if result["page"]
                    else "Not available"
                )

            st.caption(
                "Text similarity indicates how closely the question matches the PDF text. It does not guarantee answer correctness."
            )

            st.divider()

            st.subheader("📚 Source References")

            if result.get("sources"):

                for source in result["sources"]:

                    filename = source.get(
                        "filename",
                        "Unknown PDF"
                    )

                    page_number = source.get(
                        "page",
                        "Unknown"
                    )

                    st.info(
                        f"📄 {filename} — Page {page_number}"
                    )

            else:

                st.info(
                    "No source reference is available."
                )

            st.divider()

            report = create_pdf_report(
                [result]
            )

            st.download_button(
                label="📥 Download This Answer as PDF",
                data=report,
                file_name="PDF_Answer_Report.pdf",
                mime="application/pdf"
            )


# ==========================================
# MY DOCUMENTS
# ==========================================

elif page == "📄 My Documents":

    st.title("📄 My Documents")

    st.caption(
        "View your uploaded PDF documents."
    )

    if st.session_state.filenames:

        for index, filename in enumerate(
            st.session_state.filenames,
            start=1
        ):

            st.markdown(
                f"### 📕 {index}. {escape(filename)}"
            )

        st.divider()

        st.metric(
            "Total Documents",
            len(st.session_state.filenames)
        )

        st.metric(
            "Total Pages",
            len(st.session_state.pages)
        )

        if st.button("🗑️ Clear All Documents"):

            st.session_state.pages = []
            st.session_state.filenames = []
            st.session_state.history = []
            st.session_state.last_result = None
            st.session_state.upload_signature = None

            st.rerun()

    else:

        st.info(
            "No documents uploaded. Visit Dashboard to upload PDFs."
        )


# ==========================================
# CHAT HISTORY
# ==========================================

elif page == "📜 Chat History":

    st.title("📜 Chat History")

    st.caption(
        "Review your previous questions and answers."
    )

    if st.session_state.history:

        for index, item in enumerate(
            reversed(st.session_state.history),
            start=1
        ):

            with st.expander(
                f"Question {index}: {item['question']}"
            ):

                st.markdown("**Answer:**")

                st.write(
                    item["answer"]
                )

                st.write(
                    f"Text Similarity: {item['score']}%"
                )

                if item.get("sources"):

                    st.markdown("**Sources:**")

                    for source in item["sources"]:

                        st.write(
                            f"{source.get('filename', 'Unknown PDF')} - Page {source.get('page', 'Unknown')}"
                        )

                else:

                    st.write(
                        f"Page: {item.get('page') or 'Not available'}"
                    )

        st.divider()

        report = create_pdf_report(
            st.session_state.history
        )

        st.download_button(
            label="📥 Download Complete Chat History",
            data=report,
            file_name="Complete_Chat_History.pdf",
            mime="application/pdf"
        )

        if st.button("🗑️ Clear Chat History"):

            st.session_state.history = []
            st.session_state.last_result = None

            st.rerun()

    else:

        st.info(
            "Your questions and answers will appear here."
        )


# ==========================================
# FOOTER
# ==========================================

st.divider()

st.markdown(
    """
    <center>
        <p style="color:#64748b;">
            📚 PDF Assistant Pro
            <br>
            Smart Document Question Answering System
        </p>
    </center>
    """,
    unsafe_allow_html=True
)