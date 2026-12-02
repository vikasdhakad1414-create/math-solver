import random
import sympy as sp
from typing import Dict, Any, List
from app.schemas import SimilarProblemResponse

class ProblemGenerator:
    @staticmethod
    def generate_quadratic(difficulty: str = "medium") -> SimilarProblemResponse:
        x = sp.Symbol('x')
        if difficulty == "easy":
            # Factorable with integer roots
            r1 = random.randint(-5, 5)
            r2 = random.randint(-5, 5)
            poly = sp.expand((x - r1) * (x - r2))
            expr_str = f"{poly} = 0"
            hint = f"Try factoring by finding two numbers that multiply to {r1*r2} and add up to {-(r1+r2)}."
            summary = f"Roots are x = {r1}, x = {r2}"
        elif difficulty == "hard":
            # Non-monic quadratic with irrational or fraction roots
            a = random.choice([2, 3, 4, 5])
            b = random.randint(-7, 7)
            if b == 0: b = 3
            c = random.randint(-6, 6)
            if c == 0: c = -2
            poly = a*x**2 + b*x + c
            expr_str = f"{poly} = 0"
            hint = "Use the quadratic formula x = (-b ± √(b² - 4ac)) / (2a) and calculate Δ first."
            summary = f"Use quadratic formula with a={a}, b={b}, c={c}."
        else: # medium
            a = 1
            b = random.choice([-6, -4, -2, 2, 4, 6, 8])
            c = random.randint(-12, 12)
            poly = a*x**2 + b*x + c
            expr_str = f"{poly} = 0"
            hint = "Compute the discriminant Δ = b² - 4ac to see how many real roots exist."
            summary = f"Standard quadratic equation with a=1, b={b}, c={c}."

        eq = sp.sympify(expr_str.split("=")[0])
        return SimilarProblemResponse(
            problem_text=f"Solve for x: {expr_str}",
            latex=f"{sp.latex(eq)} = 0",
            topic="algebra",
            subtopic="quadratic_equation",
            difficulty=difficulty,
            hint=hint,
            solution_summary=summary
        )

    @staticmethod
    def generate_linear(difficulty: str = "medium") -> SimilarProblemResponse:
        x = sp.Symbol('x')
        if difficulty == "easy":
            m = random.choice([2, 3, 4, 5])
            b = random.randint(1, 10)
            target = random.randint(10, 30)
            expr_str = f"{m}*x + {b} = {target}"
            hint = f"Subtract {b} from both sides, then divide by {m}."
            summary = f"x = {sp.Rational(target - b, m)}"
        else:
            m1 = random.choice([2, 3, 4])
            m2 = random.choice([5, 6, 7])
            b1 = random.randint(-10, 10)
            b2 = random.randint(-10, 10)
            expr_str = f"{m1}*x + {b1} = {m2}*x + {b2}"
            hint = "Move all x terms to one side and constants to the other side."
            summary = f"Group x terms and isolate x."

        return SimilarProblemResponse(
            problem_text=f"Solve for x: {expr_str}",
            latex=expr_str.replace("*", ""),
            topic="algebra",
            subtopic="linear_equation",
            difficulty=difficulty,
            hint=hint,
            solution_summary=summary
        )

    @staticmethod
    def generate_calculus(difficulty: str = "medium") -> SimilarProblemResponse:
        calc_type = random.choice(["derivative", "integral"])
        x = sp.Symbol('x')
        
        if calc_type == "derivative":
            n = random.randint(2, 4)
            c1 = random.randint(2, 5)
            c2 = random.randint(1, 9)
            expr = c1 * x**n - c2 * x + random.randint(1, 10)
            problem_str = f"d/dx ({expr})"
            latex = f"\\frac{{d}}{{dx}}\\left({sp.latex(expr)}\\right)"
            hint = "Apply the power rule d/dx [x^n] = n*x^(n-1) to each term."
            summary = f"Derivative of {expr}"
            subtopic = "derivative"
        else:
            n = random.randint(1, 3)
            c = random.randint(2, 6)
            expr = c * x**n + random.randint(1, 5)
            problem_str = f"int ({expr}) dx"
            latex = f"\\int \\left({sp.latex(expr)}\\right) dx"
            hint = "Apply the integration power rule ∫ x^n dx = (x^(n+1))/(n+1) and don't forget + C!"
            summary = f"Indefinite integral of {expr}"
            subtopic = "indefinite_integral"

        return SimilarProblemResponse(
            problem_text=f"Evaluate: {problem_str}",
            latex=latex,
            topic="calculus",
            subtopic=subtopic,
            difficulty=difficulty,
            hint=hint,
            solution_summary=summary
        )

    @staticmethod
    def generate_trigonometry(difficulty: str = "medium") -> SimilarProblemResponse:
        func = random.choice(["sin", "cos", "tan"])
        val_map = {
            "sin": ["0", "1/2", "\\frac{\\sqrt{2}}{2}", "\\frac{\\sqrt{3}}{2}", "1"],
            "cos": ["0", "1/2", "\\frac{\\sqrt{2}}{2}", "\\frac{\\sqrt{3}}{2}", "1"],
            "tan": ["0", "1", "\\sqrt{3}"]
        }
        val = random.choice(val_map[func])
        latex = f"\\{func}(x) = {val}"
        return SimilarProblemResponse(
            problem_text=f"Solve for x in [0, 2pi): {func}(x) = {val}",
            latex=latex,
            topic="trigonometry",
            subtopic="trig_equation",
            difficulty=difficulty,
            hint=f"Refer to the unit circle for where {func}(x) = {val}.",
            solution_summary=f"Find standard angles in [0, 2π) where {func}(x) = {val}."
        )

    @classmethod
    def generate(cls, topic: str, subtopic: str = None, difficulty: str = "medium") -> SimilarProblemResponse:
        topic_lower = topic.lower()
        if "quad" in topic_lower or (subtopic and "quad" in subtopic.lower()):
            return cls.generate_quadratic(difficulty)
        elif "calc" in topic_lower or (subtopic and ("deriv" in subtopic.lower() or "int" in subtopic.lower())):
            return cls.generate_calculus(difficulty)
        elif "trig" in topic_lower:
            return cls.generate_trigonometry(difficulty)
        elif "lin" in topic_lower:
            return cls.generate_linear(difficulty)
        else:
            # Default to quadratic
            return cls.generate_quadratic(difficulty)
