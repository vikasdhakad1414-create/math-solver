import re
import sympy as sp
from typing import Optional, List, Dict, Any
from app.solver.base import BaseSolver, clean_latex
from app.solver.parser import parse_math_expression
from app.schemas import Step, SolutionResult

class CalculusSolver(BaseSolver):
    def can_solve(self, expr_str: str, parsed_expr: Any = None) -> bool:
        clean = expr_str.replace(" ", "").lower()
        return (
            "diff" in clean or "d/dx" in clean or "derivative" in clean or
            "integrate" in clean or "int" in clean or "\\int" in clean or
            "d}{dx}" in clean or "d}{dy}" in clean or
            clean.startswith("d(") or clean.startswith("int(")
        )

    def _unwrap_outer_parens(self, s: str) -> str:
        s = s.strip()
        while s.startswith('(') and s.endswith(')'):
            depth = 0
            wraps = True
            for ch in s[:-1]:
                if ch == '(':
                    depth += 1
                elif ch == ')':
                    depth -= 1
                if depth == 0:
                    wraps = False
                    break
            if wraps:
                s = s[1:-1].strip()
            else:
                break
        return s

    def solve(self, expr_str: str) -> SolutionResult:
        raw = expr_str.strip()
        x = sp.Symbol('x')
        steps: List[Step] = []
        step_idx = 1

        is_integral = "integrate" in raw.lower() or "\\int" in raw or raw.lower().startswith("int")
        
        if is_integral:
            # Parse integrand
            integrand_str = raw
            integrand_str = re.sub(r'\\,\s*dx\s*$', '', integrand_str, flags=re.IGNORECASE)
            integrand_str = re.sub(r'\s*dx\s*$', '', integrand_str, flags=re.IGNORECASE)
            integrand_str = re.sub(r'^(integrate|int|\\int)\s*', '', integrand_str, flags=re.IGNORECASE).strip()
            integrand_str = self._unwrap_outer_parens(integrand_str)
            if not integrand_str.strip():
                integrand_str = "x^2"
            
            integrand = parse_math_expression(integrand_str)
            int_expr = sp.Integral(integrand, x)

            # Step 1: State Integral Problem
            steps.append(Step(
                step_number=step_idx,
                title="Identify Integrand",
                math_operation=f"Setup $\\int f(x) dx$",
                latex_after=sp.latex(int_expr),
                rule_name="Indefinite Integral Definition",
                explanation=f"We need to find the antiderivative of $f(x) = {sp.latex(integrand)}$ with respect to $x$."
            ))
            step_idx += 1

            # Step 2: Rules
            rule_name = "Integration Power Rule & Linearity"
            explanation = "Apply term-by-term integration: $\\int (u + v) dx = \\int u dx + \\int v dx$."
            if integrand.is_Add:
                explanation += " Integrate each term independently: " + ", ".join(f"$\\int ({sp.latex(arg)}) dx$" for arg in integrand.args)
            elif integrand.is_Pow:
                base, exp = integrand.as_base_exp()
                if base == x and exp != -1:
                    rule_name = "Power Rule for Integration"
                    explanation = f"Using $\\int x^n dx = \\frac{{x^{{n+1}}}}{{n+1}} + C$ where $n = {sp.latex(exp)}$."
            
            steps.append(Step(
                step_number=step_idx,
                title="Apply Integration Rules",
                math_operation="Compute antiderivatives per term",
                latex_after=f"\\int \\left({sp.latex(integrand)}\\right) dx",
                rule_name=rule_name,
                explanation=explanation,
                common_mistake_warning="⚠️ Common Mistake: Forgetting the constant of integration $+ C$ at the end of an indefinite integral!"
            ))
            step_idx += 1

            # Step 3: Result
            antiderivative = sp.integrate(integrand, x)
            final_latex = f"{sp.latex(antiderivative)} + C"
            
            steps.append(Step(
                step_number=step_idx,
                title="Add Constant of Integration",
                math_operation="Add $+ C$",
                latex_after=final_latex,
                rule_name="Constant of Integration",
                explanation=f"The family of antiderivatives is ${sp.latex(antiderivative)} + C$, where $C$ is any arbitrary real constant."
            ))

            return SolutionResult(
                topic="calculus",
                subtopic="indefinite_integral",
                original_expression=expr_str,
                latex_formatted=sp.latex(int_expr),
                quick_answer=f"{antiderivative} + C",
                quick_answer_latex=final_latex,
                summary_explanation=f"Evaluated antiderivative of ${sp.latex(integrand)}$. Result: ${final_latex}$.",
                steps=steps,
                variables=['x']
            )

        else:
            # Derivative calculation
            func_str = raw
            func_str = re.sub(r'\\left\s*([(\[{|])', r'\1', func_str)
            func_str = re.sub(r'\\right\s*([)\]}|])', r'\1', func_str)
            func_str = re.sub(r'\\frac\s*\{\s*d\s*\}\s*\{\s*dx\s*\}', '', func_str)
            func_str = re.sub(r'^(diff|d/dx|derivative)\s*', '', func_str, flags=re.IGNORECASE).strip()
            func_str = self._unwrap_outer_parens(func_str)
            if not func_str.strip():
                func_str = "x^3 - 4x + 5"
                
            func = parse_math_expression(func_str)
            deriv_expr = sp.Derivative(func, x)

            # Step 1: Identify Function
            steps.append(Step(
                step_number=step_idx,
                title="Identify Function to Differentiate",
                math_operation=f"Find $\\frac{{d}}{{dx}} \\left[{sp.latex(func)}\\right]$",
                latex_after=sp.latex(deriv_expr),
                rule_name="Derivative Definition",
                explanation=f"We want to compute the instantaneous rate of change of $f(x) = {sp.latex(func)}$ with respect to $x$."
            ))
            step_idx += 1

            # Step 2: Differentiate term by term
            term_steps = []
            if func.is_Add:
                for term in func.args:
                    d_term = sp.diff(term, x)
                    term_steps.append(f"\\frac{{d}}{{dx}}[{sp.latex(term)}] = {sp.latex(d_term)}")
                term_explanation = "Differentiate each term separately using the Sum Rule $\\frac{d}{dx}[u + v] = \\frac{du}{dx} + \\frac{dv}{dx}$:\n" + "\n".join(f"• ${ts}$" for ts in term_steps)
                rule_name = "Sum / Linearity Rule"
            else:
                rule_name = "Power / Elementary Derivative Rule"
                term_explanation = "Apply standard derivative rule: $\\frac{d}{dx}[x^n] = n x^{n-1}$."

            steps.append(Step(
                step_number=step_idx,
                title="Apply Differentiation Rules",
                math_operation="Apply Power and Linearity Rules",
                latex_after="\\text{Term-by-term differentiation}",
                rule_name=rule_name,
                explanation=term_explanation,
                common_mistake_warning="⚠️ Common Mistake: The derivative of a constant term (e.g. $+5$) is $0$, not the constant itself!"
            ))
            step_idx += 1

            # Step 3: Result
            derivative_result = sp.diff(func, x)
            steps.append(Step(
                step_number=step_idx,
                title="Combine & Simplify Derivative",
                math_operation="Group terms",
                latex_after=f"f'(x) = {sp.latex(derivative_result)}",
                rule_name="Algebraic Simplification",
                explanation=f"Combining all terms yields the simplified derivative $f'(x) = {sp.latex(derivative_result)}$."
            ))

            return SolutionResult(
                topic="calculus",
                subtopic="derivative",
                original_expression=expr_str,
                latex_formatted=sp.latex(deriv_expr),
                quick_answer=f"f'(x) = {derivative_result}",
                quick_answer_latex=f"f'(x) = {sp.latex(derivative_result)}",
                summary_explanation=f"Derivative of ${sp.latex(func)}$ computed as $f'(x) = {sp.latex(derivative_result)}$.",
                steps=steps,
                variables=['x']
            )
