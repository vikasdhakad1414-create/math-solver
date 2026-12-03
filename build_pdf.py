#!/usr/bin/env python3
"""Render the MathSolver deck to a PDF (mirrors the .pptx design).
Slide 5 = System Architecture & Pipeline; last page = Thank You.
Page size matches the pptx: 13.333in x 7.5in (landscape)."""
from reportlab.pdfgen import canvas
from reportlab.lib.colors import Color
from reportlab.lib.utils import simpleSplit

# ---------- palette ----------
def C(hexstr):
    h = hexstr.lstrip('#')
    return Color(int(h[0:2],16)/255.0, int(h[2:4],16)/255.0, int(h[4:6],16)/255.0)

NAVY     = C('1F2A44')
NAVY2    = C('2A395C')
MARIGOLD = C('E89B3C')
GOLD     = C('F4B42A')
CREAM    = C('FBF6EC')
CARD     = C('FFFDFF7') if False else C('FFFDFF')  # pure-ish cream card
CARD     = C('FFFDFF')
TEAL     = C('2E7D8A')
GREY     = C('4A4A4A')
WHITE    = C('FFFFFF')
LIGHTGREY= C('9A9A9A')
CARDWARM = C('FFFDFF')

IN = 72.0                      # points per inch
PW = 13.333 * IN               # page width  = 960 pt
PH = 7.5   * IN                # page height = 540 pt

FONT = "Helvetica"
FONTB = "Helvetica-Bold"

c = canvas.Canvas("MathSolver_Presentation.pdf", pagesize=(PW, PH))

def page_bg(color):
    c.setFillColor(color)
    c.rect(0, 0, PW, PH, fill=1, stroke=0)

def rect(x, y, w, h, fill=None, line=None, lw=1.0, r=0):
    """y is measured from BOTTOM in this helper."""
    if fill is not None:
        c.setFillColor(fill)
        if r:
            c.roundRect(x, y, w, h, r, fill=1, stroke=0)
        else:
            c.rect(x, y, w, h, fill=1, stroke=0)
    if line is not None:
        c.setStrokeColor(line)
        c.setLineWidth(lw)
        if r:
            c.roundRect(x, y, w, h, r, fill=0, stroke=1)
        else:
            c.rect(x, y, w, h, fill=0, stroke=1)

def text(x, y, s, size, color, bold=False, align='l', font=FONT):
    c.setFillColor(color)
    c.setFont(FONTB if bold else font, size)
    if align == 'l':
        c.drawString(x, y, s)
    elif align == 'c':
        c.drawCentredString(x, y, s)
    elif align == 'r':
        c.drawRightString(x, y, s)

def wrap_lines(x, y, s, size, color, maxw, leading, bold=False, align='l', font=FONT):
    c.setFillColor(color)
    c.setFont(FONTB if bold else font, size)
    lines = simpleSplit(s, FONTB if bold else font, size, maxw)
    yy = y
    for ln in lines:
        if align == 'l':
            c.drawString(x, yy, ln)
        elif align == 'c':
            c.drawCentredString(x + maxw/2.0, yy, ln)
        elif align == 'r':
            c.drawRightString(x + maxw, yy, ln)
        yy -= leading
    return yy  # bottom y reached

def title_bar(title, kicker):
    rect(0, PH - 1.15*IN, PW, 1.15*IN, fill=NAVY)
    rect(0, PH - 1.15*IN - 0.07*IN, PW, 0.07*IN, fill=MARIGOLD)
    text(0.6*IN, PH - 0.55*IN, kicker, 13, MARIGOLD, bold=True)
    text(0.6*IN, PH - 0.95*IN, title, 28, WHITE, bold=True)

def footer(n):
    text(0.6*IN, 0.28*IN, "MathSolver  ·  Step-by-Step AI Math Tutor", 10, LIGHTGREY)
    text(PW - 0.6*IN, 0.28*IN, str(n), 11, LIGHTGREY, bold=True, align='r')

def newpage():
    c.showPage()

# ============================================================
# SLIDE 1 — TITLE
# ============================================================
page_bg(NAVY)
rect(0, PH - 5.05*IN - 0.09*IN, PW, 0.09*IN, fill=MARIGOLD)
rect(0, PH - 5.05*IN - 0.13*IN, PW, 0.04*IN, fill=GOLD)
# watermark
text(PW - 0.3*IN, PH - 3.4*IN, "x\u00b2  \u222b  \u2211", 120, NAVY2, bold=True, align='r')
text(0.9*IN, PH - 2.5*IN, "\U0001F4D0  MathSolver", 54, WHITE, bold=True)
text(0.95*IN, PH - 3.15*IN, "Step-by-Step AI Math Tutor", 26, MARIGOLD, bold=True)
wrap_lines(0.95*IN, PH - 4.0*IN,
           "A full-stack web application that turns photographed or handwritten math problems "
           "into clear, pedagogical step-by-step solutions with common-mistake prevention.",
           16, C('D7DEEC'), 10.5*IN, 22)
