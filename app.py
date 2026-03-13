import streamlit as st
import pdfplumber
from docx import Document
from analyzer import analyze_resume


st.set_page_config(page_title="AI Resume Analyzer", layout="wide")
st.title("AI Resume Analyzer using Groq API")
st.write("Upload a resume in PDF or DOCX format and paste a job description to get ATS-style feedback.")


def extract_text_from_pdf(uploaded_file) -> str:
    text = []
    with pdfplumber.open(uploaded_file) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                text.append(page_text)
    return "\n".join(text).strip()


def extract_text_from_docx(uploaded_file) -> str:
    doc = Document(uploaded_file)
    text = [para.text for para in doc.paragraphs if para.text.strip()]
    return "\n".join(text).strip()


uploaded_resume = st.file_uploader(
    "Upload Resume (PDF or DOCX)",
    type=["pdf", "docx"]
)

job_description = st.text_area("Job Description", height=300)

if st.button("Analyze"):
    if uploaded_resume is None:
        st.error("Please upload a resume.")
        st.stop()

    if not job_description.strip():
        st.error("Please paste the job description.")
        st.stop()

    try:
        if uploaded_resume.name.endswith(".pdf"):
            resume_text = extract_text_from_pdf(uploaded_resume)
        elif uploaded_resume.name.endswith(".docx"):
            resume_text = extract_text_from_docx(uploaded_resume)
        else:
            st.error("Unsupported file format. Please upload PDF or DOCX.")
            st.stop()

        if not resume_text.strip():
            st.error("Could not extract text from the uploaded resume.")
            st.stop()

        with st.spinner("Analyzing with Groq API..."):
            result = analyze_resume(resume_text, job_description)

        st.subheader("Match Score")
        st.write(result.get("match_score"))

        st.subheader("Strong Matches")
        strong_matches = result.get("strong_matches", [])
        if strong_matches:
            for item in strong_matches:
                st.write(f"- {item}")
        else:
            st.write("No strong matches found.")

        st.subheader("Missing Skills")
        missing_skills = result.get("missing_skills", [])
        if missing_skills:
            for item in missing_skills:
                st.write(f"- {item}")
        else:
            st.write("No major missing skills found.")

        st.subheader("Resume Improvements")
        improvements = result.get("resume_improvements", [])
        if improvements:
            for item in improvements:
                st.write(f"- {item}")
        else:
            st.write("No improvements returned.")

        st.subheader("Likely Interview Questions")
        questions = result.get("interview_questions", [])
        if questions:
            for item in questions:
                st.write(f"- {item}")
        else:
            st.write("No interview questions returned.")

        if "raw_output" in result:
            st.subheader("Raw Model Output")
            st.code(result["raw_output"])

    except Exception as e:
        st.error(f"Error while processing resume: {str(e)}")