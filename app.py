import os
import glob
import base64
import streamlit as st
from groq import Groq
from pypdf import PdfReader

def extract_full_chapter(pdf_file, max_chars=16000):
    reader = PdfReader(pdf_file)
    all_pages = [p.extract_text() or "" for p in reader.pages]
    full_text = "\n".join(all_pages)
    if len(full_text) <= max_chars:
        return full_text
    third = max_chars // 3
    mid_start = max(0, (len(full_text) // 2) - (third // 2))
    return (
        "--- CHAPTER START ---\n" + full_text[:third] +
        "\n--- CHAPTER MIDDLE ---\n" + full_text[mid_start:mid_start + third] +
        "\n--- CHAPTER END & SUMMARY ---\n" + full_text[-third:]
    )

def load_model_papers(puc_class, subject, max_chars=18000):
    class_keys = ["1st", "first", "i_puc", "ipuc"] if "1st" in puc_class else ["2nd", "second", "ii_puc", "iipuc"]
    subj_key = "math" if subject == "Mathematics" else ("computer" if subject == "ComputerScience" else subject.lower())

    all_candidates = sorted(set(glob.glob("papers/*") + glob.glob("*")))
    matched_files = []
    for filepath in all_candidates:
        if not os.path.isfile(filepath):
            continue
        filename = os.path.basename(filepath).lower()
        if (filename.endswith(".pdf") or filename.endswith(".txt")):
            if any(k in filename for k in class_keys) and subj_key in filename:
                matched_files.append(filepath)

    if not matched_files:
        return "", []

    combined_papers = ""
    loaded_names = []
    per_file_budget = max(3000, max_chars // len(matched_files))
    for filepath in matched_files:
        fname = os.path.basename(filepath)
        try:
            if fname.lower().endswith(".txt"):
                with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
                    text = f.read()
            else:
                reader = PdfReader(filepath)
                text = "\n".join(p.extract_text() or "" for p in reader.pages)

            if len(text.strip()) > 50:
                combined_papers += f"\n=== OFFICIAL KSEAB MODEL PAPER: {fname} ===\n" + text[:per_file_budget]
                loaded_names.append(fname)
        except Exception:
            pass
    return combined_papers[:max_chars], loaded_names

SUBJECT_LIST = ["Physics", "Chemistry", "Mathematics", "ComputerScience", "Biology", "Kannada", "English"]

st.set_page_config(page_title="PU10 - Official Karnataka PU Exam Hacker", page_icon="📚")
st.title("📚 PU10: Official Karnataka PU Exam Hacker")
st.caption("Grounded in official KSEAB Current-Year Model Question Papers & NCERT/State Textbooks.")

key = st.secrets["GROQ_API_KEY"]
client = Groq(api_key=key)

tab1, tab2, tab3 = st.tabs(["🔥 Model Paper Questions", "🎯 15-Mark Chapter MCQs", "🤖 AI Doubt Tutor"])

with tab1:
    puc_class1 = st.radio("Select Class:", ["1st PUC", "2nd PUC"], horizontal=True, key="cls1")
    subject = st.selectbox("Select Subject:", SUBJECT_LIST, key="sub1")
    papers_text, loaded_papers = load_model_papers(puc_class1, subject)

    if loaded_papers:
        st.success(f"✅ Official KSEAB Model Papers Loaded ({len(loaded_papers)}): {', '.join(loaded_papers)}")
    else:
        st.warning(f"⚠️ No readable model papers found for {puc_class1} {subject} yet.")

    pdf = st.file_uploader("Upload Chapter PDF", type=["pdf"], key="pdf1")

    if pdf and st.button("Extract Model Paper Blueprint Questions"):
        if not loaded_papers:
            st.error("Please ensure the official KSEAB model paper PDF for this subject is uploaded to GitHub.")
        else:
            with st.spinner("Matching your chapter against this year's official KSEAB Model Question Papers..."):
                chapter_text = extract_full_chapter(pdf)
                prompt = f"""You are a senior Karnataka {puc_class1} {subject} Board Exam Analyst.
Your job is to cross-check the uploaded CHAPTER TEXT against this year's OFFICIAL KSEAB MODEL QUESTION PAPERS provided below.

STRICT ACCURACY RULES:
1. DO NOT invent or guess random questions.
2. First, extract ALL exact questions from the OFFICIAL KSEAB MODEL QUESTION PAPERS below that belong to this chapter, citing the exact model paper filename for each (e.g., [Source: {loaded_papers[0]}]).
3. Next, using the exact question style, marks weightage, and blueprint pattern seen in those official model papers, highlight the top high-probability questions from the CHAPTER TEXT (across 1-Mark, 2-Mark, 3-Mark, and 5-Mark sections) up to 10 total questions—clearly labeling which ones are **Direct Model Paper Questions** vs. **Model-Pattern Chapter Questions**.
4. Provide crisp, full-marks Karnataka PU board-ready answers for every question.

CHAPTER TEXT:
{chapter_text}

OFFICIAL KSEAB MODEL QUESTION PAPERS:
{papers_text}"""

                res = client.chat.completions.create(
                    model="openai/gpt-oss-120b",
                    messages=[{"role": "user", "content": prompt}]
                )
                st.markdown(res.choices[0].message.content)
                st.download_button("📥 Download Model Paper Questions (.txt)", res.choices[0].message.content, file_name=f"PU10_Model_{puc_class1}_{subject}.txt")

with tab2:
    puc_class2 = st.radio("Select Class:", ["1st PUC", "2nd PUC"], horizontal=True, key="cls2")
    mcq_subject = st.selectbox("Select Subject:", SUBJECT_LIST, key="sub2")
    mcq_papers_text, mcq_loaded = load_model_papers(puc_class2, mcq_subject)

    if mcq_loaded:
        st.info(f"📚 Cross-checking against {len(mcq_loaded)} Official Model Paper(s) + full chapter.")

    mcq_pdf = st.file_uploader("Upload Chapter PDF", type=["pdf"], key="pdf2")

    if mcq_pdf and st.button("Generate 15 Model-Pattern MCQs"):
        with st.spinner("Scanning chapter start, middle & summary + official model paper 1-markers..."):
            ch_text = extract_full_chapter(mcq_pdf)
            mcq_prompt = f"""You are a Karnataka {puc_class2} {mcq_subject} Board paper setter creating the 15-mark MCQ section based on this year's official KSEAB Model Question Papers.
First, include any real 1-mark MCQs from the OFFICIAL KSEAB MODEL QUESTION PAPERS below that belong to this chapter (cite the filename).
Second, fill the remaining slots up to 15 total MCQs by converting exact factual lines, definitions, units, and exceptions from the Start, Middle, and Summary sections of the CHAPTER TEXT into 1-mark MCQs matching the official model paper difficulty.
Format each clearly as:
Q1. [Question]
A) ...  B) ...  C) ...  D) ...
**Answer:** [Correct Option] — *Source: [Model Paper Filename OR Exact Chapter Section]*

CHAPTER TEXT:
{ch_text}

OFFICIAL KSEAB MODEL QUESTION PAPERS:
{mcq_papers_text}"""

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
