from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from app.analyzers.bug_detector import detect_bugs
from app.analyzers.complexity import estimate_complexity
from app.analyzers.counterexample import generate_counterexamples


app = FastAPI(
    title="CodeLens API",
    description="C++ code analysis and debugging API",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class CodeRequest(BaseModel):
    code: str


@app.get("/")
def root():
    return {
        "name": "CodeLens",
        "status": "running",
        "version": "0.1.0",
    }


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.post("/analyze")
def analyze_code(request: CodeRequest):
    bugs = detect_bugs(request.code)
    complexity = estimate_complexity(request.code)
    counterexamples = generate_counterexamples(
        request.code,
        bugs,
    )

    return {
        "issues": bugs,
        "complexity": complexity,
        "counterexamples": counterexamples,
        "issue_count": len(bugs),
    }