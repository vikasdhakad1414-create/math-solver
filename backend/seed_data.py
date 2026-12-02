"""
Seed script to populate sample solved math problems into the database for demoing.
Run with: python backend/seed_data.py
"""
import sys
import os

# Add backend directory to sys.path
sys.path.append(os.path.join(os.path.dirname(__file__)))

from app.database import SessionLocal, Base, engine
from app.models import User, ProblemHistory
from app.services.auth_service import get_password_hash
from app.solver.engine import engine as solver_engine

def seed_database():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    
    # 1. Create Demo User
    demo_email = "student@mathsolver.edu"
    existing_user = db.query(User).filter(User.email == demo_email).first()
    if not existing_user:
        demo_user = User(
            email=demo_email,
            name="Alex Rivera",
            hashed_password=get_password_hash("studymath123")
        )
        db.add(demo_user)
        db.commit()
        db.refresh(demo_user)
        user_id = demo_user.id
        print(f"Created demo student account: {demo_email} (password: studymath123)")
    else:
        user_id = existing_user.id
        print(f"Demo user already exists: {demo_email}")

    # 2. Seed Example Problems
    sample_problems = [
        ("x^2 - 5x + 6 = 0", "algebra", "easy"),
        ("2x^2 + 4x - 6 = 0", "algebra", "medium"),
        ("3x + 7 = 22", "algebra", "easy"),
        ("d/dx (x^3 - 4x + 5)", "calculus", "medium"),
        ("integrate(3*x^2 + 2*x)", "calculus", "medium"),
        ("sin(x) = 1/2", "trigonometry", "medium"),
        ("x^2 + 2x + 5 = 0", "algebra", "hard")
    ]

    for expr, topic, diff in sample_problems:
        existing = db.query(ProblemHistory).filter(ProblemHistory.raw_input == expr).first()
        if not existing:
            sol = solver_engine.solve(expr)
            entry = ProblemHistory(
                user_id=user_id,
                raw_input=expr,
                latex_input=sol.latex_formatted,
                topic=sol.topic,
                difficulty=diff,
                quick_answer=sol.quick_answer,
                solution_data=sol.model_dump(),
                is_favorite=(topic == "algebra")
            )
            db.add(entry)
            print(f"Seeded problem: {expr} ({sol.topic})")

    db.commit()
    db.close()
    print("Database seeding completed successfully!")

if __name__ == "__main__":
    seed_database()
