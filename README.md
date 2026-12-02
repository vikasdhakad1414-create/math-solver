# 📐 MathSolver — Step-by-Step AI Math Tutor (Final Year Project)

> **A full-stack web application for students that turns photographed or sketched math problems into clear, pedagogical step-by-step solutions with common-mistake prevention.**

---

## 📖 Overview & Core Purpose

Students frequently struggle not with the final number of a math equation, but with **understanding the intermediate transformations and reasoning behind each step**.

**MathSolver** is specifically designed for students who struggle with math:
1. **Photographed & Handwritten OCR:** Students capture or sketch an equation from their notebook.
2. **Preview & Verification Step:** Before solving, students review and manually correct any misread OCR symbols.
3. **Symbolic Solving Engine:** SymPy parses and isolates terms with exact mathematical precision (algebra, calculus, trigonometry).
4. **Step-by-Step Pedagogical Explanations:** Every step is broken down with:
   - The specific mathematical operation applied
   - The relevant rule / theorem name (e.g. *Distributive Property*, *Quadratic Discriminant Theorem*, *Power Rule*)
   - A plain-language explanation of **WHY** that step was taken
   - **⚠️ Common Mistake Flags** alerting students to frequent errors (e.g. sign flips when subtracting negatives, forgetting brackets when squaring, or missing $+ C$ in integrals).
5. **Interactive Practice ("Try a Similar Problem"):** Generates new companion problems of the same topic and difficulty to test understanding.
6. **Notebook-Themed Interface:** Warm graph-paper background, marigold accents, and handwritten display typography.

---

## 🏗️ Architecture & Pipeline

```
┌─────────────────────────┐
│   Student Input         │
│  (Camera / Upload /     │
│   Canvas Whiteboard)    │
└───────────┬─────────────┘
            │
            ▼
┌─────────────────────────┐
│   Math OCR Engine       │ ──► Mathpix API / Google Vision / Heuristic Fallback
└───────────┬─────────────┘
            │  (LaTeX formatted)
            ▼
┌─────────────────────────┐
│ Preview & Verification  │ ──► Live KaTeX rendering + Quick Symbol Palette Editor
└───────────┬─────────────┘
            │  (Confirmed Expression)
            ▼
┌─────────────────────────┐
│  Symbolic Solver Engine │ ──► SymPy (AST analysis, coefficient extraction, discriminant)
└───────────┬─────────────┘
            │
            ▼
┌─────────────────────────┐
│  Pedagogical Generator  │ ──► Rule-based templates + step-by-step teaching logic
└───────────┬─────────────┘
            │
            ▼
┌─────────────────────────┐
│ Interactive Student UI  │ ──► Teaching Mode vs Quick Answer, Canvas Parabola Graph,
│                         │     "Try a Similar Problem", & Problem History Notebook
└─────────────────────────┘
```

---

## 💻 Tech Stack

- **Frontend:** React, Tailwind CSS, KaTeX (`katex`), Lucide React, Vite
- **Backend:** Python 3.10+, FastAPI, SymPy, SQLAlchemy, Uvicorn, Pydantic V2
- **Database:** SQLite (default for instant zero-config dev) / PostgreSQL compatible
- **Auth:** JWT (JSON Web Tokens) + Password Hashing with Bcrypt + 1-Click Instant Demo mode
- **Testing:** Pytest with automated solver test suites

---

## 🚀 Quick Start Guide

### 1. Prerequisites
- Python 3.10+
- Node.js 18+ and npm

### 2. Backend Setup
```bash
# Navigate to project root
cd math_solver

# Create & activate Python virtual environment
python -m venv .venv

# On Windows:
.\.venv\Scripts\activate
# On macOS/Linux:
# source .venv/bin/activate

# Install dependencies
pip install -r backend/requirements.txt
pip install email-validator

# Run database seed script (populates demo user & sample math problems)
python backend/seed_data.py

# Start FastAPI backend server
uvicorn backend.app.main:app --reload --port 8000
```

The backend API will be live at `http://127.0.0.1:8000` (Swagger docs available at `http://127.0.0.1:8000/docs`).

### 3. Frontend Setup
```bash
# In a new terminal window:
cd math_solver/frontend

# Install node dependencies
npm install

# Start Vite dev server
npm run dev
```

Open `http://localhost:3000` in your web browser.

---

## 🧪 Running Automated Tests

To run the unit tests for the solving engine:
```bash
.\.venv\Scripts\pytest backend/tests/test_solvers.py -v
```

---

## 🔑 Demo Credentials

- **1-Click Demo:** Click the **"Sign In / Demo"** button on the top right, then select **"Continue as Instant Demo Student"**.
- **Manual Login:**
  - Email: `student@mathsolver.edu`
  - Password: `studymath123`

---

## 📚 Final Year Project (FYP) Evaluation & Features Checklist

| Feature | Description | Status |
|---|---|---|
| **1. Image Capture / OCR** | Camera snapshot, file upload, or handwritten drawing canvas | ✅ Complete |
