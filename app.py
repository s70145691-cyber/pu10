import base64
import streamlit as st
from groq import Groq
from pypdf import PdfReader

def extract_full_chapter(pdf_file, max_chars=22000):
    reader = PdfReader(pdf_file)
    total_pages = len(reader.pages)
    if total_pages == 0:
        return ""
    all_pages = [p.extract_text() or "" for p in reader.pages]
    full_text = "\n".join(all_pages)
    if len(full_text) <= max_chars:
        return full_text
    # Evenly sample start, middle, and end (summary/exercises) across all pages
    third = max_chars // 3
    mid_start = max(0, (len(full_text) // 2) - (third // 2))
    return (
        "--- CHAPTER START ---\n" + full_text[:third] +
        "\n--- CHAPTER MIDDLE ---\n" + full_text[mid_start:mid_start + third] +
        "\n--- CHAPTER END & SUMMARY ---\n" + full_text[-third:]
    )

st.set_page_config(page_title="PU10 - Exam Hacker & AI Tutor", page_icon="📚")
st.title("📚 PU10: Karnataka PU Exam Hacker & AI Tutor")

key = st.secrets["GROQ_API_KEY"]
client = Groq(api_key=key)

tab1, tab2, tab3 = st.tabs(["🔥 Top 10 Questions", "🎯 15-Mark NCERT MCQs", "🤖 AI Doubt Tutor"])

with tab1:
    st.write("Upload your chapter PDF—our AI scans the entire chapter (start, middle & summary) against Karnataka PU Board past trends.")
    puc_class1 = st.radio("Select Class:", ["1st PUC", "2nd PUC"], horizontal=True, key="cls1")
    subject = st.selectbox("Select Subject", ["Physics", "Chemistry", "Mathematics", "Computer Science", "Biology"], key="sub1")
    pdf = st.file_uploader("Upload Chapter PDF", type=["pdf"], key="pdf1")

    if pdf and st.button("Generate Top 10 Board Questions"):
        with st.spinner("Scanning entire chapter & matching Karnataka PU past exam trends..."):
            chapter_text = extract_full_chapter(pdf)
            prompt = f"""You are a senior Karnataka {puc_class1} {subject} Board examiner with complete knowledge of KSEAB/PUE previous year question papers (2015–2026) and NCERT textbooks.
Analyze the entire chapter below (covering start, middle, and end summary/exercises) and extract the Top 10 most repeatedly asked board exam questions strictly following the Karnataka PU blueprint:
- 2 One-Mark Questions (Definitions / Units / Direct concepts)
- 3 Two-Mark Questions (Short concepts / laws / formulas)
- 3 Three-Mark Questions (Derivations / medium numericals)
- 2 Five-Mark Questions (Major derivations / long problems)

For each question, mention why it is high-probability (e.g., frequently repeated in PU Board exams / key summary concept) and provide a clear, step-by-step board-ready answer.

CHAPTER TEXT:
{chapter_text}"""

            res = client.chat.completions.create(
                model="openai/gpt-oss-120b",
                messages=[{"role": "user", "content": prompt}]
            )
            st.markdown(res.choices[0].message.content)
            st.download_button("📥 Download Questions & Answers (.txt)", res.choices[0].message.content, file_name=f"PU10_{puc_class1}_{subject}_Top10.txt")

with tab2:
    st.write("Scans the entire chapter—including middle sections & final Summary boxes—to generate 15 board-level MCQs!")
    puc_class2 = st.radio("Select Class:", ["1st PUC", "2nd PUC"], horizontal=True, key="cls2")
    mcq_subject = st.selectbox("Select Subject", ["Physics", "Chemistry", "Mathematics", "Computer Science", "Biology"], key="sub2")
    mcq_pdf = st.file_uploader("Upload NCERT Chapter PDF", type=["pdf"], key="pdf2")

    if mcq_pdf and st.button("Generate 15 Full-Chapter MCQs"):
        with st.spinner("Scanning start, middle & summary boxes for 1-mark MCQ traps..."):
            ch_text = extract_full_chapter(mcq_pdf)
            mcq_prompt = f"""You are a Karnataka {puc_class2} {mcq_subject} Board paper setter creating the 15-mark MCQ section based on past KSEAB/PUE exam trends and NCERT textbooks.
Read the chapter sections below (Start, Middle, and End Summary/Exercises). Pick 15 high-probability 1-mark Multiple Choice Questions evenly distributed across the beginning, middle, and final summary boxes of the chapter—targeting hidden NCERT lines, exceptions, units, formulas, and repeated board 1-markers.
Format each clearly as:
Q1. [Question]
A) ...  B) ...  C) ...  D) ...
**Answer:** [Correct Option] — *Concept & Chapter Section (Start / Middle / Summary)*

CHAPTER TEXT:
{ch_text}"""

            res = client.chat.completions.create(
                model="openai/gpt-oss-120b",
                messages=[{"role": "user", "content": mcq_prompt}]
            )
            st.markdown(res.choices[0].message.content)
            st.download_button("📥 Download 15 MCQs Sheet (.txt)", res.choices[0].message.content, file_name=f"PU10_{puc_class2}_{mcq_subject}_15MCQs.txt")

with tab3:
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
Use simple everyday words, step-by-step logic, and exam tips so a PUC student understands it effortlessly.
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
