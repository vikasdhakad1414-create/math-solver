#!/usr/bin/env python3
"""Build a presentation deck for the MathSolver final-year project.

Slide 5 = System Architecture & Pipeline (focal slide)
Last slide = Thank You page (focal slide)
All slides are styled with the project's warm graph-paper + marigold theme.
"""
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.ns import qn

# ---------- Theme palette ----------
NAVY     = RGBColor(0x1F, 0x2A, 0x44)   # deep slate blue
NAVY2    = RGBColor(0x2A, 0x39, 0x5C)
MARIGOLD = RGBColor(0xE8, 0x9B, 0x3C)   # primary accent
GOLD     = RGBColor(0xF4, 0xB4, 0x2A)
CREAM    = RGBColor(0xFB, 0xF6, 0xEC)   # page background
CARD     = RGBColor(0xFF, 0xFD, 0xF7)   # light card
TEAL     = RGBColor(0x2E, 0x7D, 0x8A)
GREY     = RGBColor(0x4A, 0x4A, 0x4A)
WHITE    = RGBColor(0xFF, 0xFF, 0xFF)
LIGHTGREY= RGBColor(0x9A, 0x9A, 0x9A)

EMU_W, EMU_H = Inches(13.333), Inches(7.5)

prs = Presentation()
prs.slide_width = EMU_W
prs.slide_height = EMU_H
BLANK = prs.slide_layouts[6]

# ---------- helpers ----------
def slide():
    return prs.slides.add_slide(BLANK)

def bg(s, color):
    sh = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, EMU_W, EMU_H)
    sh.fill.solid(); sh.fill.fore_color.rgb = color
    sh.line.fill.background()
    sh.shadow.inherit = False
    # send to back
    sp = sh._element
    sp.getparent().remove(sp)
    s.shapes._spTree.insert(2, sp)
    return sh

def rect(s, x, y, w, h, fill=None, line=None, line_w=1.0, shape=MSO_SHAPE.RECTANGLE):
    sh = s.shapes.add_shape(shape, x, y, w, h)
    if fill is None:
        sh.fill.background()
    else:
        sh.fill.solid(); sh.fill.fore_color.rgb = fill
    if line is None:
        sh.line.fill.background()
    else:
        sh.line.color.rgb = line; sh.line.width = Pt(line_w)
    sh.shadow.inherit = False
    return sh

def txt(s, x, y, w, h, lines, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP):
    """lines: list of dicts {text,size,color,bold,italic,space_after,bullet,font}"""
    tb = s.shapes.add_textbox(x, y, w, h)
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = Pt(2); tf.margin_right = Pt(2)
    tf.margin_top = Pt(1); tf.margin_bottom = Pt(1)
    first = True
    for ln in lines:
        p = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        p.alignment = ln.get("align", align)
        if ln.get("space_after") is not None:
            p.space_after = Pt(ln["space_after"])
        if ln.get("space_before") is not None:
            p.space_before = Pt(ln["space_before"])
        runs = ln["text"] if isinstance(ln["text"], list) else [ln]
        for r in runs:
            run = p.add_run()
            run.text = r["text"]
            run.font.size = Pt(r.get("size", ln.get("size", 18)))
            run.font.bold = r.get("bold", ln.get("bold", False))
            run.font.italic = r.get("italic", ln.get("italic", False))
            run.font.color.rgb = r.get("color", ln.get("color", GREY))
            run.font.name = r.get("font", ln.get("font", "Calibri"))
    return tb

def title_bar(s, title, kicker=None):
    rect(s, 0, 0, EMU_W, Inches(1.15), fill=NAVY)
    rect(s, 0, Inches(1.15), EMU_W, Inches(0.07), fill=MARIGOLD)
    txt(s, Inches(0.6), Inches(0.18), Inches(12.1), Inches(0.95),
        ([{"text": kicker, "size": 13, "color": MARIGOLD, "bold": True}] if kicker else []) +
        [{"text": title, "size": 28, "color": WHITE, "bold": True}],
        anchor=MSO_ANCHOR.MIDDLE)

def footer(s, n):
    txt(s, Inches(0.6), Inches(7.05), Inches(8), Inches(0.35),
        [{"text": "MathSolver  ·  Step-by-Step AI Math Tutor", "size": 10, "color": LIGHTGREY}])
    txt(s, Inches(11.6), Inches(7.05), Inches(1.2), Inches(0.35),
        [{"text": str(n), "size": 11, "color": LIGHTGREY, "bold": True}], align=PP_ALIGN.RIGHT)

