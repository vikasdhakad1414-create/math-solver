from datetime import datetime
from typing import List, Optional, Any, Dict
from pydantic import BaseModel, EmailStr, ConfigDict

# Auth Schemas
class UserRegister(BaseModel):
    email: EmailStr
    password: str
    name: Optional[str] = "Student"

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserResponse(BaseModel):
    id: int
    email: str
    name: Optional[str] = "Student"
    created_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse


# Solving & Step Schemas
class Step(BaseModel):
    step_number: int
    title: str
    math_operation: str
    latex_before: Optional[str] = None
    latex_after: str
    rule_name: str
    explanation: str
    common_mistake_warning: Optional[str] = None
    tip: Optional[str] = None

class SolutionResult(BaseModel):
    topic: str
    subtopic: Optional[str] = None
    original_expression: str
    latex_formatted: str
    quick_answer: str
    quick_answer_latex: str
    summary_explanation: str
    steps: List[Step]
    graph_data: Optional[Dict[str, Any]] = None
    similar_problems_available: bool = True
    variables: List[str] = []
    solver_engine: str = "sympy"
    ai_enhanced: bool = False

class SolveRequest(BaseModel):
    expression: str
    topic_hint: Optional[str] = None
    mode: Optional[str] = "detailed"  # quick vs detailed
    use_ai: Optional[bool] = True

class OCRRequest(BaseModel):
    image_base64: str

class OCRResponse(BaseModel):
    latex: str
    confidence: float
    detected_type: Optional[str] = "equation"
    alternatives: List[str] = []
    message: Optional[str] = None

class SimilarProblemRequest(BaseModel):
    topic: str
    subtopic: Optional[str] = None
    difficulty: Optional[str] = "medium"

class SimilarProblemResponse(BaseModel):
    problem_text: str
    latex: str
    topic: str
    subtopic: str
    difficulty: str
    hint: str
    solution_summary: str

class HistoryItemResponse(BaseModel):
    id: int
    raw_input: str
    latex_input: str
    topic: str
    difficulty: str
    quick_answer: str
    solution_data: Dict[str, Any]
    is_favorite: bool
    created_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)