text(0.95*IN, PH - 5.45*IN, "Final Year Project  \u00b7  FYP Defense Presentation", 15, WHITE, bold=True)
text(0.95*IN, PH - 5.8*IN, "Submitted by:  Vikas Dhakad", 14, C('BFC8DB'))
newpage()

# ============================================================
# SLIDE 2 — PROJECT OVERVIEW
# ============================================================
page_bg(CREAM)
title_bar("Project Overview", "01 \u00b7 INTRODUCTION")
cards = [
    ("\U0001F3AF  The Core Idea",
     "Students struggle not with the final answer, but with the intermediate "
     "transformations and reasoning behind each step."),
    ("\U0001F9E0  What It Does",
     "Captures or sketches an equation, reads it with OCR, then solves it "
     "symbolically and explains every step in plain language."),
    ("\u26A0\uFE0F  What Makes It Different",
     "Flags common mistakes (sign flips, missing +C, bracket errors) and "
     "generates similar practice problems."),
]
cw, ch, gap = 3.85*IN, 3.5*IN, 0.45*IN
x0, y0 = 0.6*IN, PH - 1.7*IN - ch
for i,(h,b) in enumerate(cards):
    x = x0 + i*(cw+gap)
    rect(x, y0, cw, ch, fill=CARD, line=MARIGOLD, lw=1.5)
    rect(x, y0+ch-0.12*IN, cw, 0.12*IN, fill=MARIGOLD)
    text(x+0.2*IN, y0+ch-0.55*IN, h, 19, NAVY, bold=True)
    wrap_lines(x+0.2*IN, y0+ch-1.55*IN, b, 15, GREY, cw-0.4*IN, 21)
text(0.6*IN, 1.45*IN, "Outcome:  ", 16, MARIGOLD, bold=True)
wrap_lines(0.6*IN+1.15*IN, 1.45*IN,
           "A student-friendly tutor that teaches the \u201cwhy\u201d behind every step \u2014 "
           "algebra, calculus, and trigonometry \u2014 inside a warm, notebook-themed interface.",
           16, GREY, 11.0*IN, 22)
footer(2); newpage()

# ============================================================
# SLIDE 3 — PROBLEM & OBJECTIVES
# ============================================================
page_bg(CREAM)
title_bar("Problem Statement & Objectives", "02 \u00b7 MOTIVATION")
colw, colh = 5.8*IN, 4.9*IN
lx, ly = 0.6*IN, PH-1.7*IN-colh
rect(lx, ly, colw, colh, fill=CARD, line=NAVY, lw=1.25)
rect(lx, ly+colh-0.55*IN, colw, 0.55*IN, fill=NAVY)
text(lx+0.2*IN, ly+colh-0.42*IN, "\u274C  The Problem", 17, WHITE, bold=True)
prob = ["Calculators give an answer but no understanding.",
        "Handwritten work is hard to digitize accurately.",
        "Students repeat the same conceptual mistakes.",
        "Generic tools don't explain the reasoning behind a step."]
yy = ly+colh-1.05*IN
for p in prob:
    yy = wrap_lines(lx+0.25*IN, yy, "\u2022 "+p, 14, GREY, colw-0.5*IN, 19)
rx = 6.9*IN
rect(rx, ly, colw, colh, fill=CARD, line=MARIGOLD, lw=1.25)
rect(rx, ly+colh-0.55*IN, colw, 0.55*IN, fill=MARIGOLD)
text(rx+0.2*IN, ly+colh-0.42*IN, "\u2705  Our Objectives", 17, WHITE, bold=True)
objs = ["Accurate capture of photos & handwriting.",
        "A human-in-the-loop verification step.",
        "Exact symbolic solving with SymPy.",
        "Pedagogical, rule-named step explanations.",
        "Proactive common-mistake prevention.",
        "Adaptive practice & a friendly notebook UI."]
yy = ly+colh-1.05*IN
for i,o in enumerate(objs,1):
    yy = wrap_lines(rx+0.25*IN, yy, f"{i}. {o}", 14, GREY, colw-0.5*IN, 19)
footer(3); newpage()

