# 🚀 AI Resume Scoring Backend

An **AI-powered backend service** that evaluates and scores resumes against a given Job Description using a **hybrid scoring approach** combining rule-based matching, semantic similarity, LLM judgment, and experience analysis.

This system simulates how a **real-world HR + AI screening engine** works at scale.

---

## 📌 Problem Statement

Recruiters often receive **hundreds of resumes per job opening**, making manual shortlisting:
- Time-consuming
- Inconsistent
- Prone to bias

This project automates resume shortlisting by generating a **transparent, explainable score** for each resume based on how well it matches a given Job Description.

---

## 🧠 Solution Overview

Each resume is evaluated using **four independent scoring components**, reflecting real hiring signals used by recruiters.

### 🔢 Scoring Breakdown (Total = 100%)

| Component | Weight | Description |
|---------|--------|-------------|
| Exact Skill Matching | 30% | Keyword and skill overlap between JD and resume |
| Semantic Matching | 30% | Meaning-based similarity using embeddings |
| LLM as Judge (HR Expert) | 30% | LLM evaluates candidate like a human recruiter |
| Experience Matching | 10% | Years and relevance of experience |

The final score is a **weighted aggregation** of all components.

---

## 🧩 High-Level Architecture

Client
↓
FastAPI Backend
├── Resume Upload API
├── Job Description Upload API
├── Parsing & Validation Layer
├── Scoring Engine
│ ├── Exact Skill Matcher
│ ├── Semantic Similarity (Embeddings)
│ ├── LLM Judge (HR Role)
│ └── Experience Analyzer
└── Score Aggregator



---

## 🧪 Scoring Logic (Detailed)

### 1️⃣ Exact Skill Matching (30%)
- Extracts skills from both JD and resume
- Normalizes skill names
- Calculates overlap ratio

**Why?**  
Recruiters still rely heavily on **explicit skills** listed in resumes.

---

### 2️⃣ Semantic Matching (30%)
- Uses **Azure OpenAI – `text-embedding-3-large`**
- Converts JD and resume content into vector embeddings
- Computes cosine similarity

**Why?**  
Captures meaning beyond keywords  
(e.g., *“Built REST APIs” ≈ “Developed backend services using FastAPI”*)

---

### 3️⃣ LLM as Judge – HR Specialist (30%)
- LLM is prompted to act as an **experienced HR professional**
- Evaluates:
  - Relevance to the role
  - Strengths and gaps
  - Overall job fit
- Produces a normalized score

**Why?**  
Simulates **human-like decision making**, not just numerical similarity.

---

### 4️⃣ Experience Matching (10%)
- Extracts total years of experience
- Compares with JD requirements
- Adjusts score for under- or over-qualification

**Why?**  
Experience matters — but shouldn’t dominate the decision.

---

## ⚙️ Tech Stack

| Layer | Technology |
|------|-----------|
| Backend Framework | FastAPI |
| Language | Python |
| AI / LLM | Azure OpenAI |
| Embeddings Model | `text-embedding-3-large` |
| Database | SQL-based (ORM models) |
| Containerization | Docker |
| API Style | REST |

---

## 📁 Project Structure

resume-scoring-backend-project/
│
├── api/ # FastAPI route handlers
├── core/ # Configuration & database setup
├── models/ # Database models
├── services/ # Business logic & scoring engine
├── utils/ # Helper utilities
├── uploads/ # Runtime file storage (ignored in production)
├── main.py # FastAPI application entry point
├── create_tables.py # Database initialization script
├── requirements.txt
└── Dockerfile


---

## 🔌 API Workflow (Simplified)

1. Upload Job Description (PDF or text)
2. Upload one or more resumes
3. Backend:
   - Parses content
   - Validates inputs
   - Runs all scoring components
4. Returns:
   - Individual component scores
   - Final aggregated score
   - Match insights

---

## 📊 Sample Output

```json
{
  "resume_id": 12,
  "exact_skill_score": 26,
  "semantic_score": 28,
  "llm_hr_score": 25,
  "experience_score": 8,
  "final_score": 87
}