def arrow(s, x, y, w, h, color=MARIGOLD, direction="right"):
    shapes = {
        "right": MSO_SHAPE.RIGHT_ARROW,
        "down": MSO_SHAPE.DOWN_ARROW,
        "left": MSO_SHAPE.LEFT_ARROW,
    }
    sh = s.shapes.add_shape(shapes[direction], x, y, w, h)
    sh.fill.solid(); sh.fill.fore_color.rgb = color
    sh.line.fill.background()
    sh.shadow.inherit = False
    return sh

# ============================================================
# SLIDE 1 — TITLE
# ============================================================
s = slide()
bg(s, NAVY)
# decorative marigold band
rect(s, 0, Inches(5.05), EMU_W, Inches(0.09), fill=MARIGOLD)
rect(s, 0, Inches(5.14), EMU_W, Inches(0.04), fill=GOLD)
# big math glyph watermark
txt(s, Inches(8.4), Inches(-0.6), Inches(5), Inches(4),
    [{"text": "∑  ∫  x²", "size": 120, "color": NAVY2, "bold": True}])
txt(s, Inches(0.9), Inches(1.7), Inches(11), Inches(1.6),
    [{"text": "📐  MathSolver", "size": 54, "color": WHITE, "bold": True},
     {"text": "Step-by-Step AI Math Tutor", "size": 26, "color": MARIGOLD, "bold": True}])
txt(s, Inches(0.95), Inches(3.5), Inches(11), Inches(1.2),
    [{"text": "A full-stack web application that turns photographed or handwritten math problems "
              "into clear, pedagogical step-by-step solutions with common-mistake prevention.",
      "size": 16, "color": RGBColor(0xD7,0xDE,0xEC)}])
txt(s, Inches(0.95), Inches(5.45), Inches(11), Inches(1.3),
    [{"text": "Final Year Project  ·  FYP Defense Presentation", "size": 15, "color": WHITE, "bold": True},
     {"text": "Submitted by:  Vikas Dhakad", "size": 14, "color": RGBColor(0xBF,0xC8,0xDB), "space_before": 4}])

# ============================================================
# SLIDE 2 — PROJECT OVERVIEW
# ============================================================
s = slide()
bg(s, CREAM)
title_bar(s, "Project Overview", "01 · INTRODUCTION")
cards = [
    ("🎯 The Core Idea",
     "Students struggle not with the final answer, but with the intermediate "
     "transformations and reasoning behind each step."),
    ("🧠 What It Does",
     "Captures or sketches an equation, reads it with OCR, then solves it "
     "symbolically and explains every step in plain language."),
    ("⚠️ What Makes It Different",
     "Flags common mistakes (sign flips, missing +C, bracket errors) and "
     "generates similar practice problems."),
]
cw, ch, gap = Inches(3.85), Inches(3.5), Inches(0.45)
x0 = Inches(0.6); y0 = Inches(1.7)
for i, (h, b) in enumerate(cards):
    x = x0 + i * (cw + gap)
    rect(s, x, y0, cw, ch, fill=CARD, line=MARIGOLD, line_w=1.5)
    rect(s, x, y0, cw, Inches(0.12), fill=MARIGOLD)
    txt(s, x + Inches(0.2), y0 + Inches(0.35), cw - Inches(0.4), Inches(0.9),
        [{"text": h, "size": 19, "color": NAVY, "bold": True}])
    txt(s, x + Inches(0.2), y0 + Inches(1.35), cw - Inches(0.4), Inches(2.0),
        [{"text": b, "size": 15, "color": GREY}])
txt(s, Inches(0.6), Inches(5.5), Inches(12.1), Inches(1.2),
    [{"text": [
        {"text": "Outcome:  ", "size": 16, "color": MARIGOLD, "bold": True},
        {"text": "A student-friendly tutor that teaches the “why” behind every step — "
                 "algebra, calculus, and trigonometry — inside a warm, notebook-themed interface.",
         "size": 16, "color": GREY}]}])
footer(s, 2)

