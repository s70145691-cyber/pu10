import base64
import streamlit as st
from groq import Groq
from pypdf import PdfReader

st.set_page_config(page_title="PU10 - Exam Hacker & AI Tutor", page_icon="📚")
st.title("📚 PU10: Karnataka PU Exam Hacker & AI Tutor")

key = st.secrets["GROQ_API_KEY"]
client = Groq(api_key=key)

tab1, tab2 = st.tabs(["🔥 Top 10 Board Questions", "🤖 AI Doubt Tutor (EN / ಕನ್ನಡ / हिंदी)"])

with tab1:
    st.write("Upload your chapter PDF + optional past question papers to get exact board-pattern questions.")
    subject = st.selectbox("Select Subject", ["Physics", "Chemistry", "Mathematics", "Computer Science", "Biology"])
    pdf = st.file_uploader("1. Upload Chapter PDF (Required)", type=["pdf"])
    past_papers = st.file_uploader("2. Upload Past Question Papers PDFs (Optional)", type=["pdf"], accept_multiple_files=True)

    if pdf and st.button("Generate Exam Blueprint Questions"):
        with st.spinner("Analyzing chapter and matching Karnataka PU Board patterns..."):
            chapter_text = "".join(p.extract_text() or "" for p in PdfReader(pdf).pages[:18])
            papers_text = ""
            if past_papers:
                for paper in past_papers:
                    papers_text += "".join(p.extract_text() or "" for p in PdfReader(paper).pages[:10])

            prompt = f"""You are a senior Karnataka 1st PUC {subject} Board examiner.
Analyze the chapter below and extract the Top 10 most repeated board exam questions strictly following the Karnataka PU blueprint:
- 2 One-Mark Questions (Definitions / MCQs)
- 3 Two-Mark Questions (Short concepts / formulas)
- 3 Three-Mark Questions (Derivations / medium numericals)
- 2 Five-Mark Questions (Major derivations / long problems)

Prioritize questions from the past papers if provided and mention how frequently they repeat. Provide clear, step-by-step board-ready answers.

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

with tab2:
    st.write("Ask any doubt or upload a photo of your textbook/question—get a clear explanation in your language!")
    lang = st.radio("Choose Explanation Language:", ["English", "Kannada (ಕನ್ನಡ)", "Hindi (हिंदी)"], horizontal=True)
    question_text = st.text_area("Type your question or concept here (optional if uploading a photo):")
    photo = st.file_uploader("Or upload a photo of the question / textbook page:", type=["jpg", "jpeg", "png"])

    if st.button("Explain Concept"):
        if not question_text and not photo:
            st.warning("Please type a question or upload a photo first!")
        else:
            with st.spinner(f"Explaining in {lang}..."):
                tutor_prompt = f"""You are a friendly, expert Karnataka PU tutor. Explain the concept or solve the question clearly in {lang}.
Use simple everyday words, step-by-step logic, and exam tips so a 1st PUC student understands it effortlessly.
Student's question/note: {question_text}"""

                if photo:
                    img_b64 = base64.b64encode(photo.read()).decode("utf-8")
                    res = client.chat.completions.create(
                        model="meta-llama/llama-4-scout-17b-16e-instruct",
                        messages=[{
                            "role": "user",
                            "content": [
                                {"type": "text", "text": tutor_prompt},
                                {"type": "image_url", "image_url": {"url": f"data:{photo.type};base64,{img_b64}"}}
                            ]
                        }]
                    )
                else:
                    res = client.chat.completions.create(
                        model="openai/gpt-oss-120b",
                        messages=[{"role": "user", "content": tutor_prompt}]
                    )
                st.markdown(res.choices[0].message.content)
