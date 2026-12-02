from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Boolean, JSON
from sqlalchemy.orm import relationship
from app.database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    name = Column(String(255), nullable=True)
    hashed_password = Column(String(255), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    problems = relationship("ProblemHistory", back_populates="user", cascade="all, delete-orphan")


class ProblemHistory(Base):
    __tablename__ = "problem_history"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)  # Nullable for guest/demo sessions
    raw_input = Column(Text, nullable=False)
    latex_input = Column(Text, nullable=False)
    topic = Column(String(100), index=True, default="algebra")
    difficulty = Column(String(50), default="medium")
    quick_answer = Column(Text, nullable=False)
    solution_data = Column(JSON, nullable=False)  # Full steps, explanations, rules, warnings
    is_favorite = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="problems")
