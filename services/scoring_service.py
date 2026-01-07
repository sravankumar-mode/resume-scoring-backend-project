# services/scoring_service.py

import numpy as np
import json

# from azure.identity import AzureKeyCredential
from azure.core.credentials import AzureKeyCredential
from openai import AzureOpenAI

# -----------------------------
# Azure OpenAI Client
# -----------------------------
AZURE_OAI_ENDPOINT = "https://abc-project-resource.cognitiveservices.azure.com/"
AZURE_OAI_API_KEY = "abcd"   # <-- replace with your real key
AZURE_OAI_DEPLOY_EMBED = "text-embedding-3-large"
AZURE_OAI_DEPLOY_LLM = "gpt-4.1"   # or "gpt-4o" if deployed

client = AzureOpenAI(
    api_version="2024-12-01-preview",
    azure_endpoint=AZURE_OAI_ENDPOINT,
    api_key=AZURE_OAI_API_KEY,
)


# -----------------------------
# Helper: Azure Embeddings
# -----------------------------
def embed(text: str):
    """
    Embeds text using Azure OpenAI 'text-embedding-3-large'.
    Returns 3072-dim vector or zero vector on failure.
    """
    if not text or text.strip() == "":
        return np.zeros(3072)

    try:
        response = client.embeddings.create(
            model=AZURE_OAI_DEPLOY_EMBED,
            input=[text]
        )
        vec = response.data[0].embedding
        return np.array(vec, dtype=np.float32)

    except Exception as e:
        print("Embedding failed:", e)
        return np.zeros(3072)


def cosine(a, b):
    if np.linalg.norm(a) == 0 or np.linalg.norm(b) == 0:
        return 0.0
    return float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b)))


# -----------------------------
# LLM Scoring Prompt
# -----------------------------
LLM_SCORING_PROMPT = """
You are an expert technical recruiter evaluating a resume against a job description.

Provide STRICT JSON ONLY:
{
  "llm_score": <0-100>,
  "reason": "<1–2 sentences>"
}

Evaluation criteria:
- Technical skill alignment
- JD responsibilities vs resume experience
- Seniority match
- Domain relevance
- No hallucinations
- Only use provided JD and resume text
"""


# -----------------------------
# Hybrid Scoring System
# -----------------------------
def compute_match_score(jd: dict, resume: dict):
    breakdown = {}

    # ---------------------------------------------------
    # 1. RULE-BASED SKILL MATCH (30%)
    # ---------------------------------------------------
    jd_skills = set([s.lower() for s in jd.get("required_skills", [])])
    resume_skills = set([s.lower() for s in resume.get("skills", [])])

    matched = jd_skills.intersection(resume_skills)
    skill_score = (len(matched) / len(jd_skills)) * 30 if jd_skills else 30
    breakdown["rule_skill_score"] = round(skill_score, 2)

    # ---------------------------------------------------
    # 2. RULE-BASED EXPERIENCE MATCH (10%)
    # ---------------------------------------------------
    jd_exp = jd.get("min_experience") or 0
    res_exp = resume.get("experience_years") or 0

    exp_score = min(res_exp / jd_exp, 1) * 10 if jd_exp > 0 else 10
    breakdown["rule_experience_score"] = round(exp_score, 2)

    # ---------------------------------------------------
    # 3. SEMANTIC MATCHING VIA EMBEDDINGS (30%)
    # ---------------------------------------------------
    jd_text = (
        jd.get("job_overview", "") + " " +
        jd.get("responsibilities", "") + " " +
        " ".join(jd.get("required_skills", []))
    )

    # Resume → Use ONLY skills + project descriptions
    resume_text = (
        " ".join(resume.get("skills", [])) + " " +
        " ".join([p.get("description", "") for p in resume.get("projects_json", [])])
    )

    jd_emb = embed(jd_text)
    resume_emb = embed(resume_text)

    semantic_similarity = cosine(jd_emb, resume_emb)
    semantic_score = semantic_similarity * 30
    breakdown["semantic_score"] = round(semantic_score, 2)

    # ---------------------------------------------------
    # 4. LLM MATCH SCORING (30%)
    # ---------------------------------------------------
    try:
        chat_input = f"JOB DESCRIPTION:\n{jd_text}\n\nRESUME:\n{resume_text}"

        result = client.chat.completions.create(
            model=AZURE_OAI_DEPLOY_LLM,
            messages=[
                {"role": "system", "content": LLM_SCORING_PROMPT},
                {"role": "user", "content": chat_input}
            ]
        )

        raw = result.choices[0].message.content.strip()
        llm_data = json.loads(raw)

        llm_score = (llm_data["llm_score"] / 100) * 30
        breakdown["llm_score"] = round(llm_score, 2)

    except Exception as e:
        print("LLM scoring failed:", e)
        breakdown["llm_score"] = 0.0
        llm_data = {"reason": "LLM scoring failed"}

    # ---------------------------------------------------
    # FINAL SCORE
    # ---------------------------------------------------
    final_score = round(sum(breakdown.values()), 2)

    if final_score >= 80:
        verdict = "Strong Match"
    elif final_score >= 60:
        verdict = "Good Match"
    elif final_score >= 40:
        verdict = "Average Match"
    else:
        verdict = "Weak Match"

    print("\nScore Breakdown:", breakdown)
    print("Final Score:", final_score, "Verdict:", verdict)
    print("LLM Reason:", llm_data.get("reason", ""))

    return {
        "final_score": final_score,
        "breakdown": breakdown,
        "verdict": verdict,
        "llm_reason": llm_data.get("reason", "")
    }
