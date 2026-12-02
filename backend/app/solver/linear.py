import re
import sympy as sp
from typing import Optional, List, Dict, Any
from app.solver.base import BaseSolver, clean_latex
from app.solver.parser import parse_math_expression
from app.schemas import Step, SolutionResult

class LinearSolver(BaseSolver):
    def can_solve(self, expr_str: str, parsed_expr: Any = None) -> bool:
        clean = expr_str.replace(" ", "").lower()
        has_squared = bool(re.search(r'([a-zA-Z])(\^2|\*\*2|²)', clean))
        is_calculus = (
            "diff" in clean or "int" in clean or "d/dx" in clean or "\\int" in clean or
            "d}{dx}" in clean or "d}{dy}" in clean or clean.startswith("d(") or clean.startswith("int(")
        )
        is_trig = any(fn in clean for fn in ["sin", "cos", "tan", "sec", "csc", "cot"])
        return not has_squared and not is_calculus and not is_trig and ('=' in clean or bool(re.search(r'[a-zA-Z]', clean)))

    def solve(self, expr_str: str) -> SolutionResult:
        raw = expr_str.strip()
        
        clean_no_fn = re.sub(r'\\?[a-zA-Z]{3,}', '', raw)
        vars_found = list(set(re.findall(r'[a-zA-Z]', clean_no_fn)))
        vars_found = [v for v in vars_found if v not in ['e', 'i', 'd']]
        var_symbol = sp.Symbol(vars_found[0] if vars_found else 'x')

        if '=' in raw:
            parts = raw.split('=')
            lhs = parse_math_expression(parts[0])
            rhs = parse_math_expression(parts[1])
            original_eq = sp.Eq(lhs, rhs)
        else:
            lhs = parse_math_expression(raw)
            rhs = 0
            original_eq = sp.Eq(lhs, rhs)

        steps: List[Step] = []
        step_idx = 1

        # Step 1: Expand both sides
        lhs_expanded = sp.expand(lhs)
        rhs_expanded = sp.expand(rhs)
        step1_eq = sp.Eq(lhs_expanded, rhs_expanded)
        
        steps.append(Step(
            step_number=step_idx,
            title="Expand Expressions",
            math_operation="Expand both sides",
            latex_before=clean_latex(original_eq),
            latex_after=clean_latex(step1_eq),
            rule_name="Distributive Property",
            explanation="Clear parentheses by distributing multiplying factors if needed."
        ))
        step_idx += 1

        # Step 2: Move variable terms to LHS and constants to RHS
        collected = sp.simplify(lhs_expanded - rhs_expanded)
        poly = sp.Poly(collected, var_symbol)
        
        if poly.degree() > 1:
            solution = sp.solve(collected, var_symbol)
            return SolutionResult(
                topic="algebra",
                subtopic="polynomial_equation",
                original_expression=expr_str,
                latex_formatted=clean_latex(original_eq),
                quick_answer=f"{var_symbol} = {solution}",
                quick_answer_latex=f"{sp.latex(var_symbol)} = {sp.latex(solution)}",
                summary_explanation=f"Solution found: {solution}",
                steps=steps,
                variables=[str(var_symbol)]
            )

        if poly.degree() == 1:
            coeffs = poly.all_coeffs()
            m = coeffs[0]
            b = coeffs[1] if len(coeffs) > 1 else 0
        elif poly.degree() == 0:
            m = 0
            b = poly.all_coeffs()[0] if poly.all_coeffs() else 0
        else:
            m = 0
            b = 0

        iso_eq = sp.Eq(m * var_symbol, -b)
        steps.append(Step(
            step_number=step_idx,
            title="Isolate Variable Term",
            math_operation=f"Collect ${sp.latex(var_symbol)}$ terms on left, constants on right",
            latex_after=clean_latex(iso_eq),
            rule_name="Addition / Subtraction Property of Equality",
            explanation=f"Subtract constant ${sp.latex(b)}$ from both sides so only ${sp.latex(m*var_symbol)}$ remains on the left side.",
            common_mistake_warning="⚠️ Common Mistake: When moving terms across the '=' sign, remember to flip their sign (+ becomes -, - becomes +)!"
        ))
        step_idx += 1

        # Step 3: Divide by coefficient m
        if m == 0:
            if b == 0:
                final_ans = "Infinitely many solutions (Identity)"
                ans_latex = "\\text{Infinitely many solutions } (\\forall " + sp.latex(var_symbol) + " \\in \\mathbb{R})"
            else:
                final_ans = "No solution (Inconsistent equation)"
                ans_latex = "\\emptyset \\text{ (No solution)}"
            steps.append(Step(
                step_number=step_idx,
                title="Evaluate Solution",
                math_operation="Check consistency",
                latex_after=ans_latex,
                rule_name="Equation Analysis",
                explanation=f"Since the coefficient of ${sp.latex(var_symbol)}$ is 0, the equation reduces to ${sp.latex(b)} = 0$."
            ))
        else:
            final_root = sp.Rational(-b, m) if isinstance(b, (int, sp.Integer)) and isinstance(m, (int, sp.Integer)) else -b / m
            ans_latex = f"{sp.latex(var_symbol)} = {sp.latex(final_root)}"
            final_ans = f"{var_symbol} = {final_root}"
            
            steps.append(Step(
                step_number=step_idx,
                title="Divide by Leading Coefficient",
                math_operation=f"Divide both sides by ${sp.latex(m)}$",
                latex_before=f"{sp.latex(var_symbol)} = \\frac{{{sp.latex(-b)}}}{{{sp.latex(m)}}}",
                latex_after=ans_latex,
                rule_name="Division Property of Equality",
                explanation=f"Divide both sides by ${sp.latex(m)}$ to isolate ${sp.latex(var_symbol)}$.",
                tip="Check your answer by plugging it back into the original equation!"
            ))

        return SolutionResult(
            topic="algebra",
            subtopic="linear_equation",
            original_expression=expr_str,
            latex_formatted=clean_latex(original_eq),
            quick_answer=final_ans,
            quick_answer_latex=ans_latex,
            summary_explanation=f"Linear equation simplified and isolated. Solution: {final_ans}.",
            steps=steps,
            variables=[str(var_symbol)]
        )
