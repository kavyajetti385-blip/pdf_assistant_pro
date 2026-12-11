import streamlit as st

st.set_page_config(
    page_title="DocuMind AI Test",
    page_icon="📚"
)

st.title("📚 DocuMind AI")
st.subheader("PDF Question Answering Assistant")

st.success("Streamlit is working successfully!")

name = st.text_input("Enter your name")

if name:
    st.write(f"Welcome, {name}!")

uploaded_file = st.file_uploader(
    "Upload your PDF",
    type=["pdf"]
)

if uploaded_file:
    st.success("PDF uploaded successfully!")