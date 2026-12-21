import streamlit as st
from groq import Groq
from pypdf import PdfReader

st.set_page_config(page_title="PU10 - Exam Hacker", page_icon="📚")
st.title("📚 PU10: Karnataka PU Top 10 Repeated Questions")
st.write("Upload your chapter PDF + optional past question papers to get exact board-pattern questions.")

key = st.secrets["GROQ_API_KEY"]

subject = st.selectbox("Select Subject", ["Physics", "Chemistry", "Mathematics", "Computer Science", "Biology"])
pdf = st.file_uploader("1. Upload Chapter PDF (Required)", type=["pdf"])
past_papers = st.file_uploader("2. Upload Past Question Papers PDFs (Optional - for 100% accuracy)", type=["pdf"], accept_multiple_files=True)

if pdf and st.button("Generate Exam Blueprint Questions"):
    with st.spinner("Analyzing chapter and matching Karnataka PU Board patterns..."):
        chapter_text = "".join(p.extract_text() or "" for p in PdfReader(pdf).pages[:18])
        
        papers_text = ""
        if past_papers:
            for paper in past_papers:
                papers_text += "".join(p.extract_text() or "" for p in PdfReader(paper).pages[:10])

        client = Groq(api_key=key)
        prompt = f"""You are a senior Karnataka 1st PUC {subject} Board examiner. 
Analyze the chapter below and extract the Top 10 most repeated board exam questions strictly following the Karnataka PU blueprint:
- 2 One-Mark Questions (Definitions / MCQs)
- 3 Two-Mark Questions (Short concepts / formulas)
- 3 Three-Mark Questions (Derivations / medium numericals)
- 2 Five-Mark Questions (Major derivations / long problems)

If past question papers are provided below, prioritize questions that actually appear in them and mention how frequently they repeat. Provide clear, step-by-step board-ready answers for each.

CHAPTER TEXT:
{chapter_text[:18000]}

PAST PAPERS TEXT:
{papers_text[:10000]}"""

        res = client.chat.completions.create(
            model="openai/gpt-oss-120b",
            messages=[{"role": "user", "content": prompt}]
        )
        st.markdown(res.choices[0].message.content)
        st.download_button("📥 Download Questions & Answers (.txt)", res.choices[0].message.content, file_name=f"PU10_{subject}_Top10.txt")