# CodeLens

CodeLens is a C++ code-review tool I built to catch common mistakes before they become debugging sessions.

Paste C++ code into the editor and it checks for bugs, estimates complexity, and explains what it found in a simple, readable way.

## What it can catch

- Assignment inside an `if` condition
- Division or modulo by zero
- Binary-search boundary mistakes
- Out-of-bounds `size()` access
- Off-by-one loops
- Possible infinite loops
- Some null-pointer patterns

It also shows the line of code, severity, explanation, and counterexamples where possible.

## Why I built it

Small C++ mistakes can waste a lot of time, especially in DSA and interview-style code. CodeLens gives quick feedback on the kinds of bugs that are easy to miss while coding fast.

It is not meant to replace a compiler or professional static-analysis tool. It is a practical learning-focused analyzer that makes code review faster and more approachable.

## Tech Stack

- React + Vite
- Monaco Editor
- Python + FastAPI
- Pytest
- Docker + Docker Compose

## Run with Docker

Make sure Docker Desktop is running, then from the project root run:

```bash
docker compose up --build
```

Open:

```text
http://localhost:5173
```

To stop it:

```bash
docker compose down
```

## Run Tests

```bash
cd backend
.\.venv\Scripts\python.exe -m pytest -q
```

## Project Structure

```text
codelens/
├── backend/     # FastAPI API and analyzers
├── frontend/    # React interface
├── docker-compose.yml
└── README.md
```