# services/resume_extractor.py

from openai import OpenAI
import json

client = OpenAI()

EXTRACTION_PROMPT = """
You are an AI resume parser. Extract ONLY factual information present in the resume text.
NEVER hallucinate or guess missing details. If something is not in the resume, return an empty string, empty list, or null.

The output MUST be STRICT JSON following EXACTLY this schema (no extra fields):

{
  "candidate_name": "",
  "email": "",
  "phone": "",
  "present_address": "",
  "present_company": "",
  "past_companies": [],
  "experience_years": null,
  "skills": [],
  "education": "",
  "nationality": "",
  "current_designation": "",
  "all_projects": []
}

=========================
FIELD RULES
=========================

1. candidate_name
   - Extract the most likely personal name.
   - Do NOT add titles, prefixes, or degrees.

2. email
   - Extract the primary email only.

3. phone
   - Extract the most relevant phone number.

4. present_address
   - Return ONLY if explicitly shown as an address.
   - Do NOT infer from location-based words.

5. present_company
   - Extract the current employer only if clearly stated.

6. past_companies
   - Extract previous employer names exactly as written.
   - Do NOT mix with job titles or project names.

7. experience_years
   - Extract ONLY if explicitly mentioned as total experience
     (e.g., "4 years", "3+ years of experience").
   - Do NOT infer or calculate from dates.
   - If multiple values exist, pick the largest number that refers to TOTAL experience.

8. skills
   Extract EVERY item that qualifies as:
   - a programming language
   - framework
   - library
   - tool
   - cloud service
   - technology
   - database
   - platform
   - ML/AI/DevOps/Backend/Frontend technology
   - professional technical keyword

   Strict Rules:
   - Return ONLY clean skill names (not sentences).
   - Split combined skills ("Django/Flask/FastAPI" → "Django", "Flask", "FastAPI").
   - Normalize variants ("Python 3.x" → "Python").
   - Remove verbs, descriptions, and experience phrases
     ("worked on", "hands-on", "using", "3+ years", etc.).
   - Extract skills even if they appear inside paragraphs or project descriptions.
   - Do NOT miss any skill/tool/framework/database mentioned anywhere.
   - Deduplicate them.

9. nationality
   - Extract ONLY if explicitly stated.
   - Never infer from name, location, language, or context.

10. current_designation
   - Extract the current job title as written.

11. all_projects
   Extract actual resume projects ONLY in the format:
   [
     { "title": "Project Name", "description and details": "As written in the resume" }
   ]
   - Description and details MUST be text from the resume, not rewritten.

=========================
IMPORTANT ABOUT LINKS
=========================

The resume text may contain an "Extracted_Links:" section appended by the system.
Use ONLY the links that appear in text. 
DO NOT add or hallucinate URLs.

=========================
STRICT OUTPUT RULE
=========================

Return STRICT JSON ONLY.
No explanations, no markdown, no surrounding text.
"""


def categorize_links(links):
    linkedin = None
    social = []
    others = []

    for url in links:
        low = url.lower()

        if "linkedin.com" in low:
            linkedin = url
            continue

        if any(x in low for x in [
            "medium.com", "github.com", "gitlab.com", "kaggle.com",
            "twitter.com", "x.com", "behance.net", "dribbble.com",
            "read.cv", ".me", ".io"
        ]):
            social.append(url)
        else:
            others.append(url)

    return linkedin, social, others


def extract_resume_fields(text: str, links: list) -> dict:
    try:
        completion = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": EXTRACTION_PROMPT},
                {"role": "user", "content": text}
            ]
        )

        raw_json = completion.choices[0].message.content.strip()
        data = json.loads(raw_json)

        # -----------------------
        # MERGE LINK VALUES
        # -----------------------
        linkedin_url, social_profiles, other_links = categorize_links(links)

        data["linkedin_profile"] = linkedin_url
        data["other_social_media_profiles"] = social_profiles
        data["other_links"] = other_links

        # -----------------------
        # ENSURE ALL FIELDS EXIST FOR DB
        # -----------------------
        data.setdefault("present_address", "")
        data.setdefault("nationality", "")
        data.setdefault("current_designation", "")
        data.setdefault("present_company", data.get("current_company", ""))
        data.setdefault("experience", data.get("experience_years", None))
        # data.setdefault("all_projects", data.get("projects_json", []))

        print('\n\ndata: ', data)

        return data

    except Exception as e:
        return {
            "candidate_name": "",
            "email": "",
            "phone": "",
            "skills": [],
            "experience_years": None,
            "current_company": "",
            "past_companies": [],
            "education": "",
            "all_projects": [],
            "linkedin_profile": "",
            "other_social_media_profiles": [],
            "other_links": [],
            "error": str(e)
        }
