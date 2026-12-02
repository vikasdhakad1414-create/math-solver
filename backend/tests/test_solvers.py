import pytest
import sys
import os

sys.path.append(os.path.join(os.path.dirname(__file__), ".."))

from app.solver.engine import engine
from app.solver.quadratic import QuadraticSolver
from app.solver.linear import LinearSolver
from app.solver.calculus import CalculusSolver
from app.solver.trigonometry import TrigonometrySolver

def test_quadratic_solver_two_real_roots():
    solver = QuadraticSolver()
    assert solver.can_solve("x^2 - 5x + 6 = 0")
    result = solver.solve("x^2 - 5x + 6 = 0")
    assert result.topic == "algebra"
    assert "2" in result.quick_answer and "3" in result.quick_answer
    assert len(result.steps) >= 4
    # Check that common mistake flag or tips are present
    step_titles = [s.title for s in result.steps]
    assert any("Discriminant" in t for t in step_titles)
    assert any("Formula" in t for t in step_titles)

def test_quadratic_solver_negative_b_mistake_warning():
    solver = QuadraticSolver()
    result = solver.solve("x^2 - 6x + 9 = 0")
    # b is -6, should alert student about negative sign squaring
    has_warning = any(s.common_mistake_warning is not None for s in result.steps)
    assert has_warning

def test_linear_solver():
    solver = LinearSolver()
    assert solver.can_solve("3x + 7 = 22")
    result = solver.solve("3x + 7 = 22")
    assert result.topic == "algebra"
    assert "5" in result.quick_answer

def test_calculus_derivative():
    solver = CalculusSolver()
    assert solver.can_solve("d/dx (x^3 - 4x + 5)")
    result = solver.solve("d/dx (x^3 - 4x + 5)")
    assert result.topic == "calculus"
    assert "3*x**2 - 4" in result.quick_answer or "3*x^2 - 4" in result.quick_answer or "3*x**2" in result.quick_answer

def test_calculus_integral():
    solver = CalculusSolver()
    assert solver.can_solve("integrate(3*x^2 + 2*x)")
    result = solver.solve("integrate(3*x^2 + 2*x)")
    assert result.topic == "calculus"
    assert "+ C" in result.quick_answer

def test_solve_engine_dispatcher():
    res_quad = engine.solve("x^2 - 4 = 0")
    assert res_quad.subtopic == "quadratic_equation"
    
    res_lin = engine.solve("2x + 6 = 0")
    assert res_lin.subtopic == "linear_equation"

def test_trigonometry_solver_with_latex():
    solver = TrigonometrySolver()
    assert solver.can_solve(r"\sin(x) = \frac{1}{2}")
    result = solver.solve(r"\sin(x) = \frac{1}{2}")
    assert result.topic == "trigonometry"
    assert "pi/6" in result.quick_answer

def test_calculus_derivative_with_latex():
    result = engine.solve(r"\frac{d}{dx}\left(x^3 - 4x + 5\right)")
    assert result.topic == "calculus"
    assert "3*x**2 - 4" in result.quick_answer

def test_calculus_integral_with_latex():
    result = engine.solve(r"\int (3x^2 + 2x)\,dx")
    assert result.topic == "calculus"
    assert "+ C" in result.quick_answer
    assert "x**3" in result.quick_answer

def test_quadratic_complex_roots():
    result = engine.solve("x^2 + 2x + 5 = 0")
    assert result.topic == "algebra"
    assert "I" in result.quick_answer

