import re
import sympy as sp
from sympy.parsing.sympy_parser import (
    parse_expr,
    standard_transformations,
    implicit_multiplication_application,
    convert_xor,
    function_exponentiation
)

TRANSFORMATIONS = standard_transformations + (
    implicit_multiplication_application,
    convert_xor,
    function_exponentiation,
)

def latex_to_clean_math(s: str) -> str:
    """
    Normalizes LaTeX and mathematical notation to valid SymPy-parsable string syntax.
    Handles nested \\frac, \\sqrt, trig functions, powers, Unicode symbols, and differentials.
    """
    clean = s.strip()
    
    # Delimiters and math markers
    clean = clean.replace("$$", "").replace("$", "")
    clean = re.sub(r'\\left\s*([(\[{|])', r'\1', clean)
    clean = re.sub(r'\\right\s*([)\]}|])', r'\1', clean)
    
    # Spacing and punctuation
    clean = clean.replace(r'\,', ' ').replace(r'\;', ' ').replace(r'\:', ' ').replace(r'\!', '')
    clean = clean.replace(r'\quad', ' ').replace(r'\qquad', ' ')
    
    # Operators and Unicode equivalents
    clean = clean.replace('−', '-').replace('–', '-').replace('—', '-')
    clean = clean.replace('×', '*').replace(r'\cdot', '*').replace(r'\times', '*').replace(r'\div', '/')
    clean = clean.replace('²', '^2').replace('³', '^3')

    # Convert differentials in LaTeX
    clean = re.sub(r'\\frac\s*\{\s*d\s*\}\s*\{\s*dx\s*\}', 'd/dx ', clean)
    clean = re.sub(r'\\frac\s*\{\s*d\s*\}\s*\{\s*dy\s*\}', 'd/dy ', clean)
    clean = re.sub(r'\\frac\s*\{\s*d\s*\}\s*\{\s*dt\s*\}', 'd/dt ', clean)

    # Convert \\frac{num}{den} to ((num)/(den)) recursively
    while r'\frac' in clean:
        m = re.search(r'\\frac\s*\{', clean)
        if not m:
            break
        start = m.start()
        # Find matching brace for numerator
        brace_count = 0
        num_start = m.end() - 1
        num_end = -1
        for i in range(num_start, len(clean)):
            if clean[i] == '{':
                brace_count += 1
            elif clean[i] == '}':
                brace_count -= 1
                if brace_count == 0:
                    num_end = i
                    break
        if num_end == -1:
            break
            
        # Find matching brace for denominator
        rem = clean[num_end + 1:]
        m2 = re.search(r'^\s*\{', rem)
        if not m2:
            break
        den_start = num_end + 1 + m2.end() - 1
        brace_count = 0
        den_end = -1
        for i in range(den_start, len(clean)):
            if clean[i] == '{':
                brace_count += 1
            elif clean[i] == '}':
                brace_count -= 1
                if brace_count == 0:
                    den_end = i
                    break
        if den_end == -1:
            break
            
        num = clean[num_start + 1:num_end]
        den = clean[den_start + 1:den_end]
        clean = clean[:start] + f'(({num})/({den}))' + clean[den_end + 1:]

    # Convert \\sqrt{arg} to sqrt(arg)
    while r'\sqrt' in clean:
        m = re.search(r'\\sqrt\s*\{', clean)
        if not m:
            break
        start = m.start()
        brace_count = 0
        arg_start = m.end() - 1
        arg_end = -1
        for i in range(arg_start, len(clean)):
            if clean[i] == '{':
                brace_count += 1
            elif clean[i] == '}':
                brace_count -= 1
                if brace_count == 0:
                    arg_end = i
                    break
        if arg_end == -1:
            break
        arg = clean[arg_start + 1:arg_end]
        clean = clean[:start] + f'sqrt({arg})' + clean[arg_end + 1:]

    # Strip backslash from standard functions and constants
    for fn in [
        'sin', 'cos', 'tan', 'sec', 'csc', 'cot',
        'arcsin', 'arccos', 'arctan', 'sinh', 'cosh', 'tanh',
        'ln', 'log', 'exp', 'pi', 'theta', 'alpha', 'beta'
    ]:
        clean = re.sub(r'\\' + fn + r'\b', fn, clean)

    # Integral symbol
    clean = clean.replace(r'\int', 'integrate')

    # Exponents in braces: ^{...} -> **(...)
    clean = re.sub(r'\^\{([^}]+)\}', r'**(\1)', clean)
    clean = clean.replace('^', '**')

    # Remove any leftover lone backslashes preceding words
    clean = re.sub(r'\\([a-zA-Z]+)', r'\1', clean)

    return clean.strip()

def parse_math_expression(expr_str: str) -> sp.Expr:
    """
    Parses a math string into a SymPy expression handling implicit multiplication (e.g. 5x),
    powers (^ to **), LaTeX fractions, trigonometric functions, etc.
    """
    clean = latex_to_clean_math(expr_str)
    return parse_expr(clean, transformations=TRANSFORMATIONS)

