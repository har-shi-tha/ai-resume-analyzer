import os
import json
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))


def clean_json_response(content: str) -> str:
    content = content.strip()

    if content.startswith("```json"):
        content = content[len("```json"):].strip()
    elif content.startswith("```"):
        content = content[len("```"):].strip()

    if content.endswith("```"):
        content = content[:-3].strip()

    return content


def analyze_resume(resume_text: str, job_description: str) -> dict:
    prompt = f"""
You are an expert AI hiring assistant.

Analyze the candidate's resume against the job description.

Return only valid JSON.
Do not wrap the response in markdown.
Do not use code fences.

Use this exact structure:
{{
  "match_score": <number from 0 to 100>,
  "strong_matches": [<list of strengths>],
  "missing_skills": [<list of missing or weak areas>],
  "resume_improvements": [<specific bullet-level suggestions>],
  "interview_questions": [<likely interview questions>]
}}

Resume:
\"\"\"
{resume_text}
\"\"\"

Job Description:
\"\"\"
{job_description}
\"\"\"
"""

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {
                "role": "system",
                "content": "You are a strict ATS and hiring evaluator. Return raw JSON only."
            },
            {"role": "user", "content": prompt},
        ],
        temperature=0.2,
    )

    content = response.choices[0].message.content
    cleaned_content = clean_json_response(content)

    try:
        return json.loads(cleaned_content)
    except json.JSONDecodeError:
        return {
            "match_score": "N/A",
            "strong_matches": [],
            "missing_skills": [],
            "resume_improvements": ["Model did not return valid JSON."],
            "interview_questions": [],
            "raw_output": content,
        }