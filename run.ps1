Start-Process powershell -ArgumentList "-NoExit", "-Command", ".\.venv\Scripts\uvicorn app.main:app --reload --port 8000 --app-dir backend"
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd frontend; npm run dev"
Write-Host "MathSolver is launching at http://localhost:3000 (Backend: http://127.0.0.1:8000)" -ForegroundColor Green