# ============================================================
# SLIDE 4 — KEY FEATURES
# ============================================================
page_bg(CREAM)
title_bar("Key Features", "03 \u00b7 WHAT IT OFFERS")
feats = [
    ("\U0001F4F7  OCR Capture", "Camera, upload, or drawing canvas"),
    ("\u270F\uFE0F  Verify & Edit", "Live KaTeX preview + symbol palette"),
    ("\U0001F9B0  Symbolic Engine", "SymPy: algebra, calculus, trig"),
    ("\U0001F4DA  Step Teaching", "Rule names + the \u201cwhy\u201d per step"),
    ("\u26A0\uFE0F  Mistake Flags", "Common-error warnings built in"),
    ("\U0001F501  Similar Practice", "Auto-generated companion problems"),
]
cols, rows = 3, 2
cw, ch = 3.85*IN, 2.05*IN
gx, gy = 0.45*IN, 0.45*IN
x0, y0 = 0.6*IN, PH-1.65*IN-ch
for idx,(h,b) in enumerate(feats):
    r,c2 = divmod(idx,cols)
    x = x0 + c2*(cw+gx)
    y = y0 - r*(ch+gy)
    rect(x, y, cw, ch, fill=CARD, line=MARIGOLD, lw=1.25, r=6)
    rect(x, y+ch-0.13*IN, 0.13*IN, 0.13*IN, fill=MARIGOLD)
    text(x+0.3*IN, y+ch-0.6*IN, h, 18, NAVY, bold=True)
    wrap_lines(x+0.3*IN, y+ch-1.1*IN, b, 14, GREY, cw-0.5*IN, 19)
footer(4); newpage()

# ============================================================
# SLIDE 5 — SYSTEM ARCHITECTURE & PIPELINE  (FOCAL)
# ============================================================
page_bg(CREAM)
title_bar("System Architecture & Pipeline", "04 \u00b7 HOW IT WORKS")
text(0.6*IN, PH-1.55*IN,
     "A linear six-stage pipeline \u2014 from student input all the way to an interactive, teaching UI.",
     14, GREY)
# italic emulation: use oblique-ish via same font
stages = [
    ("1","Student Input","Camera \u00b7 Upload \u00b7\nCanvas whiteboard", NAVY),
    ("2","Math OCR Engine","Mathpix / Google Vision\n/ Heuristic fallback", TEAL),
    ("3","Preview & Verify","Live KaTeX render +\nquick symbol editor", NAVY),
    ("4","Symbolic Solver","SymPy AST \u00b7 coefficients\n\u00b7 discriminant", TEAL),
    ("5","Pedagogical Gen.","Rule-based templates +\nstep-by-step logic", NAVY),
    ("6","Student UI","Teaching mode \u00b7 graphs\n\u00b7 similar \u00b7 history", MARIGOLD),
]
box_w, box_h = 1.86*IN, 2.0*IN
gap = 0.25*IN
x0 = 0.45*IN
y = PH - 2.85*IN - box_h
for i,(num,h,body,col) in enumerate(stages):
    x = x0 + i*(box_w+gap)
    rect(x, y, box_w, box_h, fill=CARD, line=col, lw=2.0, r=8)
    rect(x, y+box_h-0.55*IN, box_w, 0.55*IN, fill=col)
    text(x+box_w/2.0, y+box_h-0.42*IN, num, 22, WHITE, bold=True, align='c')
    text(x+box_w/2.0, y+box_h-0.95*IN, h, 13.5, NAVY, bold=True, align='c')
    wrap_lines(x+0.08*IN, y+box_h-1.45*IN, body.replace('\n',' '), 11, GREY, box_w-0.16*IN, 15, align='c')
    # arrow between boxes
    if i < len(stages)-1:
        ax = x+box_w+0.01*IN
        aw = gap-0.02*IN
        rect(ax, y+box_h/2.0-0.10*IN, aw, 0.20*IN, fill=MARIGOLD)
        # arrow head
        c.setFillColor(MARIGOLD)
        p = c.beginPath()
        p.moveTo(ax+aw, y+box_h/2.0+0.12*IN)
        p.lineTo(ax+aw+0.14*IN, y+box_h/2.0)
        p.lineTo(ax+aw, y+box_h/2.0-0.12*IN)
        p.close()
        c.drawPath(p, fill=1, stroke=0)
# bottom result strip
sy = PH - 5.35*IN - 1.15*IN
rect(0.45*IN, sy, 12.45*IN, 1.15*IN, fill=NAVY, r=6)
text(0.7*IN, sy+0.78*IN, "End-to-end flow:  ", 15, MARIGOLD, bold=True)
wrap_lines(0.7*IN+1.7*IN, sy+0.78*IN,
           "Input \u2192 Recognize \u2192 Verify \u2192 Solve \u2192 Explain \u2192 Teach.  "
           "Each stage passes a clean, confirmed representation to the next.",
           15, WHITE, 10.5*IN, 20)
