import os
import requests
import json
from models.schemas import ResumeAnalysisResponse

OPENROUTER_API_KEY = os.environ.get("OPENROUTER_API_KEY")
OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"

def analyze_resume_with_llm(resume_text: str, job_description: str) -> ResumeAnalysisResponse:
    if not OPENROUTER_API_KEY:
        raise ValueError("OPENROUTER_API_KEY environment variable not set. Please set it before running the application.")
    
    prompt = f"""
    You are an expert ATS (Applicant Tracking System) and technical recruiter.
    Analyze the following candidate's resume against the provided job description.
    
    Job Description:
    {job_description}
    
    Resume (Includes full text and RAG-retrieved highlights):
    {resume_text}
    
    Provide your analysis in JSON format exactly matching this schema:
    {{
      "ats_score": (int from 0 to 100),
      "matching_skills": ["skill1", "skill2"],
      "missing_skills": ["skill3", "skill4"],
      "skill_gaps": [
        {{"skill": "skill3", "importance": "High/Medium/Low", "reason": "why it is important for the role"}}
      ],
      "improvement_suggestions": ["suggestion1", "suggestion2"]
    }}
    
    Return ONLY valid JSON. Do not use markdown formatting like ```json in the output, just the raw JSON string.
    """
    
    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "HTTP-Referer": "http://localhost:8000",
        "X-Title": "AI Resume Analyzer",
        "Content-Type": "application/json"
    }
    
    data = {
        "model": "google/gemini-2.5-flash", # You can change this to any OpenRouter model like openai/gpt-4o
        "messages": [{"role": "user", "content": prompt}],
    }
    
    response = requests.post(OPENROUTER_URL, headers=headers, json=data)
    response.raise_for_status()
    
    result_json = response.json()
    content = result_json['choices'][0]['message']['content']
    
    # Strip markdown if the LLM still returns it
    content = content.strip()
    if content.startswith("```json"):
        content = content[7:]
    if content.endswith("```"):
        content = content[:-3]
    content = content.strip()
        
    try:
        parsed_data = json.loads(content)
        return ResumeAnalysisResponse(**parsed_data)
    except Exception as e:
        print(f"Error parsing LLM response: {content}")
        raise ValueError(f"Failed to parse LLM response into JSON: {str(e)}")
