
import re


SKILLS_LIST = [
    "python", "java", "c++", "sql",
    "django", "flask", "streamlit",
    "machine learning", "html", "css",
    "javascript", "react", "excel",
    "communication", "leadership",
    "data analysis", "pandas", "numpy",
    "tensorflow", "git", "aws",
    "power bi", "tableau", "deep learning",
    "data science", "mongodb", "docker",
    "linux", "rest api"
]


def extract_skills(text):

    text = text.lower()
    found_skills = []

    for skill in SKILLS_LIST:

        pattern = r"(?<!\w)" + re.escape(skill) + r"(?!\w)"

        if re.search(pattern, text):
            found_skills.append(skill.title())

    return found_skills


def match_resume_to_job(resume_text, job_description):

    resume_skills = extract_skills(resume_text)
    job_skills = extract_skills(job_description)

    matched_skills = [
        skill for skill in job_skills
        if skill in resume_skills
    ]

    missing_skills = [
        skill for skill in job_skills
        if skill not in resume_skills
    ]

    if job_skills:
        match_percentage = round(
            len(matched_skills) / len(job_skills) * 100
        )
    else:
        match_percentage = 0

    suggestions = []

    if missing_skills:
        suggestions.append(
            "Consider adding relevant experience or projects "
            "demonstrating: " + ", ".join(missing_skills)
        )

    if not resume_skills:
        suggestions.append(
            "Add a clear technical skills section to your resume."
        )

    if not suggestions:
        suggestions.append(
            "Your resume includes all the skills detected "
            "in this job description. Tailor your experience "
            "and projects to the role."
        )

    return {
        "match_percentage": match_percentage,
        "matched_skills": matched_skills,
        "missing_skills": missing_skills,
        "suggestions": suggestions
    }
