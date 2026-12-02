from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Header
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import User, ProblemHistory
from app.schemas import (
    UserRegister, UserLogin, TokenResponse, UserResponse,
    SolveRequest, SolutionResult, OCRRequest, OCRResponse,
    SimilarProblemRequest, SimilarProblemResponse, HistoryItemResponse
)
from app.services.auth_service import verify_password, get_password_hash, create_access_token, decode_token
from app.services.ocr_service import ocr_service
from app.services.gemini_service import gemini_service
from app.config import settings
from app.solver.engine import engine
from app.solver.generator import ProblemGenerator

router = APIRouter()

# Optional user extractor from Authorization header
def get_current_user_optional(
    authorization: Optional[str] = Header(None),
    db: Session = Depends(get_db)
) -> Optional[User]:
    if not authorization or not authorization.startswith("Bearer "):
        return None
    token = authorization.split(" ")[1]
    payload = decode_token(token)
    if not payload:
        return None
    email = payload.get("sub")
    if not email:
        return None
    return db.query(User).filter(User.email == email).first()

# Mandatory user dependency for protected routes
def get_current_user_required(
    user: Optional[User] = Depends(get_current_user_optional)
) -> User:
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return user


# ==========================================
# AUTH ENDPOINTS
# ==========================================
@router.post("/auth/register", response_model=TokenResponse)
def register(user_in: UserRegister, db: Session = Depends(get_db)):
    existing = db.query(User).filter(User.email == user_in.email).first()
    if existing:
        raise HTTPException(status_code=400, detail="Email is already registered")
    
    user = User(
        email=user_in.email,
        name=user_in.name,
        hashed_password=get_password_hash(user_in.password)
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    token = create_access_token({"sub": user.email, "id": user.id})
    return TokenResponse(
        access_token=token,
        user=UserResponse.model_validate(user)
    )

@router.post("/auth/login", response_model=TokenResponse)
def login(user_in: UserLogin, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == user_in.email).first()
    if not user or not verify_password(user_in.password, user.hashed_password):
        raise HTTPException(status_code=400, detail="Incorrect email or password")
    
    token = create_access_token({"sub": user.email, "id": user.id})
    return TokenResponse(
        access_token=token,
        user=UserResponse.model_validate(user)
    )

@router.get("/auth/me", response_model=UserResponse)
def get_me(current_user: User = Depends(get_current_user_required)):
    return UserResponse.model_validate(current_user)


# ==========================================
# AI ENGINE STATUS & TEST ENDPOINTS
# ==========================================
@router.get("/ai/status")
def get_ai_status(
    x_gemini_api_key: Optional[str] = Header(None, alias="X-Gemini-Api-Key"),
    x_gemini_model: Optional[str] = Header(None, alias="X-Gemini-Model"),
):
    server_configured = bool((settings.GEMINI_API_KEY or "").strip())
    client_configured = bool((x_gemini_api_key or "").strip())
    return {
        "gemini_configured": server_configured or client_configured,
        "source": "client" if client_configured else ("server_env" if server_configured else "none"),
        "model": (x_gemini_model or settings.GEMINI_MODEL or "gemini-3.5-flash-lite").strip(),
    }


@router.post("/ai/test")
async def test_ai_connection(
    x_gemini_api_key: Optional[str] = Header(None, alias="X-Gemini-Api-Key"),
    x_gemini_model: Optional[str] = Header(None, alias="X-Gemini-Model"),
):
    return await gemini_service.test_connection(
        api_key=x_gemini_api_key,
        model=x_gemini_model,
    )


# ==========================================
# OCR ENDPOINT
# ==========================================
@router.post("/ocr/recognize", response_model=OCRResponse)
async def recognize_image(
    req: OCRRequest,
    x_gemini_api_key: Optional[str] = Header(None, alias="X-Gemini-Api-Key"),
    x_gemini_model: Optional[str] = Header(None, alias="X-Gemini-Model"),
):
    if not req.image_base64:
        raise HTTPException(status_code=400, detail="Image data cannot be empty")
    return await ocr_service.recognize_math_image(
        req.image_base64,
        gemini_api_key=x_gemini_api_key,
        gemini_model=x_gemini_model,
    )


# ==========================================
# SOLVER ENDPOINT
# ==========================================
@router.post("/solve", response_model=SolutionResult)
async def solve_problem(
    req: SolveRequest,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_current_user_optional),
    x_gemini_api_key: Optional[str] = Header(None, alias="X-Gemini-Api-Key"),
    x_gemini_model: Optional[str] = Header(None, alias="X-Gemini-Model"),
):
    if not req.expression.strip():
        raise HTTPException(status_code=400, detail="Math expression cannot be empty")
    
    solution = engine.solve(req.expression, topic_hint=req.topic_hint)

    # Enhance pedagogical steps with Google Gemini AI if enabled and key is available
    if req.use_ai is not False:
        key, mdl = gemini_service.resolve_config(x_gemini_api_key, x_gemini_model)
        if key:
            solution = await gemini_service.enhance_solution(
                expression=req.expression,
                sympy_result=solution,
                mode=req.mode or "detailed",
                api_key=key,
                model=mdl,
            )
    
    # Save to history automatically
    try:
        history_entry = ProblemHistory(
            user_id=current_user.id if current_user else None,
            raw_input=req.expression,
            latex_input=solution.latex_formatted,
            topic=solution.topic,
            difficulty="medium",
            quick_answer=solution.quick_answer,
            solution_data=solution.model_dump()
        )
        db.add(history_entry)
        db.commit()
    except Exception as e:
        print(f"Error saving problem history: {e}")
        db.rollback()

    return solution