# ============================================================
# SLIDE 3 — PROBLEM STATEMENT & OBJECTIVES
# ============================================================
s = slide()
bg(s, CREAM)
title_bar(s, "Problem Statement & Objectives", "02 · MOTIVATION")
# Problem column
rect(s, Inches(0.6), Inches(1.7), Inches(5.8), Inches(4.9), fill=CARD, line=NAVY, line_w=1.25)
rect(s, Inches(0.6), Inches(1.7), Inches(5.8), Inches(0.55), fill=NAVY)
txt(s, Inches(0.8), Inches(1.78), Inches(5.4), Inches(0.45),
    [{"text": "❌ The Problem", "size": 17, "color": WHITE, "bold": True}], anchor=MSO_ANCHOR.MIDDLE)
txt(s, Inches(0.85), Inches(2.45), Inches(5.3), Inches(4.0),
    [{"text": "• Calculators give an answer but no understanding.", "size": 14, "color": GREY, "space_after": 10},
     {"text": "• Handwritten work is hard to digitize accurately.", "size": 14, "color": GREY, "space_after": 10},
     {"text": "• Students repeat the same conceptual mistakes.", "size": 14, "color": GREY, "space_after": 10},
     {"text": "• Generic tools don't explain the reasoning behind a step.", "size": 14, "color": GREY}])
# Objective column
rect(s, Inches(6.9), Inches(1.7), Inches(5.8), Inches(4.9), fill=CARD, line=MARIGOLD, line_w=1.25)
rect(s, Inches(6.9), Inches(1.7), Inches(5.8), Inches(0.55), fill=MARIGOLD)
txt(s, Inches(7.1), Inches(1.78), Inches(5.4), Inches(0.45),
    [{"text": "✅ Our Objectives", "size": 17, "color": WHITE, "bold": True}], anchor=MSO_ANCHOR.MIDDLE)
txt(s, Inches(7.15), Inches(2.45), Inches(5.3), Inches(4.0),
    [{"text": "1. Accurate capture of photos & handwriting.", "size": 14, "color": GREY, "space_after": 9},
     {"text": "2. A human-in-the-loop verification step.", "size": 14, "color": GREY, "space_after": 9},
     {"text": "3. Exact symbolic solving with SymPy.", "size": 14, "color": GREY, "space_after": 9},
     {"text": "4. Pedagogical, rule-named step explanations.", "size": 14, "color": GREY, "space_after": 9},
     {"text": "5. Proactive common-mistake prevention.", "size": 14, "color": GREY, "space_after": 9},
     {"text": "6. Adaptive practice & a friendly notebook UI.", "size": 14, "color": GREY}])
footer(s, 3)

# ============================================================
# SLIDE 4 — KEY FEATURES
# ============================================================
s = slide()
bg(s, CREAM)
title_bar(s, "Key Features", "03 · WHAT IT OFFERS")
feats = [
    ("📷 OCR Capture", "Camera, upload, or drawing canvas"),
    ("✏️ Verify & Edit", "Live KaTeX preview + symbol palette"),
    ("🧮 Symbolic Engine", "SymPy: algebra, calculus, trig"),
    ("📚 Step Teaching", "Rule names + the “why” per step"),
    ("⚠️ Mistake Flags", "Common-error warnings built in"),
    ("🔁 Similar Practice", "Auto-generated companion problems"),
]
cols, rows = 3, 2
cw, ch = Inches(3.85), Inches(2.05)
gx, gy = Inches(0.45), Inches(0.45)
x0, y0 = Inches(0.6), Inches(1.65)
for idx, (h, b) in enumerate(feats):
    r, c = divmod(idx, cols)
    x = x0 + c * (cw + gx)
    y = y0 + r * (ch + gy)
    rect(s, x, y, cw, ch, fill=CARD, line=MARIGOLD, line_w=1.25)
    rect(s, x, y, Inches(0.13), ch, fill=MARIGOLD)
    txt(s, x + Inches(0.3), y + Inches(0.2), cw - Inches(0.5), Inches(0.7),
        [{"text": h, "size": 18, "color": NAVY, "bold": True}])
    txt(s, x + Inches(0.3), y + Inches(0.95), cw - Inches(0.5), Inches(0.9),
        [{"text": b, "size": 14, "color": GREY}])
footer(s, 4)

