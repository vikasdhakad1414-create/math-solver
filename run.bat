@echo off
echo Starting MathSolver Full-Stack App...
start "MathSolver Backend" cmd /k "cd /d %~dp0 && .\.venv\Scripts\uvicorn app.main:app --reload --port 8000 --app-dir backend"
start "MathSolver Frontend" cmd /k "cd /d %~dp0frontend && npm run dev"
echo Both Backend (http://127.0.0.1:8000) and Frontend (http://localhost:3000) are starting!
