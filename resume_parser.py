import os
from pathlib import Path
from dotenv import load_dotenv
from groq import Groq
from pydantic import BaseModel
import json
import time

load_dotenv()

my_api_key=os.getenv("GROQ_API_KEY")
if not my_api_key:
    raise ValueError("Api key not found")

client=Groq(api_key=my_api_key)
model="openai/gpt-oss-120b"

job_description = f"""
What is an AI Engineer?
An AI Engineer is a tech professional skilled in programming, machine learning, and data science. They apply their expertise to develop algorithms that enable machines to perform tasks that typically require human intelligence. These tasks can range from speech recognition and image processing to decision-making processes within business applications.

What does an AI Engineer do?
AI Engineers are involved in the end-to-end development and deployment of machine learning models. They translate complex data into AI-driven solutions that can perform autonomously in real-time environments. This role includes writing code, deploying models to production, and continuously monitoring and updating them as needed.

Key responsibilities:
Design and develop AI models and algorithms from scratch.
Implement AI solutions that integrate with existing business systems to enhance functionality and user interaction.
Manage the data flow and infrastructure for effective AI deployment.
Collaborate across teams to align AI initiatives with organizational goals.

Job brief
We are seeking an AI Engineer to join our dynamic team and contribute to the development and enhancement of our AI-driven platforms. The ideal candidate will possess deep technical expertise in machine learning and artificial intelligence, with a proven track record of developing scalable AI solutions.

Your role will involve everything from data analysis and model building to integration and deployment, ensuring our AI initiatives drive substantial business impact.

Responsibilities
Develop machine learning models and AI solutions
Test, deploy, and maintain AI systems
Collaborate with data scientists and other engineers to integrate AI into broader system architectures
Stay current with AI trends and suggest improvements to existing systems and workflows
Requirements and skills
Degree in Computer Science, Engineering, or related field
Experience with machine learning, deep learning, NLP, and computer vision
Proficiency in Python, Java, and R
Strong knowledge of AI frameworks such as TensorFlow or PyTorch
Excellent problem-solving skills and ability to work in a team environment
"""

class JobD(BaseModel):
    role : list[str]
    required_skills : list[str]
    preferred_skills : list[str]
    minimum_experience : float | None
    educational_requirements : list[str]
    responsibilities : list[str]

JobD_schema=JobD.model_json_schema()

system_prompt=f"""
    You are an expert HR assistant. Your job is to analyze job descriptions and extract structured information from them. Return ONLY valid JSON matching this schema {JobD_schema}
    
    IMPORTANT:
    DO NOT return the schema itself.
    DO NOT return fields like "properties", "title" or "type".
    Fill the schema with actual information extracted from the job description.
    If minimumexperience is not mentioned, return null.
    If information for a list is missing, return an empty list.
    DO NOT INVENT information.
"""
user_prompt = f"""
Analyze the following job description {job_description}
"""

message_system = {
    "role" : "system",
    "content" : system_prompt
}
message_user = {
    "role" : "user",
    "content" : user_prompt
}
response_format = {
    "type" : "json_object"
}

messages=[message_system, message_user]
response=client.chat.completions.create(model=model, messages=messages, response_format=response_format)
answer=response.choices[0].message.content

job_data = json.loads(answer)
job = JobD(**job_data)

###################################################################################################################################################

class MatchResult(BaseModel):
    score : float
    details : dict

class Experience(BaseModel):
    company : str | None = None
    role : str | None = None
    duration : str | None = None
    description : str | None = None
    skills_used : list[str] = []

class Resume(BaseModel):
    name : str | None = None
    email : str | None = None
    phone : str | None = None
    total_experience_years : float | None = None
    skills : list[str] = []
    experience : list[Experience] = []
    education : list[str] = []
    projects : list[str] = []
    certifications : list[str] = []

resume_schema = Resume.model_json_schema()

def final_score(job, parsed_resume):
    match_schema = MatchResult.model_json_schema()
    prompt = f"""
        You are an HR recruiter, compare the candidate's resume with the job description.
        Job description: {job.model_dump_json(indent=2)}
        Candidate resume : {parsed_resume.model_dump_json(indent=2)}
        Return JSON matching this schema : {match_schema}
        Give me:
        1. Candidate name
        2. Matching skills
        3. Missing important skills
        4. Whether experience requirement is met
        5. Overall match percentage from 0 to 100
        6. A short final verdict
        Keep the response concise and easy to read.
    """
    message = {
        "role" : "user",
        "content" : prompt
    }
    messages=[message]
    response=client.chat.completions.create(model=model,messages=messages,response_format=response_format)
    data = json.loads(response.choices[0].message.content)
    return MatchResult(**data)

def parse_resume(resume_text):
    system_prompt=f"""
        You are an expert resume parser. Extract information from the resume based on its meaning, not only based on exact section headings. Different resumes may use different headings. For example: Experience, Professional experience, work history, employment, internship, these may all contain relevent  experience.
        Skills may also appear in the skills section, work experience, internships or projects.
        Return ONLY valid JSON matching this schema {resume_schema}
        Important rules:
        1. DO NOT invent information.
        2. If a value is not available, return null.
        3. If a list has no information, return an empty list.
        4. Include internships inside experiences.
        5. Extract skills mentioned across the entire resume.
    """ 
    message_system={
        "role" : "system",
        "content" : system_prompt
    }

    user_prompt=f"""
        Parse the following resume {resume_text}
    """

    message_user={
        "role" : "user",
        "content" : user_prompt
    }

    response_format={
        "type" : "json_object"
    }

    messages = [message_system, message_user]

    response = client.chat.completions.create(
        model=model,
        messages=messages,
        temperature=0,
        response_format=response_format
    )

    answer=response.choices[0].message.content
    data=json.loads(answer)
    resume=Resume(**data)
    return resume

#############################################################################################################################################

from pypdf import PdfReader
from docx import Document 

def read_pdf(file_path):
    reader=PdfReader(file_path)
    text=""
    for page in reader.pages:
        page_text=page.extract_text()
        if page_text:
            text += page_text + "\n"
    return text

def read_docx(file_path):
    document=Document(file_path)
    text=""
    for paragraph in document.paragraphs:
        if paragraph.text.strip():
            text += paragraph.text + "\n"

    for table in document.tables:
        for row in table.rows:
            for cell in table.cells:
                if cell.text.strip():
                    text += cell.text + "\n"
    return text

def read_resume(file_path):
    if file_path.suffix.lower()==".pdf":
        return read_pdf(file_path)
    elif file_path.suffix.lower()==".docx":
        return read_docx(file_path)
    else:
        return None

##########################################################################################################################################

resume_folder = Path("Resumes")
all_results=[]

for file_path in resume_folder.iterdir():
    if file_path.suffix.lower() not in [".pdf", ".docx"]:
        continue
    print("\nProcessing:", file_path.name)
    resume_text = read_resume(file_path)

    parsed_resume = parse_resume(resume_text)
    time.sleep(5)

    result = final_score(job, parsed_resume)
    time.sleep(5)

    print("Score: ", result.score)
    all_results.append(
        {
            "name" : parsed_resume.name,
            "score" : result.score,
            "details" : result.details
        }
    )

all_results.sort(
    key=lambda candidate: candidate["score"],
    reverse=True
)

print(all_results)