# ============================================================
# SLIDE 5 — SYSTEM ARCHITECTURE & PIPELINE  (FOCAL)
# ============================================================
s = slide()
bg(s, CREAM)
title_bar(s, "System Architecture & Pipeline", "04 · HOW IT WORKS")
txt(s, Inches(0.6), Inches(1.3), Inches(12.1), Inches(0.5),
    [{"text": "A linear six-stage pipeline — from student input all the way to an interactive, teaching UI.",
      "size": 14, "color": GREY, "italic": True}])

stages = [
    ("1", "Student Input", "Camera · Upload ·\nCanvas whiteboard", NAVY),
    ("2", "Math OCR Engine", "Mathpix / Google Vision\n/ Heuristic fallback", TEAL),
    ("3", "Preview & Verify", "Live KaTeX render +\nquick symbol editor", NAVY),
    ("4", "Symbolic Solver", "SymPy AST · coefficients\n· discriminant", TEAL),
    ("5", "Pedagogical Gen.", "Rule-based templates +\nstep-by-step logic", NAVY),
    ("6", "Student UI", "Teaching mode · graphs\n· similar · history", MARIGOLD),
]
box_w, box_h = Inches(1.86), Inches(2.0)
gap = Inches(0.25)
x0 = Inches(0.45); y = Inches(2.85)
for i, (num, h, body, col) in enumerate(stages):
    x = x0 + i * (box_w + gap)
    # box
    rect(s, x, y, box_w, box_h, fill=CARD, line=col, line_w=2.0)
    rect(s, x, y, box_w, Inches(0.55), fill=col)
    # number badge
    txt(s, x, y + Inches(0.02), box_w, Inches(0.5),
        [{"text": num, "size": 22, "color": WHITE, "bold": True}], align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    txt(s, x + Inches(0.08), y + Inches(0.65), box_w - Inches(0.16), Inches(0.6),
        [{"text": h, "size": 13.5, "color": NAVY, "bold": True}], align=PP_ALIGN.CENTER)
    txt(s, x + Inches(0.08), y + Inches(1.2), box_w - Inches(0.16), Inches(0.75),
        [{"text": body, "size": 11, "color": GREY}], align=PP_ALIGN.CENTER)
    # arrow between boxes
    if i < len(stages) - 1:
        arrow(s, x + box_w + Inches(0.01), y + Inches(0.7), gap - Inches(0.02), Inches(0.55), color=MARIGOLD)

# bottom result strip
rect(s, Inches(0.45), Inches(5.35), Inches(12.45), Inches(1.15), fill=NAVY)
txt(s, Inches(0.7), Inches(5.45), Inches(12.0), Inches(1.0),
    [{"text": [
        {"text": "End-to-end flow:  ", "size": 15, "color": MARIGOLD, "bold": True},
        {"text": "Input → Recognize → Verify → Solve → Explain → Teach.  "
                 "Each stage passes a clean, confirmed representation to the next.",
         "size": 15, "color": WHITE}]}],
    anchor=MSO_ANCHOR.MIDDLE)
footer(s, 5)

# ============================================================
# SLIDE 6 — TECH STACK
# ============================================================
s = slide()
bg(s, CREAM)
title_bar(s, "Technology Stack", "05 · IMPLEMENTATION")
stack = [
    ("Frontend", TEAL, ["React 18", "Tailwind CSS", "KaTeX (math render)", "Lucide React", "Vite"]),
    ("Backend", NAVY, ["Python 3.10+", "FastAPI", "SymPy (symbolic)", "SQLAlchemy", "Uvicorn · Pydantic v2"]),
    ("Data & Auth", MARIGOLD, ["SQLite (dev) / Postgres", "JWT authentication", "Bcrypt password hash", "1-Click Demo mode", "Pytest test suite"]),
]
cw, ch = Inches(3.85), Inches(4.4)
x0, y0 = Inches(0.6), Inches(1.7)
for i, (h, col, items) in enumerate(stack):
    x = x0 + i * (cw + Inches(0.45))
    rect(s, x, y0, cw, ch, fill=CARD, line=col, line_w=1.5)
    rect(s, x, y0, cw, Inches(0.6), fill=col)
    txt(s, x, y0 + Inches(0.05), cw, Inches(0.5),
        [{"text": h, "size": 18, "color": WHITE, "bold": True}], align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    lines = [{"text": f"•  {it}", "size": 14, "color": GREY, "space_after": 9} for it in items]
    txt(s, x + Inches(0.3), y0 + Inches(0.85), cw - Inches(0.55), Inches(3.4), lines)
footer(s, 6)

# ============================================================
# SLIDE 7 — WORKFLOW / HOW A STUDENT USES IT
# ============================================================
s = slide()
bg(s, CREAM)
title_bar(s, "Student Workflow", "06 · USER JOURNEY")
steps = [
    ("Capture", "Snap, upload, or draw the problem."),
    ("Review", "Confirm & fix OCR via KaTeX preview."),
    ("Solve", "Engine isolates terms with exact math."),
    ("Learn", "Read rule-named steps & mistake flags."),
    ("Practice", "Try a similar auto-generated problem."),
]
n = len(steps)
cw = Inches(2.25); gap = Inches(0.35)
x0 = Inches(0.5); y = Inches(2.6)
for i, (h, b) in enumerate(steps):
    x = x0 + i * (cw + gap)
    rect(s, x, y, cw, Inches(2.6), fill=CARD, line=NAVY, line_w=1.25)
    rect(s, x, y, cw, Inches(0.9), fill=NAVY)
    txt(s, x, y + Inches(0.05), cw, Inches(0.8),
        [{"text": str(i+1), "size": 26, "color": MARIGOLD, "bold": True},
         {"text": h, "size": 15, "color": WHITE, "bold": True}], align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    txt(s, x + Inches(0.15), y + Inches(1.05), cw - Inches(0.3), Inches(1.4),
        [{"text": b, "size": 13, "color": GREY}], align=PP_ALIGN.CENTER)
    if i < n - 1:
        arrow(s, x + cw + Inches(0.02), y + Inches(0.95), gap - Inches(0.04), Inches(0.5), color=MARIGOLD)
footer(s, 7)

# ============================================================
# SLIDE 8 — RESULTS, TESTING & DEMO
# ============================================================
s = slide()
bg(s, CREAM)
title_bar(s, "Testing, Results & Demo", "07 · VALIDATION")
# left: testing
rect(s, Inches(0.6), Inches(1.7), Inches(5.9), Inches(4.7), fill=CARD, line=NAVY, line_w=1.25)
rect(s, Inches(0.6), Inches(1.7), Inches(5.9), Inches(0.55), fill=NAVY)
txt(s, Inches(0.8), Inches(1.78), Inches(5.5), Inches(0.45),
    [{"text": "🧪 Automated Testing", "size": 17, "color": WHITE, "bold": True}], anchor=MSO_ANCHOR.MIDDLE)
txt(s, Inches(0.85), Inches(2.45), Inches(5.4), Inches(3.8),
    [{"text": "• Pytest solver suites cover algebra, calculus & trig.", "size": 14, "color": GREY, "space_after": 9},
     {"text": "• Dedicated test_solvers.py validates each engine.", "size": 14, "color": GREY, "space_after": 9},
     {"text": "• Specialized solvers: quadratic, linear, calculus, trig.", "size": 14, "color": GREY, "space_after": 9},
     {"text": "• Universal SymPy fallback handles generic equations.", "size": 14, "color": GREY}])
# right: demo creds
rect(s, Inches(6.8), Inches(1.7), Inches(5.9), Inches(4.7), fill=CARD, line=MARIGOLD, line_w=1.25)
rect(s, Inches(6.8), Inches(1.7), Inches(5.9), Inches(0.55), fill=MARIGOLD)
txt(s, Inches(7.0), Inches(1.78), Inches(5.5), Inches(0.45),
    [{"text": "🔑 Try It Yourself", "size": 17, "color": WHITE, "bold": True}], anchor=MSO_ANCHOR.MIDDLE)
txt(s, Inches(7.05), Inches(2.5), Inches(5.5), Inches(3.8),
    [{"text": "1-Click Demo:", "size": 15, "color": NAVY, "bold": True, "space_after": 4},
     {"text": "“Sign In / Demo” → “Continue as Instant Demo Student”.", "size": 14, "color": GREY, "space_after": 12},
     {"text": "Manual Login:", "size": 15, "color": NAVY, "bold": True, "space_after": 4},
     {"text": "Email:  student@mathsolver.edu", "size": 14, "color": GREY, "space_after": 4},
     {"text": "Password:  studymath123", "size": 14, "color": GREY, "space_after": 12},
     {"text": "Runs locally:  backend :8000  ·  frontend :3000", "size": 13, "color": TEAL, "italic": True}])
footer(s, 8)

# ============================================================
# SLIDE 9 — CONCLUSION & FUTURE SCOPE
# ============================================================
s = slide()
bg(s, CREAM)
title_bar(s, "Conclusion & Future Scope", "08 · WRAP-UP")
rect(s, Inches(0.6), Inches(1.7), Inches(5.9), Inches(4.7), fill=CARD, line=MARIGOLD, line_w=1.25)
rect(s, Inches(0.6), Inches(1.7), Inches(5.9), Inches(0.55), fill=MARIGOLD)
txt(s, Inches(0.8), Inches(1.78), Inches(5.5), Inches(0.45),
    [{"text": "✅ What We Achieved", "size": 17, "color": WHITE, "bold": True}], anchor=MSO_ANCHOR.MIDDLE)
txt(s, Inches(0.85), Inches(2.5), Inches(5.4), Inches(3.8),
    [{"text": "• A complete, working full-stack tutor.", "size": 14, "color": GREY, "space_after": 9},
     {"text": "• Explains the “why”, not just the answer.", "size": 14, "color": GREY, "space_after": 9},
     {"text": "• Reduces repeated conceptual errors.", "size": 14, "color": GREY, "space_after": 9},
     {"text": "• Friendly, accessible notebook UX.", "size": 14, "color": GREY}])
rect(s, Inches(6.8), Inches(1.7), Inches(5.9), Inches(4.7), fill=CARD, line=NAVY, line_w=1.25)
rect(s, Inches(6.8), Inches(1.7), Inches(5.9), Inches(0.55), fill=NAVY)
txt(s, Inches(7.0), Inches(1.78), Inches(5.5), Inches(0.45),
    [{"text": "🚀 Future Scope", "size": 17, "color": WHITE, "bold": True}], anchor=MSO_ANCHOR.MIDDLE)
txt(s, Inches(7.05), Inches(2.5), Inches(5.4), Inches(3.8),
    [{"text": "• Deeper topic coverage (matrices, stats).", "size": 14, "color": GREY, "space_after": 9},
     {"text": "• Progress tracking & spaced repetition.", "size": 14, "color": GREY, "space_after": 9},
     {"text": "• Multi-language & voice input.", "size": 14, "color": GREY, "space_after": 9},
     {"text": "• Classroom / teacher dashboard.", "size": 14, "color": GREY}])
footer(s, 9)

# ============================================================
# SLIDE 10 — THANK YOU  (LAST / FOCAL)
# ============================================================
s = slide()
bg(s, NAVY)
rect(s, 0, Inches(2.55), EMU_W, Inches(0.08), fill=MARIGOLD)
rect(s, 0, Inches(2.63), EMU_W, Inches(0.04), fill=GOLD)
txt(s, Inches(9.2), Inches(-0.4), Inches(4), Inches(4),
    [{"text": "x²  ∫", "size": 110, "color": NAVY2, "bold": True}], align=PP_ALIGN.RIGHT)
txt(s, Inches(0), Inches(2.0), EMU_W, Inches(1.6),
    [{"text": "Thank You", "size": 60, "color": WHITE, "bold": True}], align=PP_ALIGN.CENTER)
txt(s, Inches(0), Inches(3.75), EMU_W, Inches(0.7),
    [{"text": "Questions & Discussion Welcome", "size": 22, "color": MARIGOLD, "bold": True}], align=PP_ALIGN.CENTER)
txt(s, Inches(0), Inches(4.8), EMU_W, Inches(1.6),
    [{"text": [
        {"text": "MathSolver — Step-by-Step AI Math Tutor", "size": 15, "color": RGBColor(0xD7,0xDE,0xEC), "bold": True}],
      "space_after": 6},
     {"text": [
        {"text": "Submitted by:  Vikas Dhakad", "size": 14, "color": RGBColor(0xBF,0xC8,0xDB)}],
      "space_after": 6},
     {"text": [
        {"text": "Demo:  student@mathsolver.edu  ·  studymath123", "size": 13, "color": RGBColor(0x9F,0xAB,0xC4), "italic": True}]}],
    align=PP_ALIGN.CENTER)

prs.save("MathSolver_Presentation.pptx")
print("Saved MathSolver_Presentation.pptx with", len(prs.slides._sldIdLst), "slides")
