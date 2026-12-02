import re
import sympy as sp
from typing import Optional, List, Dict, Any
from app.solver.base import BaseSolver, clean_latex
from app.solver.parser import parse_math_expression
from app.solver.quadratic import QuadraticSolver
from app.solver.linear import LinearSolver
from app.solver.calculus import CalculusSolver
from app.solver.trigonometry import TrigonometrySolver
from app.schemas import Step, SolutionResult

class SolveEngine:
    def __init__(self):
        self.solvers: List[BaseSolver] = [
            CalculusSolver(),
            TrigonometrySolver(),
            QuadraticSolver(),
            LinearSolver(),
        ]

    def clean_expression(self, expr_str: str) -> str:
        s = expr_str.strip()
        s = s.replace("\\left(", "(").replace("\\right)", ")")
        s = s.replace("\\cdot", "*").replace("\\times", "*")
        s = s.replace("$$", "").replace("$", "")
        s = s.replace("−", "-").replace("×", "*")
        return s

    def solve(self, expr_str: str, topic_hint: Optional[str] = None) -> SolutionResult:
        cleaned = self.clean_expression(expr_str)
        
        # Try matching specialized solvers
        for solver in self.solvers:
            if solver.can_solve(cleaned):
                try:
                    return solver.solve(cleaned)
                except Exception as e:
                    print(f"Solver {type(solver).__name__} failed: {e}")
                    continue

        # Universal Fallback Solver with SymPy
        return self._solve_generic(cleaned)

    def _solve_generic(self, expr_str: str) -> SolutionResult:
        try:
            x = sp.Symbol('x')
            steps: List[Step] = []
            
            if '=' in expr_str:
                parts = expr_str.split('=')
                lhs = parse_math_expression(parts[0])
                rhs = parse_math_expression(parts[1])
                eq = sp.Eq(lhs, rhs)
                solutions = sp.solve(lhs - rhs, x)
                quick_ans = f"x = {', '.join(str(s) for s in solutions)}"
                quick_latex = f"x = " + ", ".join(sp.latex(s) for s in solutions)
                
                steps.append(Step(
                    step_number=1,
                    title="Parse Mathematical Equation",
                    math_operation="Equate LHS and RHS",
                    latex_after=clean_latex(eq),
                    rule_name="Equation Representation",
                    explanation="Setting up the equation for exact symbolic evaluation."
                ))
                steps.append(Step(
                    step_number=2,
                    title="Compute Symbolic Solutions",
                    math_operation="Solve for variable",
                    latex_after=quick_latex,
                    rule_name="Symbolic Engine Evaluation",
                    explanation="Algebraic isolation and analytical computation of roots."
                ))
            else:
                parsed = parse_math_expression(expr_str)
                simplified = sp.simplify(parsed)
                factored = sp.factor(parsed)
                quick_ans = str(simplified)
                quick_latex = sp.latex(simplified)

                steps.append(Step(
                    step_number=1,
                    title="Identify & Parse Expression",
                    math_operation="Recognize terms and operators",
                    latex_after=sp.latex(parsed),
                    rule_name="Expression Structure",
                    explanation=f"We begin by writing the expression `{expr_str}` in standard mathematical form so we can evaluate constants, simplify operations, or combine like terms.",
                    tip="Check parentheses and exponents carefully before performing arithmetic or algebraic operations."
                ))
                if parsed.is_number and len(parsed.free_symbols) == 0:
                    expanded = sp.N(parsed, 6)
                    if parsed.is_Integer and parsed > 1:
                        factors = sp.factorint(int(parsed))
                        factor_str = " \\times ".join(
                            f"{p}^{{{e}}}" if e > 1 else str(p)
                            for p, e in sorted(factors.items())
                        )
                        steps.append(Step(
                            step_number=2,
                            title="Numeric Properties & Prime Factorization",
                            math_operation="Evaluate and factor integer",
                            latex_after=f"{sp.latex(simplified)} = {factor_str}",
                            rule_name="Fundamental Theorem of Arithmetic",
                            explanation=f"The expression evaluates to the integer {simplified}. Breaking it into prime factors ({factor_str}) helps reveal divisibility and simplify fractions or radicals.",
                            tip="Connect your Google Gemini API key in the top bar for richer AI explanations on any math topic."
                        ))
                    else:
                        steps.append(Step(
                            step_number=2,
                            title="Evaluate Exact & Decimal Value",
                            math_operation="Compute simplified numeric result",
                            latex_after=f"{sp.latex(simplified)}" + (f" \\approx {sp.latex(expanded)}" if simplified != expanded else ""),
                            rule_name="Order of Operations (PEMDAS)",
                            explanation=f"Applying standard arithmetic rules simplifies the expression to {simplified}.",
                            common_mistake_warning="Always perform exponents and multiplication/division before addition and subtraction."
                        ))
                else:
                    steps.append(Step(
                        step_number=2,
                        title="Simplify & Combine Like Terms",
                        math_operation="Apply algebraic simplification rules",
                        latex_after=f"\\text{{Simplified: }} {sp.latex(simplified)}",
                        rule_name="Algebraic Reduction",
                        explanation="Combine like terms, reduce common factors in fractions, and evaluate numeric constants to reach the cleanest equivalent form.",
                        common_mistake_warning="Only combine terms that have the exact same variables raised to the exact same powers."
                    ))
                if factored != simplified and factored != parsed:
                    steps.append(Step(
                        step_number=3,
                        title="Factored Form",
                        math_operation="Factor expression",
                        latex_after=f"\\text{{Factored: }} {sp.latex(factored)}",
                        rule_name="Polynomial Factorization",
                        explanation="Express as a product of irreducible algebraic factors."
                    ))

            return SolutionResult(
                topic="algebra",
                subtopic="general_math",
                original_expression=expr_str,
                latex_formatted=clean_latex(expr_str),
                quick_answer=quick_ans,
                quick_answer_latex=quick_latex,
                summary_explanation=f"Evaluated symbolic math expression. Result: {quick_ans}",
                steps=steps,
                variables=['x']
            )
        except Exception as err:
            return SolutionResult(
                topic="general",
                subtopic="unparsed",
                original_expression=expr_str,
                latex_formatted=expr_str,
                quick_answer="Could not solve automatically",
                quick_answer_latex="\\text{Error parsing expression}",
                summary_explanation=f"Unable to parse expression: '{expr_str}'. Please check syntax and ensure standard notation (e.g. x^2 - 5x + 6 = 0).",
                steps=[
                    Step(
                        step_number=1,
                        title="Syntax Check",
                        math_operation="Parsing",
                        latex_after=expr_str,
                        rule_name="Syntax Verification",
                        explanation="Please check for missing operators, mismatched parentheses, or OCR misread symbols using the manual correction editor above."
                    )
                ]
            )

engine = SolveEngine()
