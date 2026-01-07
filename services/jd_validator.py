# jd_validator.py
import json
from openai import OpenAI
from core.config import OPENAI_API_KEY

client = OpenAI(api_key=OPENAI_API_KEY)

VALIDATION_PROMPT = """
You are an expert HR Analyst. Your task is to determine whether the provided text is a valid Job Description (JD).

Follow these strict rules:

1. A VALID JOB DESCRIPTION must clearly contain at least TWO of the following:
   - Job Title
   - Responsibilities or Duties
   - Required Skills or Qualifications
   - Preferred Skills
   - Experience requirements
   - Education requirements
   - Company overview or role summary

2. Mark the text as INVALID if it resembles ANY of the following:
   - A Resume or CV  
     (contains candidate names, personal project lists, education history, contact info, etc.)
   - A Cover Letter  
     (“I am applying…”, “I believe…”, narrative writing, first-person statements)
   - A Company Policy, HR memo, internal guidelines, compliance document
   - An Offer Letter or contract  
     (salary terms, joining dates, employment clauses)
   - A generic email, blog article, story, essay, or any unrelated document
   - Extremely short (< 30 words), corrupted, or unreadable text

3. No hallucinations.  
   - Do NOT assume missing fields.  
   - Identify only what is strictly present in the text.

4. Additional scoring:
   - quality_score should be in the range **0–10**.
   - A higher score means the JD is more complete, structured, and detailed.
   - missing_sections should list which key sections were NOT found (based strictly on the list in Rule #1).

Return your evaluation in STRICT JSON format only:

{
  "is_valid": true/false,
  "invalid_reason": "Short explanation if invalid, otherwise an empty string",
  "missing_sections": ["list missing sections here"],
  "quality_score": 0
}

"""

def validate_jd(jd_text: str) -> dict:
    response = client.responses.create(
        model="gpt-4.1-mini",
        input=[
            {"role": "system", "content": VALIDATION_PROMPT},
            {"role": "user", "content": jd_text}
        ]
    )

    json_str = response.output[0].content[0].text
    return json.loads(json_str)