# ==========================================
# SIMILAR PROBLEM GENERATOR
# ==========================================
@router.post("/generate-similar", response_model=SimilarProblemResponse)
def generate_similar_problem(req: SimilarProblemRequest):
    return ProblemGenerator.generate(
        topic=req.topic,
        subtopic=req.subtopic,
        difficulty=req.difficulty or "medium"
    )


# ==========================================
# PROBLEM HISTORY & SAMPLE DATA
# ==========================================
@router.get("/history", response_model=List[HistoryItemResponse])
def get_history(
    topic: Optional[str] = None,
    limit: int = 50,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_current_user_optional)
):
    query = db.query(ProblemHistory)
    if current_user:
        query = query.filter((ProblemHistory.user_id == current_user.id) | (ProblemHistory.user_id == None))
    
    if topic and topic.lower() != "all":
        query = query.filter(ProblemHistory.topic == topic.lower())
        
    return query.order_by(ProblemHistory.created_at.desc()).limit(limit).all()

@router.post("/history/{item_id}/toggle-favorite")
def toggle_favorite(item_id: int, db: Session = Depends(get_db)):
    item = db.query(ProblemHistory).filter(ProblemHistory.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="History item not found")
    item.is_favorite = not item.is_favorite
    db.commit()
    return {"id": item.id, "is_favorite": item.is_favorite}

@router.delete("/history/{item_id}")
def delete_history_item(item_id: int, db: Session = Depends(get_db)):
    item = db.query(ProblemHistory).filter(ProblemHistory.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="History item not found")
    db.delete(item)
    db.commit()
    return {"message": "Deleted successfully"}

@router.get("/samples")
def get_sample_problems():
    """Curated examples for instant live demoing across topics."""
    return [
        {
            "id": "quad_1",
            "title": "Standard Quadratic with Real Roots",
            "topic": "algebra",
            "subtopic": "quadratic_equation",
            "expression": "x^2 - 5x + 6 = 0",
            "latex": "x^2 - 5x + 6 = 0",
            "difficulty": "easy",
            "notes": "Classic factoring or quadratic formula with positive discriminant (Δ = 1)."
        },
        {
            "id": "quad_2",
            "title": "Quadratic with Non-Monic Coefficient",
            "topic": "algebra",
            "subtopic": "quadratic_equation",
            "expression": "2x^2 + 4x - 6 = 0",
            "latex": "2x^2 + 4x - 6 = 0",
            "difficulty": "medium",
            "notes": "Shows coefficient extraction where a = 2."
        },
        {
            "id": "quad_3",
            "title": "Quadratic with Negative Discriminant (Complex)",
            "topic": "algebra",
            "subtopic": "quadratic_equation",
            "expression": "x^2 + 2x + 5 = 0",
            "latex": "x^2 + 2x + 5 = 0",
            "difficulty": "hard",
            "notes": "Shows handling when Δ < 0 (Δ = -16, roots -1 ± 2i)."
        },
        {
            "id": "lin_1",
            "title": "Linear Equation with Variables on Both Sides",
            "topic": "algebra",
            "subtopic": "linear_equation",
            "expression": "3x + 7 = 22",
            "latex": "3x + 7 = 22",
            "difficulty": "easy",
            "notes": "Step-by-step subtraction & division isolation."
        },
        {
            "id": "calc_1",
            "title": "Polynomial Derivative",
            "topic": "calculus",
            "subtopic": "derivative",
            "expression": "d/dx (x^3 - 4x + 5)",
            "latex": "\\frac{d}{dx}\\left(x^3 - 4x + 5\\right)",
            "difficulty": "medium",
            "notes": "Demonstrates power rule and derivative of constants."
        },
        {
            "id": "calc_2",
            "title": "Polynomial Indefinite Integral",
            "topic": "calculus",
            "subtopic": "indefinite_integral",
            "expression": "integrate(3*x^2 + 2*x)",
            "latex": "\\int (3x^2 + 2x)\\,dx",
            "difficulty": "medium",
            "notes": "Shows reverse power rule and constant of integration + C."
        },
        {
            "id": "trig_1",
            "title": "Basic Trigonometric Equation",
            "topic": "trigonometry",
            "subtopic": "trig_equation",
            "expression": "sin(x) = 1/2",
            "latex": "\\sin(x) = \\frac{1}{2}",
            "difficulty": "medium",
            "notes": "Unit circle angle extraction (π/6, 5π/6)."
        }
    ]