footer(5); newpage()

# ============================================================
# SLIDE 6 — TECH STACK
# ============================================================
page_bg(CREAM)
title_bar("Technology Stack", "05 \u00b7 IMPLEMENTATION")
stack = [
    ("Frontend", TEAL, ["React 18","Tailwind CSS","KaTeX (math render)","Lucide React","Vite"]),
    ("Backend", NAVY, ["Python 3.10+","FastAPI","SymPy (symbolic)","SQLAlchemy","Uvicorn \u00b7 Pydantic v2"]),
    ("Data & Auth", MARIGOLD, ["SQLite (dev) / Postgres","JWT authentication","Bcrypt password hash","1-Click Demo mode","Pytest test suite"]),
]
cw, ch = 3.85*IN, 4.4*IN
x0, y0 = 0.6*IN, PH-1.7*IN-ch
for i,(h,col,items) in enumerate(stack):
    x = x0 + i*(cw+0.45*IN)
    rect(x, y0, cw, ch, fill=CARD, line=col, lw=1.5, r=6)
    rect(x, y0+ch-0.6*IN, cw, 0.6*IN, fill=col)
    text(x+cw/2.0, y0+ch-0.42*IN, h, 18, WHITE, bold=True, align='c')
    yy = y0+ch-1.0*IN
    for it in items:
        yy = wrap_lines(x+0.3*IN, yy, "\u2022  "+it, 14, GREY, cw-0.55*IN, 19)
footer(6); newpage()

# ============================================================
# SLIDE 7 — STUDENT WORKFLOW
# ============================================================
page_bg(CREAM)
title_bar("Student Workflow", "06 \u00b7 USER JOURNEY")
steps = [
    ("Capture","Snap, upload, or draw the problem."),
    ("Review","Confirm & fix OCR via KaTeX preview."),
    ("Solve","Engine isolates terms with exact math."),
    ("Learn","Read rule-named steps & mistake flags."),
    ("Practice","Try a similar auto-generated problem."),
]
n = len(steps)
cw = 2.25*IN; gap = 0.35*IN
x0 = 0.5*IN; ch = 2.6*IN
y = PH - 2.6*IN - ch
for i,(h,b) in enumerate(steps):
    x = x0 + i*(cw+gap)
    rect(x, y, cw, ch, fill=CARD, line=NAVY, lw=1.25, r=6)
    rect(x, y+ch-0.9*IN, cw, 0.9*IN, fill=NAVY)
    text(x+cw/2.0, y+ch-0.42*IN, f"{i+1}", 26, MARIGOLD, bold=True, align='c')
    text(x+cw/2.0, y+ch-0.78*IN, h, 15, WHITE, bold=True, align='c')
    wrap_lines(x+0.15*IN, y+ch-1.15*IN, b, 13, GREY, cw-0.3*IN, 18, align='c')
    if i < n-1:
        ax = x+cw+0.01*IN
        rect(ax, y+ch/2.0-0.10*IN, gap-0.04*IN, 0.20*IN, fill=MARIGOLD)
        c.setFillColor(MARIGOLD)
        p = c.beginPath()
        p.moveTo(ax+gap-0.04*IN, y+ch/2.0+0.12*IN)
        p.lineTo(ax+gap-0.04*IN+0.14*IN, y+ch/2.0)
        p.lineTo(ax+gap-0.04*IN, y+ch/2.0-0.12*IN)
        p.close()
        c.drawPath(p, fill=1, stroke=0)
footer(7); newpage()

# ============================================================
# SLIDE 8 — TESTING & DEMO
# ============================================================
page_bg(CREAM)
title_bar("Testing, Results & Demo", "07 \u00b7 VALIDATION")
colw, colh = 5.9*IN, 4.7*IN
lx, ly = 0.6*IN, PH-1.7*IN-colh
rect(lx, ly, colw, colh, fill=CARD, line=NAVY, lw=1.25, r=6)
rect(lx, ly+colh-0.55*IN, colw, 0.55*IN, fill=NAVY)
text(lx+0.2*IN, ly+colh-0.42*IN, "\U0001F9EA  Automated Testing", 17, WHITE, bold=True)
tests = ["Pytest solver suites cover algebra, calculus & trig.",
         "Dedicated test_solvers.py validates each engine.",
         "Specialized solvers: quadratic, linear, calculus, trig.",
         "Universal SymPy fallback handles generic equations."]
