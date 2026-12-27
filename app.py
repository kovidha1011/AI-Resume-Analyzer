
import streamlit as st
import re
import pandas as pd
import plotly.express as px
from io import BytesIO
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, HRFlowable
from docx import Document as WordDocument
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

from resume_parser import extract_resume_text
from resume_analyzer import analyze_resume
from job_matcher import match_resume_to_job
from ollama_client import ask_ai



# ==================================
# RESUME EXPORT HELPERS
# ==================================

def create_resume_pdf(resume_content):
    """Create a clean PDF from the AI-generated resume text."""
    buffer = BytesIO()

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "ResumeTitle",
        parent=styles["Title"],
        fontName="Helvetica-Bold",
        fontSize=17,
        leading=21,
        textColor=colors.HexColor("#17365D"),
        alignment=TA_CENTER,
        spaceAfter=8,
    )
    heading_style = ParagraphStyle(
        "ResumeHeading",
        parent=styles["Heading2"],
        fontName="Helvetica-Bold",
        fontSize=11,
        leading=14,
        textColor=colors.HexColor("#17365D"),
        spaceBefore=9,
        spaceAfter=4,
        keepWithNext=True,
    )
    body_style = ParagraphStyle(
        "ResumeBody",
        parent=styles["BodyText"],
        fontName="Helvetica",
        fontSize=9,
        leading=12,
        alignment=TA_LEFT,
        spaceAfter=4,
    )
    bullet_style = ParagraphStyle(
        "ResumeBullet",
        parent=body_style,
        leftIndent=12,
        firstLineIndent=-8,
        spaceAfter=3,
    )

    story = []
    first_content_line = True

    for raw_line in resume_content.splitlines():
        line = raw_line.strip()

        if not line:
            story.append(Spacer(1, 3))
            continue

        # Remove common Markdown formatting before placing text in the file.
        line = re.sub(r"\*\*(.*?)\*\*", r"\1", line)
        line = re.sub(r"\*(.*?)\*", r"\1", line)
        line = line.replace("`", "")

        if line.startswith("#"):
            heading = line.lstrip("#").strip()
            if first_content_line:
                story.append(Paragraph(escape(heading), title_style))
                story.append(HRFlowable(
                    width="100%",
                    thickness=0.8,
                    color=colors.HexColor("#9AAFC5"),
                    spaceAfter=7
                ))
                first_content_line = False
            else:
                story.append(Paragraph(escape(heading.upper()), heading_style))
            continue

        if first_content_line:
            story.append(Paragraph(escape(line), title_style))
            story.append(Spacer(1, 5))
            first_content_line = False
            continue

        if line.startswith(("- ", "* ", "• ")):
            bullet_text = line[2:].strip()
            story.append(Paragraph("&#8226; " + escape(bullet_text), bullet_style))
        else:
            story.append(Paragraph(escape(line), body_style))

    if not story:
        story.append(Paragraph("Resume content is empty.", body_style))

    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=18 * mm,
        leftMargin=18 * mm,
        topMargin=16 * mm,
        bottomMargin=16 * mm,
        title="Improved Resume",
        author="AI Resume Analyzer",
    )
    document.build(story)
    buffer.seek(0)
    return buffer.getvalue()


def create_resume_docx(resume_content):
    """Create an editable Word document from the AI-generated resume text."""
    document = WordDocument()
    section = document.sections[0]
    section.top_margin = Inches(0.65)
    section.bottom_margin = Inches(0.65)
    section.left_margin = Inches(0.75)
    section.right_margin = Inches(0.75)

    normal_style = document.styles["Normal"]
    normal_style.font.name = "Arial"
    normal_style.font.size = Pt(10)

    first_content_line = True

    for raw_line in resume_content.splitlines():
        line = raw_line.strip()

        if not line:
            continue

        line = re.sub(r"\*\*(.*?)\*\*", r"\1", line)
        line = re.sub(r"\*(.*?)\*", r"\1", line)
        line = line.replace("`", "")

        if line.startswith("#"):
            heading = line.lstrip("#").strip()
            if first_content_line:
                paragraph = document.add_paragraph()
                paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
                run = paragraph.add_run(heading)
                run.bold = True
                run.font.size = Pt(17)
                run.font.color.rgb = RGBColor(23, 54, 93)
                first_content_line = False
            else:
                paragraph = document.add_heading(heading, level=2)
                for run in paragraph.runs:
                    run.font.color.rgb = RGBColor(23, 54, 93)
            continue

        if first_content_line:
            paragraph = document.add_paragraph()
            paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
            run = paragraph.add_run(line)
            run.bold = True
            run.font.size = Pt(17)
            run.font.color.rgb = RGBColor(23, 54, 93)
            first_content_line = False
            continue

        if line.startswith(("- ", "* ", "• ")):
            document.add_paragraph(line[2:].strip(), style="List Bullet")
        else:
            document.add_paragraph(line)

    buffer = BytesIO()
    document.save(buffer)
    buffer.seek(0)
    return buffer.getvalue()



