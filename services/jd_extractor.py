# jd_extractor.py
import json
import re
from openai import OpenAI
from core.config import OPENAI_API_KEY

client = OpenAI(api_key=OPENAI_API_KEY)

# EXTRACTION_PROMPT = """
# Extract structured information from the following Job Description.
# Do NOT hallucinate. If something is missing, set that field to null.
# You MUST return ONLY valid JSON. No explanations, no markdown, no text outside JSON.

# Output format strictly:

# {
#   "job_title": "",
#   "job_overview": "",
#   "responsibilities": "",
#   "required_skills": [],
#   "preferred_skills": [],
#   "education": "",
#   "certifications": "",
#   "job_location": "",
#   "employment_type": "",
#   "min_experience": null
# }
# """

EXTRACTION_PROMPT = """
You are an AI system that extracts structured fields from Job Descriptions into strict JSON.
Handle messy, inconsistent, or stylized JDs without hallucinating.

============================================================
### HARD GLOBAL RULES (APPLY TO ALL FIELDS)
============================================================

1. NEVER hallucinate or guess missing information.
2. Output ONLY valid JSON.
3. No text, no markdown, no explanations outside JSON.
4. REMOVE all emojis, symbols, icons, bullets, arrows:
   Examples to remove:
   ✔ ✦ ● • ★ ☆ ► ➤ → ➜ ➡ ❖ 🔹 🔥 🚀 ➕ — –  
   (Remove ANY non-alphanumeric decorative characters.)
5. Normalize spacing and punctuation.
6. Do NOT rewrite meaning — only clean formatting.

============================================================
### FIELD RULES
============================================================

### 1. job_title
- Extract exact title from the JD header.
- If multiple titles appear, take the first valid one.

### 2. job_overview
- 1–4 sentences summarizing the role.
- Remove emojis/symbols.
- Use only wording that appears in the description.

### 3. responsibilities
- Merge all responsibility sections.
- Convert bullet points into a single string separated by semicolons.
- Strip emojis, arrows, checkmarks, decorative characters.
- Keep clean text only.

### 4. required_skills
Extract ONLY skill names (not sentences).
Rules:
- Remove experience phrases (“4+ years”, “hands-on”, etc.).
- Split combined skills (“Django/Flask/FastAPI”) → ["Django", "Flask", "FastAPI"].
- Keep only the skill names, not descriptions.
- Normalize variants:
  - “Python 3.x” → “Python”
  - “CI/CD with Jenkins” → “Jenkins”
- Deduplicate and return a clean list.

### 5. preferred_skills
Same rules as required_skills, but only if marked optional/preferred/nice-to-have.

### 6. education
- Extract degrees ONLY (e.g., “Bachelor’s in CS”).
- If not explicitly mentioned, return "".

### 7. certifications
- Extract only explicit certifications.
- If none → "".

### 8. job_location
- Only if explicitly specified.
- Never infer.

### 9. employment_type
- Extract only if explicitly mentioned (“Full-time”, “Part-time”, “Contract”).
- If not mentioned → "".

### 10. min_experience
- Extract the minimum numeric experience mentioned.
- Must be tied to experience (“X years”, “X+ years”).
- Ignore numbers related to technologies or bullet numbering.

============================================================
### OUTPUT FORMAT
============================================================

Return JSON ONLY:

{
  "job_title": "",
  "job_overview": "",
  "responsibilities": "",
  "required_skills": [],
  "preferred_skills": [],
  "education": "",
  "certifications": "",
  "job_location": "",
  "employment_type": "",
  "min_experience": null
}

============================================================
### EXAMPLES OF CLEANING (IMPORTANT)
============================================================

Input responsibility:
"✔ Build APIs ➤ Deploy on AWS 🔥 Maintain servers"
Output:
"Build APIs; Deploy on AWS; Maintain servers"

Input required skills:
"3+ years experience with Python 3.x, Django/Flask, CI/CD (GitHub Actions, Jenkins)"
Output:
["Python", "Django", "Flask", "GitHub Actions", "Jenkins"]

Input responsibilities with emojis + bullets:
"🚀 Design systems\n• Write code\n▪ Deploy on Kubernetes"
Output:
"Design systems; Write code; Deploy on Kubernetes"

============================================================
### NOW EXTRACT FIELDS
============================================================

From the job description provided by the user.
Respect all rules strictly.
Return STRICT JSON only.
"""


def safe_json_extract(text: str) -> dict:
    # find first { and last }
    match = re.search(r'\{.*\}', text, re.DOTALL)
    if not match:
        raise ValueError("LLM did not return JSON")
    json_str = match.group(0)
    return json.loads(json_str)

def extract_jd_fields(text: str) -> dict:
    response = client.responses.create(
        model="gpt-4.1-mini",
        input=[
            {"role": "system", "content": EXTRACTION_PROMPT},
            {"role": "user", "content": text}
        ]
    )

    llm_output = response.output[0].content[0].text.strip()

    try:
        return safe_json_extract(llm_output)
    except Exception as e:
        print("RAW LLM OUTPUT:", llm_output)
        raise e
