
import re

def analyze_resume(resume_text):

    text = resume_text.lower()

    # Technical skills
    skills_list = [
        "python", "java", "c++", "sql",
        "django", "flask", "streamlit",
        "machine learning", "html", "css",
        "javascript", "react", "excel",
        "communication", "leadership"
    ]

    found_skills = []

    for skill in skills_list:
        if skill in text:
            found_skills.append(skill.title())

    # Experience detection
    experience = re.findall(
        r'(\d+)\s*(?:years|year|yrs|yr)',
        text
    )

    if experience:
        total_experience = max(map(int, experience))
    else:
        total_experience = 0

    # Education detection
    education_keywords = [
        "b.tech", "bachelor", "master",
        "m.tech", "mba", "bca", "mca",
        "degree", "computer science"
    ]

    education = [
        item.title()
        for item in education_keywords
        if item in text
    ]

    # ATS score (basic keyword-based estimate)
    score = 0

    if len(found_skills) >= 5:
        score += 40
    else:
        score += len(found_skills) * 8

    if total_experience > 0:
        score += 20

    if education:
        score += 20

    if len(text.split()) > 100:
        score += 20

    score = min(score, 100)

    return {
        "skills": found_skills,
        "experience": total_experience,
        "education": education,
        "ats_score": score
    }