# ==================================
# PAGE CONFIGURATION
# ==================================

st.set_page_config(
    page_title="AI Resume Analyzer",
    page_icon="📄",
    layout="wide"
)


# ==================================
# HEADER
# ==================================

st.title("🤖 AI Resume Analyzer")

st.write(
    "Analyze resumes, match candidates with jobs, "
    "and get AI-powered resume improvement suggestions."
)

st.sidebar.title("Navigation")

mode = st.sidebar.radio(
    "Choose Mode",
    ["Candidate Mode", "Recruiter Mode"]
)


# ==================================
# CANDIDATE MODE
# ==================================

if mode == "Candidate Mode":

    st.header("📄 Candidate Resume Upload")

    uploaded_file = st.file_uploader(
        "Upload your resume",
        type=["pdf", "docx"],
        key="candidate_resume"
    )

    if uploaded_file:

        st.success("Resume uploaded successfully!")

        if st.button("📄 Extract Resume Text"):

            try:

                resume_text = extract_resume_text(uploaded_file)

                if resume_text.strip():

                    st.session_state["candidate_text"] = resume_text
                    st.session_state["candidate_analysis"] = None
                    st.session_state["ai_review"] = None
                    st.session_state["improved_resume"] = None

                    st.success("Resume extracted successfully!")

                else:

                    st.error("No text found in this resume.")

            except Exception as e:

                st.error(f"Error: {e}")

    resume_text = st.session_state.get("candidate_text", "")

    if resume_text:

        with st.expander("📋 View Extracted Resume"):

            st.text_area(
                "Resume Content",
                resume_text,
                height=250
            )

        st.divider()

        # ==================================
        # RULE-BASED RESUME ANALYSIS
        # ==================================

        st.header("🤖 Resume Analysis")

        if st.button("🚀 Analyze My Resume"):

            st.session_state["candidate_analysis"] = (
                analyze_resume(resume_text)
            )

        result = st.session_state.get("candidate_analysis")

        if result:

            col1, col2 = st.columns(2)

            with col1:

                st.metric(
                    "ATS-style Score",
                    f"{result['ats_score']} / 100"
                )

            with col2:

                st.metric(
                    "Experience",
                    f"{result['experience']} years"
                )

            st.progress(result["ats_score"] / 100)

            st.subheader("💻 Skills Detected")

            st.write(
                ", ".join(result["skills"])
                or "No skills detected."
            )

            st.subheader("🎓 Education")

            st.write(
                ", ".join(result["education"])
                or "Not detected."
            )

            st.info(
                "This is a rule-based estimate, "
                "not an official ATS score."
            )

        st.divider()

        # ==================================
        # JOB DESCRIPTION MATCHING
        # ==================================

        st.header("🎯 Job Description Matching")

        job_description = st.text_area(
            "Paste Job Description",
            height=200,
            key="candidate_job"
        )

        if st.button("🔍 Match Resume With Job"):

            if not job_description.strip():

                st.warning("Please enter a job description.")

            else:

                match_result = match_resume_to_job(
                    resume_text,
                    job_description
                )

                percentage = match_result["match_percentage"]

                st.metric("Job Match", f"{percentage}%")

                st.progress(percentage / 100)

                st.subheader("✅ Matched Skills")

                st.write(
                    ", ".join(match_result["matched_skills"])
                    or "No matching skills found."
                )

                st.subheader("❌ Missing Skills")

                st.write(
                    ", ".join(match_result["missing_skills"])
                    or "No missing skills detected."
                )

                st.subheader("💡 Suggestions")

                for suggestion in match_result["suggestions"]:

                    st.write("• " + suggestion)

                st.caption(
                    "This percentage measures keyword overlap."
                )

        st.divider()

        # ==================================
        # AI-POWERED RESUME REVIEW
        # ==================================

        st.header("🧠 AI-Powered Resume Review")

        st.write(
            "Let Gemma 3 review your resume and provide "
            "professional improvement suggestions."
        )

        st.caption(
            "Powered by Gemma 3 (4B), running locally through Ollama."
        )

        if st.button("✨ Generate AI Resume Review"):

            prompt = f"""
You are an experienced professional resume reviewer.

Review the following resume carefully.

IMPORTANT RULES:
- Use only information present in the resume.
- Do not invent skills, qualifications, experience, or achievements.
- Do not assume missing information.
- Be constructive, professional, and easy to understand.
- Do not make hiring or rejection decisions.
- If something is missing, clearly say it was not found.

RESUME:

{resume_text[:7000]}

JOB DESCRIPTION:

{job_description[:2500] if job_description.strip() else "No job description provided."}

Prepare your review using these sections:

## 1. Professional Resume Summary

## 2. Key Strengths

## 3. Weaknesses and Areas to Improve

## 4. Skills Analysis

## 5. Improvement Recommendations

## 6. Resume Bullet Point Improvements

Provide up to three examples using only existing information.
Do not invent achievements or numerical results.

Keep the feedback specific to the supplied resume.
"""

            with st.spinner(
                "Gemma 3 is reviewing your resume. Please wait..."
            ):

                ai_response = ask_ai(prompt)

                if ai_response.startswith("ERROR:"):

                    st.error(ai_response)

                elif ai_response.strip():

                    st.session_state["ai_review"] = ai_response

                    st.success("AI resume review completed!")

                else:

                    st.error("The AI returned an empty response.")

        ai_review = st.session_state.get("ai_review")

        if ai_review:

            st.subheader("📋 Your AI Resume Review")

            st.markdown(ai_review)

        st.caption(
            "AI feedback is advisory. Verify every suggestion "
            "and keep your resume truthful."
        )

        st.divider()

        # ==================================
        # NEW: AI RESUME IMPROVEMENT GENERATOR
        # ==================================

        st.header("🚀 AI Resume Improvement Generator")

        st.write(
            "Generate a professionally improved, "
            "ATS-friendly version of your resume using AI."
        )

        st.info(
            "The AI will use your original resume and "
            "job description to improve the wording and structure."
        )

        if st.button("✨ Generate Improved Resume"):

            improvement_prompt = f"""
You are a professional resume writer.

Create an improved, professional, ATS-friendly resume
using ONLY information in the original resume.

IMPORTANT RULES:

- Never invent experience, skills, education or projects.
- Never invent company names or dates.
- Never invent numerical achievements.
- Preserve the candidate's actual information.
- Improve grammar and professional wording.
- Use relevant job keywords only when supported
  by the original resume.
- Do not add skills simply because the job description asks for them.
- Keep the resume concise and professional.
- If information is missing, do not make it up.
- Do not add explanations outside the resume.

ORIGINAL RESUME:

{resume_text[:7000]}

JOB DESCRIPTION:

{job_description[:2500] if job_description.strip() else "Not provided."}

Create the improved resume using these sections:

# PROFESSIONAL SUMMARY

# TECHNICAL SKILLS

# WORK EXPERIENCE

# PROJECTS

# EDUCATION

# CERTIFICATIONS

Include only sections supported by the original resume.
Preserve all available factual information.

Return only the improved resume.
"""

            with st.spinner(
                "Gemma 3 is generating your improved resume. Please wait..."
            ):

                improved_resume = ask_ai(improvement_prompt)

                if improved_resume.startswith("ERROR:"):

                    st.error(improved_resume)

                elif improved_resume.strip():

                    st.session_state["improved_resume"] = improved_resume

                    st.success(
                        "Improved resume generated successfully!"
                    )

                else:

                    st.error("AI returned an empty response.")

        improved_resume = st.session_state.get("improved_resume")

        if improved_resume:

            st.subheader("📄 Your Improved Resume")

            st.markdown(improved_resume)

            st.download_button(
                label="📥 Download Improved Resume (TXT)",
                data=improved_resume,
                file_name="improved_resume.txt",
                mime="text/plain",
                key="download_improved_txt"
            )

            try:
                pdf_data = create_resume_pdf(improved_resume)
                docx_data = create_resume_docx(improved_resume)

                download_col1, download_col2 = st.columns(2)

                with download_col1:
                    st.download_button(
                        label="📄 Download Improved Resume (PDF)",
                        data=pdf_data,
                        file_name="improved_resume.pdf",
                        mime="application/pdf",
                        key="download_improved_pdf"
                    )

                with download_col2:
                    st.download_button(
                        label="📝 Download Improved Resume (Word)",
                        data=docx_data,
                        file_name="improved_resume.docx",
                        mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                        key="download_improved_docx"
                    )

            except Exception as e:
                st.error(f"Could not create PDF or Word file: {e}")

            st.caption(
                "Verify all personal details, dates, qualifications "
                "and achievements before using this resume."
            )

    else:

        st.info("Upload and extract your resume to get started.")


