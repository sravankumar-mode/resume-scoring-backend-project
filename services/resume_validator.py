# services/resume_validator.py

from openai import OpenAI

client = OpenAI()

VALIDATION_PROMPT = """
You are an AI Resume Validator. Your task is to determine whether the provided text is a valid resume.

Follow these strict rules:

1. A text is considered a VALID RESUME only if it clearly contains the following:
   - Skills section (technical or soft skills)
   - Contact information (email or phone number)
   - Projects, accomplishments, or certifications

2. Mark the text as INVALID if it resembles ANY of the following:
   - A Job Description (JD) or job posting  
     (contains responsibilities, role expectations, company benefits, hiring language, “we are looking for…”, etc.)
   - A Cover Letter  
     (first-person tone, narrative writing, “I am writing to apply…”, “I believe…”, etc.)
   - Company policies or internal documentation  
     (HR policies, rules, compliance guidelines, code of conduct, agreements)
   - Offer letters or contracts  
     (salary, terms, employment clauses)
   - Unrelated documents  
     (poems, essays, articles, news, stories, or any non-resume content)

3. If the text is blank, extremely short (< 30 words), corrupted, or unreadable → mark INVALID.

4. DO NOT hallucinate or assume missing sections. Only use visible content from the provided text.

Return your decision in STRICT JSON format only (no extra text):

{
  "is_valid": true/false,
  "reason": "Short explanation of why it is valid or invalid"
}

"""

def validate_resume(text: str) -> dict:
    if not text or len(text.strip()) < 20:
        return {
            "is_valid": False,
            "reason": "Text extracted is too short. Possibly a blank or corrupted resume."
        }

    try:
        completion = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": VALIDATION_PROMPT},
                {"role": "user", "content": text}
            ]
        )

        result = completion.choices[0].message.content.strip()

        import json
        return json.loads(result)

    except Exception as e:
        return {
            "is_valid": False,
            "reason": f"Validator failed: {str(e)}"
        }
