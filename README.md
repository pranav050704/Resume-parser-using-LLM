# AI-Powered Resume Parser & Candidate Ranking System

An LLM-powered resume screening system that automatically extracts candidate information, analyzes resumes against job descriptions, calculates compatibility scores, and ranks candidates based on their suitability for a job role.

## Features

- **Job Description Analysis:** Extracts job roles, required skills, preferred skills, experience requirements, educational qualifications, and responsibilities using an LLM.
- **Resume Parsing:** Extracts structured candidate information, including personal details, skills, work experience, education, projects, and certifications.
- **Multiple Format Support:** Reads resumes in PDF and DOCX formats.
- **AI-Based Matching:** Compares candidate profiles with job requirements using an LLM.
- **Candidate Evaluation:** Identifies matching skills, missing skills, experience suitability, and provides an overall match percentage.
- **Candidate Ranking:** Automatically ranks all processed candidates in descending order of their matching scores.

## Tech Stack

- **Language:** Python
- **LLM Provider:** Groq API
- **Model:** `openai/gpt-oss-120b`
- **Data Validation:** Pydantic
- **PDF Processing:** pypdf
- **DOCX Processing:** python-docx
- **Environment Management:** uv
- **Environment Variables:** python-dotenv


## How It Works

1. **Job Description Processing:** The LLM analyzes the job description and extracts structured requirements using Pydantic schemas.
2. **Resume Extraction:** The system reads PDF/DOCX files and extracts their text.
3. **Information Parsing:** The LLM converts unstructured resume content into structured candidate profiles.
4. **Candidate Matching:** Each candidate profile is compared against the extracted job requirements.
5. **Scoring & Ranking:** Candidates receive an overall matching score, and the system ranks them from highest to lowest.

## Future Improvements

- Support for additional resume formats.
- Web-based interface for recruiters.
- Export candidate rankings to CSV/Excel.
- Batch processing and improved API efficiency.
- More detailed candidate evaluation and explainability.

## Author

**Pranav Makwana**

M.Tech in Artificial Intelligence | IIT Roorkee