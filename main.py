from fastapi import FastAPI
from api.jd_routes import router as jd_router
from api.resume_routes import router as resume_router
from api.match_routes import router as match_router
from fastapi.middleware.cors import CORSMiddleware


app = FastAPI(title="Sravan's Resume Scoring API")

app.include_router(jd_router)
app.include_router(resume_router)
app.include_router(match_router)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def root():
    return {"message": "Resume Shortlisting Backend Running...:)"}
