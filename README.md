# 🤖 AI Resume Analyzer

An AI-powered Resume Analyzer built using Python and Streamlit. This application helps candidates analyze their resumes, estimate ATS-style scores, match resumes with job descriptions, and generate AI-powered resume improvement suggestions.

It also provides recruiters with tools to analyze and compare multiple candidates.

## ✨ Features

### 👤 Candidate Mode
- Upload resumes in PDF and DOCX formats.
- Extract resume text automatically.
- Analyze skills, experience, and education.
- Generate a rule-based ATS-style score.
- Match resumes with job descriptions.
- Identify matching and missing skills.
- Get AI-powered resume reviews.
- Generate improved, ATS-friendly resumes.
- Download improved resumes in TXT, PDF, and DOCX formats.

### 🏢 Recruiter Mode
- Upload multiple candidate resumes.
- Analyze candidate profiles.
- Rank candidates based on resume scores.
- Compare candidates.
- View dashboard charts.
- Export candidate analysis to CSV.

## 🛠️ Technologies Used

- Python
- Streamlit
- Ollama
- Gemma 3 (4B)
- Pandas
- Plotly
- PyMuPDF
- python-docx
- ReportLab

## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd AI-Resume-Analyzer
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

### 3. Activate the virtual environment

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Install Ollama

Download Ollama from:

https://ollama.com/

Pull the Gemma 3 model:

```bash
ollama pull gemma3:4b
```

Make sure Ollama is running locally.

### 6. Run the application

```bash
python -m streamlit run app.py
```

Open the local URL displayed in your terminal, usually:

http://localhost:8501

## 📊 ATS Score Disclaimer

The ATS-style score is a rule-based estimate for demonstration purposes. It is not an official score from any Applicant Tracking System.

AI-generated resume suggestions should always be reviewed for accuracy. Never include skills, qualifications, experience, or achievements that you do not actually have.

## 🔒 Privacy

AI features use a locally running Ollama instance. Resume documents should be handled responsibly, and users should avoid uploading confidential information to public repositories.

## 🚀 Future Improvements

- More advanced resume parsing.
- Improved job matching algorithms.
- Additional AI models.
- Enhanced recruiter analytics.
- Better resume templates.

## 👨‍💻 Author

Developed as a Python and AI project to demonstrate resume analysis, job matching, and AI-powered recruitment assistance.