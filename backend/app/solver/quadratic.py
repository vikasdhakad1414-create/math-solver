import re
import sympy as sp
from typing import Optional, List, Dict, Any
from app.solver.base import BaseSolver, clean_latex
from app.solver.parser import parse_math_expression
from app.schemas import Step, SolutionResult

class QuadraticSolver(BaseSolver):
    def can_solve(self, expr_str: str, parsed_expr: Any = None) -> bool:
        clean = expr_str.replace(" ", "").lower()
        has_squared = bool(re.search(r'([a-zA-Z])(\^2|\*\*2|²)', clean))
        is_calculus = "diff" in clean or "int" in clean or "d/dx" in clean or "\\int" in clean
        return has_squared and not is_calculus

    def _normalize_input(self, expr_str: str) -> tuple[sp.Eq, sp.Symbol]:
        raw = expr_str.strip()
        # Find primary variable
        clean_no_fn = re.sub(r'\\?[a-zA-Z]{3,}', '', raw)
        vars_found = list(set(re.findall(r'[a-zA-Z]', clean_no_fn)))
        vars_found = [v for v in vars_found if v not in ['e', 'i', 'd']]
        var_symbol = sp.Symbol(vars_found[0] if vars_found else 'x')

        if '=' in raw:
            parts = raw.split('=')
            lhs = parse_math_expression(parts[0])
            rhs = parse_math_expression(parts[1])
            eq = sp.Eq(lhs, rhs)
        else:
            lhs = parse_math_expression(raw)
            eq = sp.Eq(lhs, 0)
            
        return eq, var_symbol

    def solve(self, expr_str: str) -> SolutionResult:
        eq, x = self._normalize_input(expr_str)
        lhs_minus_rhs = sp.simplify(eq.lhs - eq.rhs)
        poly = sp.Poly(lhs_minus_rhs, x)
        
        if poly.degree() != 2:
            roots = sp.solve(lhs_minus_rhs, x)
            return SolutionResult(
                topic="algebra",
                subtopic="polynomial_equation",
                original_expression=expr_str,
                latex_formatted=clean_latex(eq),
                quick_answer=f"{x} = {', '.join(str(r) for r in roots)}",
                quick_answer_latex=f"{sp.latex(x)} = " + ", ".join(sp.latex(r) for r in roots),
                summary_explanation="Solved by polynomial root finding.",
                steps=[
                    Step(
                        step_number=1,
                        title="Solve Expression",
                        math_operation="Solve for " + str(x),
                        latex_after=f"{sp.latex(x)} = " + ", ".join(sp.latex(r) for r in roots),
                        rule_name="Algebraic Root Finding",
                        explanation="Rearrange the equation and compute the roots."
                    )
                ],
                variables=[str(x)]
            )

        coeffs = poly.all_coeffs()
        a = coeffs[0]
        b = coeffs[1]
        c = coeffs[2]

        steps: List[Step] = []
        step_idx = 1

        # Step 1: Write in Standard Form ax^2 + bx + c = 0
        standard_eq = sp.Eq(a*x**2 + b*x + c, 0)
        steps.append(Step(
            step_number=step_idx,
            title="Convert to Standard Form",
            math_operation=f"Rearrange into $ax^2 + bx + c = 0$",
            latex_before=clean_latex(eq),
            latex_after=clean_latex(standard_eq),
            rule_name="Standard Quadratic Form",
            explanation="We move all terms to the left-hand side so the equation equals zero. This allows us to clearly identify the quadratic coefficients $a$, $b$, and $c$.",
            tip="Ensure all terms are on one side before matching coefficients!"
        ))
        step_idx += 1

        # Step 2: Identify Coefficients
        steps.append(Step(
            step_number=step_idx,
            title="Identify Coefficients",
            math_operation="Extract $a$, $b$, and $c$",
            latex_after=f"a = {sp.latex(a)}, \\quad b = {sp.latex(b)}, \\quad c = {sp.latex(c)}",
            rule_name="Coefficient Extraction",
            explanation=f"Comparing ${sp.latex(standard_eq)}$ to $ax^2 + bx + c = 0$, we have $a = {sp.latex(a)}$, $b = {sp.latex(b)}$, and $c = {sp.latex(c)}$.",
            common_mistake_warning="⚠️ Common Mistake: Pay close attention to negative signs! If a term is $-5x$, then $b = -5$, not $+5$." if (b < 0 or c < 0 or a < 0) else None
        ))
        step_idx += 1

        # Step 3: Compute Discriminant
        discriminant_val = b**2 - 4*a*c
        delta_str = f"\\Delta = b^2 - 4ac = ({sp.latex(b)})^2 - 4({sp.latex(a)})({sp.latex(c)}) = {sp.latex(discriminant_val)}"
        
        if discriminant_val > 0:
            disc_nature = "Since $\\Delta > 0$, the quadratic equation has **two distinct real roots**."
        elif discriminant_val == 0:
            disc_nature = "Since $\\Delta = 0$, the quadratic equation has **one repeated real root** (a double root)."
        else:
            disc_nature = "Since $\\Delta < 0$, the quadratic equation has **two complex conjugate roots** (no real solutions)."

        steps.append(Step(
            step_number=step_idx,
            title="Calculate Discriminant ($\\Delta$)",
            math_operation="Evaluate $\\Delta = b^2 - 4ac$",
            latex_after=delta_str,
            rule_name="Quadratic Discriminant Theorem",
            explanation=f"The discriminant tells us the number and nature of roots before doing the full calculation. {disc_nature}",
            common_mistake_warning="⚠️ Common Mistake: When squaring a negative number like $(-3)^2$, the result is $+9$, not $-9$! Always use parentheses around negative bases." if b < 0 else None
        ))
        step_idx += 1

        # Step 4: Apply Quadratic Formula
        formula_latex = f"{sp.latex(x)} = \\frac{{-b \\pm \\sqrt{{\\Delta}}}}{{2a}}"
        subst_latex = f"{sp.latex(x)} = \\frac{{-({sp.latex(b)}) \\pm \\sqrt{{{sp.latex(discriminant_val)}}}}}{{2({sp.latex(a)})}}"
        
        steps.append(Step(
            step_number=step_idx,
            title="Apply Quadratic Formula",
            math_operation="Substitute $a, b, \\Delta$ into formula",
            latex_before=formula_latex,
            latex_after=subst_latex,
            rule_name="Quadratic Formula",
            explanation="The Quadratic Formula works universally for all quadratic equations $ax^2 + bx + c = 0$.",
            common_mistake_warning="⚠️ Common Mistake: Don't forget that the fraction line goes under the ENTIRE numerator $-b \\pm \\sqrt{\\Delta}$, not just under the square root!"
        ))
        step_idx += 1

        # Step 5: Solve for the roots
        sqrt_disc = sp.sqrt(discriminant_val)
        root1 = sp.simplify((-b + sqrt_disc) / (2*a))
        root2 = sp.simplify((-b - sqrt_disc) / (2*a))

        if discriminant_val == 0:
            solution_latex = f"{sp.latex(x)} = {sp.latex(root1)}"
            quick_ans = f"{x} = {root1}"
            quick_latex = f"{sp.latex(x)} = {sp.latex(root1)}"
            explanation_roots = f"Simplifying the numerator $-({sp.latex(b)}) \\pm 0 = {sp.latex(-b)}$ and dividing by $2({sp.latex(a)}) = {sp.latex(2*a)}$ gives the single root ${sp.latex(root1)}$."
        else:
            solution_latex = f"{sp.latex(x)}_1 = {sp.latex(root1)}, \\quad {sp.latex(x)}_2 = {sp.latex(root2)}"
            quick_ans = f"{x} = {root1}, {root2}"
            quick_latex = f"{sp.latex(x)} = \\left\\{{ {sp.latex(root1)},\\ {sp.latex(root2)} \\right\\}}"
            explanation_roots = (
                f"Splitting into the two $\\pm$ cases gives:\n"
                f"• Positive branch: ${sp.latex(x)}_1 = \\frac{{{-b} + \\sqrt{{{sp.latex(discriminant_val)}}}}}{{{2*a}}} = {sp.latex(root1)}$\n"
                f"• Negative branch: ${sp.latex(x)}_2 = \\frac{{{-b} - \\sqrt{{{sp.latex(discriminant_val)}}}}}{{{2*a}}} = {sp.latex(root2)}$"
            )

        steps.append(Step(
            step_number=step_idx,
            title="Simplify and Extract Roots",
            math_operation="Simplify radical and evaluate $\\pm$",
            latex_after=solution_latex,
            rule_name="Arithmetic Simplification",
            explanation=explanation_roots
        ))
        step_idx += 1

        # Step 6: Parabola Vertex & Characteristics
        h = sp.Rational(-b, 2*a) if isinstance(a, (int, sp.Integer)) and isinstance(b, (int, sp.Integer)) else -b / (2*a)
        k = sp.simplify(a*h**2 + b*h + c)
        direction = "opens upward (minimum point)" if a > 0 else "opens downward (maximum point)"
        
        steps.append(Step(
            step_number=step_idx,
            title="Geometric Intuition & Vertex",
            math_operation=f"Vertex $(h, k) = (\\frac{{-b}}{{2a}}, f(h))$",
            latex_after=f"\\text{{Vertex: }} \\left({sp.latex(h)}, {sp.latex(k)}\\right), \\quad \\text{{Axis of Symmetry: }} {sp.latex(x)} = {sp.latex(h)}",
            rule_name="Parabola Vertex Formula",
            explanation=f"Graphically, $y = {sp.latex(a*x**2 + b*x + c)}$ is a parabola that {direction}. The roots represent where this parabola crosses the horizontal axis $y=0$."
        ))

        # Safe real float conversions for graph
        try:
            r1_float = float(sp.N(root1).as_real_imag()[0]) if discriminant_val >= 0 else None
            r2_float = float(sp.N(root2).as_real_imag()[0]) if discriminant_val >= 0 else None
            graph_data = {
                "type": "quadratic",
                "a": float(a),
                "b": float(b),
                "c": float(c),
                "vertex": [float(sp.N(h)), float(sp.N(k))],
                "roots": [r for r in [r1_float, r2_float] if r is not None]
            }
        except Exception:
            graph_data = None

        return SolutionResult(
            topic="algebra",
            subtopic="quadratic_equation",
            original_expression=expr_str,
            latex_formatted=clean_latex(standard_eq),
            quick_answer=quick_ans,
            quick_answer_latex=quick_latex,
            summary_explanation=f"Quadratic equation solved via discriminant ($\\Delta = {sp.latex(discriminant_val)}$) and quadratic formula. Roots: {quick_ans}.",
            steps=steps,
            graph_data=graph_data,
            variables=[str(x)]
        )