yy = ly+colh-1.05*IN
for t in tests:
    yy = wrap_lines(lx+0.25*IN, yy, "\u2022 "+t, 14, GREY, colw-0.5*IN, 19)
rx = 6.8*IN
rect(rx, ly, colw, colh, fill=CARD, line=MARIGOLD, lw=1.25, r=6)
rect(rx, ly+colh-0.55*IN, colw, 0.55*IN, fill=MARIGOLD)
text(rx+0.2*IN, ly+colh-0.42*IN, "\U0001F511  Try It Yourself", 17, WHITE, bold=True)
text(rx+0.25*IN, ly+colh-1.1*IN, "1-Click Demo:", 15, NAVY, bold=True)
wrap_lines(rx+0.25*IN, ly+colh-1.45*IN,
           "\u201cSign In / Demo\u201d \u2192 \u201cContinue as Instant Demo Student\u201d.", 14, GREY, colw-0.5*IN, 19)
text(rx+0.25*IN, ly+colh-2.1*IN, "Manual Login:", 15, NAVY, bold=True)
text(rx+0.25*IN, ly+colh-2.45*IN, "Email:  student@mathsolver.edu", 14, GREY)
text(rx+0.25*IN, ly+colh-2.8*IN, "Password:  studymath123", 14, GREY)
text(rx+0.25*IN, ly+colh-3.45*IN, "Runs locally:  backend :8000  \u00b7  frontend :3000", 13, TEAL)
footer(8); newpage()

# ============================================================
# SLIDE 9 — CONCLUSION & FUTURE SCOPE
# ============================================================
page_bg(CREAM)
title_bar("Conclusion & Future Scope", "08 \u00b7 WRAP-UP")
colw, colh = 5.9*IN, 4.7*IN
lx, ly = 0.6*IN, PH-1.7*IN-colh
rect(lx, ly, colw, colh, fill=CARD, line=MARIGOLD, lw=1.25, r=6)
rect(lx, ly+colh-0.55*IN, colw, 0.55*IN, fill=MARIGOLD)
text(lx+0.2*IN, ly+colh-0.42*IN, "\u2705  What We Achieved", 17, WHITE, bold=True)
ach = ["A complete, working full-stack tutor.",
       "Explains the \u201cwhy\u201d, not just the answer.",
       "Reduces repeated conceptual errors.",
       "Friendly, accessible notebook UX."]
yy = ly+colh-1.05*IN
for a in ach:
    yy = wrap_lines(lx+0.25*IN, yy, "\u2022 "+a, 14, GREY, colw-0.5*IN, 19)
rx = 6.8*IN
rect(rx, ly, colw, colh, fill=CARD, line=NAVY, lw=1.25, r=6)
rect(rx, ly+colh-0.55*IN, colw, 0.55*IN, fill=NAVY)
text(rx+0.2*IN, ly+colh-0.42*IN, "\U0001F680  Future Scope", 17, WHITE, bold=True)
fut = ["Deeper topic coverage (matrices, stats).",
       "Progress tracking & spaced repetition.",
       "Multi-language & voice input.",
       "Classroom / teacher dashboard."]
yy = ly+colh-1.05*IN
for f in fut:
    yy = wrap_lines(rx+0.25*IN, yy, "\u2022 "+f, 14, GREY, colw-0.5*IN, 19)
footer(9); newpage()

# ============================================================
# SLIDE 10 — THANK YOU  (LAST)
# ============================================================
page_bg(NAVY)
rect(0, PH-2.55*IN-0.08*IN, PW, 0.08*IN, fill=MARIGOLD)
rect(0, PH-2.55*IN-0.12*IN, PW, 0.04*IN, fill=GOLD)
text(PW-0.3*IN, PH-3.4*IN, "x\u00b2  \u222b", 110, NAVY2, bold=True, align='r')
text(PW/2.0, PH-3.3*IN, "Thank You", 60, WHITE, bold=True, align='c')
text(PW/2.0, PH-3.95*IN, "Questions & Discussion Welcome", 22, MARIGOLD, bold=True, align='c')
text(PW/2.0, PH-4.9*IN, "MathSolver \u2014 Step-by-Step AI Math Tutor", 15, C('D7DEEC'), bold=True, align='c')
text(PW/2.0, PH-5.25*IN, "Submitted by:  Vikas Dhakad", 14, C('BFC8DB'), align='c')
text(PW/2.0, PH-5.6*IN, "Demo:  student@mathsolver.edu  \u00b7  studymath123", 13, C('9FABC4'), align='c')

c.save()
print("Saved MathSolver_Presentation.pdf")