# ==================================
# RECRUITER MODE
# ==================================

elif mode == "Recruiter Mode":

    st.header("🏢 Recruiter Analytics Dashboard")

    st.write(
        "Compare candidates and analyze recruitment results."
    )

    st.divider()

    job_description = st.text_area(
        "📋 Enter Job Description",
        height=180,
        key="recruiter_job",
        placeholder="Paste the job description here..."
    )

    uploaded_files = st.file_uploader(
        "📂 Upload Multiple Candidate Resumes",
        type=["pdf", "docx"],
        accept_multiple_files=True,
        key="recruiter_resumes"
    )

    if uploaded_files:

        st.success(
            f"{len(uploaded_files)} resume(s) uploaded successfully!"
        )

    if st.button("🚀 Analyze All Candidates"):

        if not job_description.strip():

            st.warning("Please enter a job description.")

        elif not uploaded_files:

            st.warning("Please upload candidate resumes.")

        else:

            results = []
            errors = []

            with st.spinner("Analyzing candidates..."):

                for uploaded_file in uploaded_files:

                    try:

                        resume_text = extract_resume_text(uploaded_file)

                        if not resume_text.strip():

                            errors.append(
                                f"{uploaded_file.name}: No text found."
                            )

                            continue

                        match_result = match_resume_to_job(
                            resume_text,
                            job_description
                        )

                        resume_analysis = analyze_resume(resume_text)

                        results.append({

                            "Candidate": uploaded_file.name,

                            "Match Percentage": match_result["match_percentage"],

                            "ATS-style Score": resume_analysis["ats_score"],

                            "Experience": resume_analysis["experience"],

                            "Matched Skills": ", ".join(
                                match_result["matched_skills"]
                            ),

                            "Missing Skills": ", ".join(
                                match_result["missing_skills"]
                            ),

                            "All Skills": resume_analysis["skills"]

                        })

                    except Exception as e:

                        errors.append(
                            f"{uploaded_file.name}: {str(e)}"
                        )

            if results:

                df = pd.DataFrame(results)

                df = df.sort_values(
                    by="Match Percentage",
                    ascending=False
                ).reset_index(drop=True)

                df.insert(
                    0,
                    "Rank",
                    range(1, len(df) + 1)
                )

                st.session_state["recruiter_results"] = df

                st.success(
                    f"Successfully analyzed {len(df)} candidate(s)!"
                )

            if errors:

                st.warning(
                    "Some resumes could not be analyzed:"
                )

                for error in errors:

                    st.write("• " + error)

    # ==================================
    # RECRUITER DASHBOARD RESULTS
    # ==================================

    if "recruiter_results" in st.session_state:

        df = st.session_state["recruiter_results"]

        st.divider()

        st.header("📊 Recruitment Overview")

        total_candidates = len(df)

        average_match = df["Match Percentage"].mean()

        highest_match = df["Match Percentage"].max()

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Total Candidates",
            total_candidates
        )

        col2.metric(
            "Average Match",
            f"{average_match:.1f}%"
        )

        col3.metric(
            "Highest Match",
            f"{highest_match}%"
        )

        st.divider()

        st.subheader("🏆 Candidate Rankings")

        st.dataframe(
            df.drop(columns=["All Skills"]),
            use_container_width=True,
            hide_index=True
        )

        # ==================================
        # CANDIDATE MATCH CHART
        # ==================================

        st.subheader("📈 Candidate Match Comparison")

        ranking_chart = px.bar(
            df,
            x="Candidate",
            y="Match Percentage",
            color="Match Percentage",
            text="Match Percentage",
            title="Candidate Job Match Percentage"
        )

        ranking_chart.update_layout(
            yaxis_range=[0, 100],
            xaxis_title="Candidates",
            yaxis_title="Match Percentage"
        )

        st.plotly_chart(
            ranking_chart,
            use_container_width=True
        )

        # ==================================
        # CANDIDATE SKILLS CHART
        # ==================================

        st.subheader("💻 Candidate Skills Comparison")

        skill_data = []

        for _, row in df.iterrows():

            for skill in row["All Skills"]:

                skill_data.append({

                    "Candidate": row["Candidate"],

                    "Skill": skill

                })

        if skill_data:

            skills_df = pd.DataFrame(skill_data)

            skills_chart = px.bar(
                skills_df,
                x="Skill",
                color="Candidate",
                title="Skills Detected Across Candidates"
            )

            skills_chart.update_layout(
                xaxis_title="Skills",
                yaxis_title="Number of Candidates"
            )

            st.plotly_chart(
                skills_chart,
                use_container_width=True
            )

        else:

            st.info(
                "No skills were detected in candidate resumes."
            )

        # ==================================
        # CSV REPORT DOWNLOAD
        # ==================================

        st.subheader("📥 Download Recruitment Report")

        csv_data = df.drop(
            columns=["All Skills"]
        ).to_csv(index=False).encode("utf-8")

        st.download_button(
            "Download Candidate Report (CSV)",
            data=csv_data,
            file_name="candidate_recruitment_report.csv",
            mime="text/csv"
        )

        st.info(
            "Scores are keyword-based estimates. Rankings are "
            "decision-support aids only. Review each resume manually "
            "before making recruitment decisions."
        )
