import re
import sympy as sp
from typing import Optional, List, Dict, Any
from app.solver.base import BaseSolver, clean_latex
from app.solver.parser import parse_math_expression
from app.schemas import Step, SolutionResult

class TrigonometrySolver(BaseSolver):
    def can_solve(self, expr_str: str, parsed_expr: Any = None) -> bool:
        clean = expr_str.replace(" ", "").lower()
        return any(fn in clean for fn in ["sin", "cos", "tan", "sec", "csc", "cot"])

    def solve(self, expr_str: str) -> SolutionResult:
        raw = expr_str.strip()
        x = sp.Symbol('x')
        steps: List[Step] = []
        step_idx = 1

        if '=' in raw:
            parts = raw.split('=')
            lhs = parse_math_expression(parts[0])
            rhs = parse_math_expression(parts[1])
            eq = sp.Eq(lhs, rhs)
            expr_to_solve = lhs - rhs
        else:
            expr_to_solve = parse_math_expression(raw)
            eq = sp.Eq(expr_to_solve, 0)

        # Step 1: State Equation
        steps.append(Step(
            step_number=step_idx,
            title="Identify Trigonometric Expression",
            math_operation="Set expression to solve",
            latex_after=clean_latex(eq),
            rule_name="Trigonometric Equation Setup",
            explanation="We need to find the principal and general angles $x$ that satisfy this trigonometric equation."
        ))
        step_idx += 1

        # Step 2: Use trigonometric identities or isolate basic trig function
        solutions = sp.solve(expr_to_solve, x)
        
        steps.append(Step(
            step_number=step_idx,
            title="Isolate Trigonometric Function",
            math_operation="Algebraic Trigonometric Isolation",
            latex_after="\\text{Apply inverse trig or standard unit circle angles}",
            rule_name="Standard Angle & Inverse Trig Relations",
            explanation="Locate standard values on the Unit Circle (e.g. $0, \\frac{\\pi}{6}, \\frac{\\pi}{4}, \\frac{\\pi}{3}, \\frac{\\pi}{2}, \\pi$).",
            common_mistake_warning="⚠️ Common Mistake: Remember trigonometric functions are periodic! In a full domain, add $+ 2k\\pi$ or $+ k\\pi$ for general solutions."
        ))
        step_idx += 1

        # Step 3: Present solutions
        sol_latex = ", ".join(sp.latex(s) for s in solutions) if solutions else "\\text{No real solutions}"
        sol_text = ", ".join(str(s) for s in solutions) if solutions else "No real solutions"

        steps.append(Step(
            step_number=step_idx,
            title="Principal Solutions",
            math_operation="Extract angle solutions in interval $[0, 2\\pi)$",
            latex_after=f"x \\in \\left\\{{ {sol_latex} \\right\\}}",
            rule_name="Unit Circle Solutions",
            explanation=f"Within one period $[0, 2\\pi)$, the solution set is ${sol_latex}$."
        ))

        return SolutionResult(
            topic="trigonometry",
            subtopic="trig_equation",
            original_expression=expr_str,
            latex_formatted=clean_latex(eq),
            quick_answer=f"x = {sol_text}",
            quick_answer_latex=f"x = \\left\\{{ {sol_latex} \\right\\}}",
            summary_explanation=f"Trigonometric equation solved: $x = {sol_latex}$.",
            steps=steps,
            variables=['x']
        )
