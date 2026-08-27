from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from app.analyzers.bug_detector import detect_bugs
from app.analyzers.complexity import estimate_complexity
from app.analyzers.counterexample import generate_counterexamples


app = FastAPI(title="CodeLens API")


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class CodeRequest(BaseModel):
    code: str


@app.get("/")
def root():
    return {
        "message": "CodeLens API is running",
        "status": "ok",
    }


@app.get("/health")
def health():
    return {
        "status": "healthy",
    }


@app.post("/analyze")
def analyze(request: CodeRequest):
    findings = detect_bugs(request.code)
    complexity = estimate_complexity(request.code)
    counterexamples = generate_counterexamples(
        request.code,
        findings,
    )

    return {
        "issue_count": len(findings),
        "issues": findings,
        "complexity": complexity,
        "counterexamples": counterexamples,
    }