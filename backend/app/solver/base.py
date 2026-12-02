from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional
import sympy as sp
from app.schemas import Step, SolutionResult

class BaseSolver(ABC):
    @abstractmethod
    def can_solve(self, expr_str: str, parsed_expr: Any = None) -> bool:
        """Return True if this solver can handle the given expression."""
        pass

    @abstractmethod
    def solve(self, expr_str: str) -> SolutionResult:
        """Generate a complete step-by-step solution."""
        pass

def clean_latex(expr: Any) -> str:
    """Format SymPy expression or string as clean LaTeX."""
    if isinstance(expr, str):
        return expr
    try:
        return sp.latex(expr)
    except Exception:
        return str(expr)
