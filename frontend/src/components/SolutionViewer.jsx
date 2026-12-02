import React, { useRef, useEffect } from 'react';
import { 
  CheckCircle, 
  AlertTriangle, 
  Lightbulb, 
  BookOpen, 
  Sparkles, 
  ArrowRight, 
  Check, 
  Info,
  TrendingUp,
  Bookmark
} from 'lucide-react';
import MathView from './MathView';

export default function SolutionViewer({ 
  solution, 
  teachingMode = true,
  onTrySimilar,
  capturedImage = null,
  onOpenAiSettings = null
}) {
  if (!solution) return null;

  const isAiEnhanced = Boolean(solution.ai_enhanced);
  const engineLabel =
    solution.solver_engine === 'gemini_hybrid'
      ? 'Gemini AI + SymPy Hybrid'
      : solution.solver_engine === 'gemini_ai'
        ? 'Google Gemini AI Tutor'
        : 'Symbolic Solution (SymPy)';

  return (
    <div className="space-y-6">
      {/* Quick Answer Hero Card */}
      <div className="notebook-sheet p-6 sm:p-8 border border-paper-border overflow-hidden">
        <div className="pl-6 sm:pl-10">
          <div className="flex items-center justify-between flex-wrap gap-2 mb-3">
            <div className="flex items-center gap-2 flex-wrap">
              <span className="px-2.5 py-0.5 rounded-full text-[11px] font-bold uppercase tracking-wider bg-marigold-100 text-marigold-900 border border-marigold-200">
                {solution.subtopic?.replace('_', ' ') || solution.topic}
              </span>
              <span
                className={`inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-[11px] font-semibold border ${
                  isAiEnhanced
                    ? 'bg-emerald-50 text-emerald-800 border-emerald-200'
                    : 'bg-paper-200 text-ink-light border-paper-border'
                }`}
              >
                {isAiEnhanced && <Sparkles className="w-3 h-3 text-emerald-600" />}
                {engineLabel}
              </span>
            </div>

            {onTrySimilar && (
              <button
                onClick={onTrySimilar}
                className="flex items-center gap-1.5 px-3 py-1.5 rounded-xl bg-marigold-500 hover:bg-marigold-600 text-amber-950 text-xs font-bold shadow-sm transition-all"
              >
                <Sparkles className="w-3.5 h-3.5" />
                <span>Try Similar Problem</span>
              </button>
            )}
          </div>

          {capturedImage && (
            <div className="mb-4 p-3 rounded-xl bg-paper-50 border border-paper-border flex items-center gap-3">
              <img
                src={capturedImage}
                alt="Source problem photograph"
                className="w-16 h-12 object-contain rounded-lg border border-paper-border/80 bg-white shadow-sm shrink-0"
              />
              <div className="overflow-hidden">
                <span className="text-[10px] uppercase font-bold text-marigold-800 tracking-wider">
                  Source Problem Capture
                </span>
                <p className="text-xs text-ink truncate font-mono">
                  {solution.original_expression}
                </p>
              </div>
            </div>
          )}

          <div className="mb-4">
            <h2 className="text-sm font-semibold text-ink-light mb-1">
              Final Result / Roots:
            </h2>
            <div className="text-2xl sm:text-3xl font-bold text-ink py-2 overflow-x-auto">
              <MathView math={solution.quick_answer_latex || solution.quick_answer} block={false} />
            </div>
          </div>

          {/* Plain Language Summary */}
          {solution.summary_explanation && (
            <div className="p-3.5 rounded-xl bg-paper-100 border border-paper-border text-xs sm:text-sm text-ink-light flex items-start gap-2.5">
              <Info className="w-4 h-4 text-marigold-600 shrink-0 mt-0.5" />
              <div>
                <span className="font-semibold text-ink">Summary: </span>
                <span>{solution.summary_explanation}</span>
              </div>
            </div>
          )}
        </div>
      </div>

      {/* Parabola Visualizer (If Quadratic Graph Data available) */}
      {solution.graph_data && solution.graph_data.type === 'quadratic' && (
        <ParabolaGraphView graphData={solution.graph_data} />
      )}

      {/* Step-by-Step Teaching Timeline (Shown in Teaching Mode or when steps exist) */}
      {teachingMode && solution.steps && solution.steps.length > 0 && (
        <div className="space-y-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2">
              <div className="w-8 h-8 rounded-lg bg-marigold-100 flex items-center justify-center text-marigold-800 font-bold">
                <BookOpen className="w-4 h-4" />
              </div>
              <div>
                <h3 className="text-lg font-bold text-ink font-handwriting text-2xl">
                  Step-by-Step Pedagogical Explanation
                </h3>
                <p className="text-xs text-ink-light">
                  Follow each mathematical principle and avoid common stumbling blocks.
                </p>
              </div>
            </div>
            <span className="text-xs font-medium text-ink-light bg-paper-200 px-2.5 py-1 rounded-full border border-paper-border">
              {solution.steps.length} Steps
            </span>
          </div>

          {!isAiEnhanced && onOpenAiSettings && (
            <div className="p-3.5 rounded-2xl bg-gradient-to-r from-marigold-50 to-amber-50 border border-marigold-200 flex flex-col sm:flex-row sm:items-center justify-between gap-3">
              <div className="flex items-start gap-2.5 text-xs text-amber-950">
                <Sparkles className="w-4 h-4 text-marigold-600 shrink-0 mt-0.5" />
                <div>
                  <span className="font-bold">Want deeper, tutor-style step explanations? </span>
                  <span className="text-ink-light">
                    Add your Google Gemini API key to combine exact SymPy math with rich AI teaching &amp; handwritten OCR.
                  </span>
                </div>
              </div>
              <button
                type="button"
                onClick={onOpenAiSettings}
                className="px-3 py-1.5 rounded-xl bg-marigold-500 hover:bg-marigold-600 text-amber-950 text-xs font-bold whitespace-nowrap shadow-sm transition-colors self-start sm:self-center"
              >
                Add Gemini Key
              </button>
            </div>
          )}

          {/* Timeline of Steps */}
          <div className="space-y-4">
            {solution.steps.map((step, idx) => (
              <div
                key={step.step_number || idx}
                className="notebook-sheet p-5 sm:p-7 border border-paper-border animate-step-in"
                style={{ animationDelay: `${idx * 0.08}s` }}
              >
                <div className="pl-6 sm:pl-10 space-y-3">
                  {/* Step Header */}
                  <div className="flex items-center justify-between flex-wrap gap-2 pb-2 border-b border-paper-border">
                    <div className="flex items-center gap-2.5">
                      <div className="w-7 h-7 rounded-full bg-marigold-500 text-amber-950 flex items-center justify-center font-bold text-xs shadow-sm">
                        {step.step_number}
                      </div>
                      <h4 className="text-base font-bold text-ink">
                        {step.title}
                      </h4>
                    </div>

                    <div className="flex items-center gap-1.5">
                      <span className="px-2 py-0.5 rounded-md text-[10px] font-semibold bg-paper-200 text-ink-light border border-paper-border">
                        {step.rule_name}
                      </span>
                    </div>
                  </div>

                  {/* Mathematical Transformation Badge */}
                  <div className="p-3 rounded-xl bg-paper-100 border border-paper-border/80 flex flex-col sm:flex-row sm:items-center justify-between gap-3 overflow-x-auto">
                    <div className="text-xs font-semibold text-ink-light flex items-center gap-1.5">
                      <span className="w-2 h-2 rounded-full bg-marigold-500"></span>
                      <span>Operation: {step.math_operation}</span>
                    </div>

                    <div className="text-base font-medium text-ink flex items-center gap-2 flex-wrap">
                      {step.latex_before && (
                        <>
                          <span className="text-ink-light">
                            <MathView math={step.latex_before} block={false} />
                          </span>
                          <ArrowRight className="w-3.5 h-3.5 text-marigold-600 shrink-0" />
                        </>
                      )}
                      <MathView math={step.latex_after} block={false} />
                    </div>
                  </div>

                  {/* Deep Teaching Explanation: "Why this step happens" */}
                  <div className="text-xs sm:text-sm text-ink-light leading-relaxed pl-1">
                    <p className="font-medium text-ink mb-1 flex items-center gap-1.5 text-xs text-marigold-800 uppercase tracking-wide">
                      <Lightbulb className="w-3.5 h-3.5 text-marigold-600" />
                      Why we take this step:
                    </p>
                    <p className="whitespace-pre-line text-ink">
                      {step.explanation}
                    </p>
                  </div>

                  {/* Common Student Mistake Flag */}
                  {step.common_mistake_warning && (
                    <div className="sticky-mistake p-3.5 rounded-xl text-xs sm:text-sm text-red-950 flex items-start gap-2.5 mt-2">
                      <AlertTriangle className="w-4 h-4 text-red-600 shrink-0 mt-0.5" />
                      <div>
                        <span className="font-bold text-red-900">Common Student Mistake Alert: </span>
                        <span>{step.common_mistake_warning}</span>
                      </div>
                    </div>
                  )}

                  {/* Pro Tip Note */}
                  {step.tip && (
                    <div className="sticky-note p-3 rounded-xl text-xs text-amber-950 flex items-start gap-2">
                      <Sparkles className="w-3.5 h-3.5 text-amber-700 shrink-0 mt-0.5" />
                      <div>
                        <span className="font-semibold">Teacher's Tip: </span>
                        <span>{step.tip}</span>
                      </div>
                    </div>
                  )}
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

// Parabola Canvas Graph Component
function ParabolaGraphView({ graphData }) {
  const canvasRef = useRef(null);

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    const width = canvas.width;
    const height = canvas.height;

    // Clear
    ctx.clearRect(0, 0, width, height);

    // Background grid
    ctx.strokeStyle = '#f1f5f9';
    ctx.lineWidth = 1;
    const gridSize = 20;
    for (let x = 0; x <= width; x += gridSize) {
      ctx.beginPath();
      ctx.moveTo(x, 0);
      ctx.lineTo(x, height);
      ctx.stroke();
    }
    for (let y = 0; y <= height; y += gridSize) {
      ctx.beginPath();
      ctx.moveTo(0, y);
      ctx.lineTo(width, y);
      ctx.stroke();
    }

    // Origin centered
    const originX = width / 2;
    const originY = height / 2;
    const scale = 22; // pixels per math unit

    // Axes
    ctx.strokeStyle = '#94a3b8';
    ctx.lineWidth = 1.5;
    ctx.beginPath();
    ctx.moveTo(0, originY);
    ctx.lineTo(width, originY);
    ctx.moveTo(originX, 0);
    ctx.lineTo(originX, height);
    ctx.stroke();

    const { a, b, c, vertex, roots } = graphData;

    // Plot Parabola curve
    ctx.strokeStyle = '#d97706'; // Marigold 600
    ctx.lineWidth = 3;
    ctx.beginPath();

    let started = false;
    for (let px = 0; px <= width; px += 2) {
      const mathX = (px - originX) / scale;
      const mathY = a * mathX * mathX + b * mathX + c;
      const py = originY - mathY * scale;

      if (py >= -50 && py <= height + 50) {
        if (!started) {
          ctx.moveTo(px, py);
          started = true;
        } else {
          ctx.lineTo(px, py);
        }
      }
    }
    ctx.stroke();

    // Plot Vertex Point
    if (vertex) {
      const vx = originX + vertex[0] * scale;
      const vy = originY - vertex[1] * scale;
      ctx.fillStyle = '#dc2626'; // red
      ctx.beginPath();
      ctx.arc(vx, vy, 5, 0, 2 * Math.PI);
      ctx.fill();
      ctx.fillStyle = '#1e293b';
      ctx.font = '10px Inter';
      ctx.fillText(`Vertex (${vertex[0].toFixed(1)}, ${vertex[1].toFixed(1)})`, vx + 8, vy - 4);
    }

    // Plot Roots
    if (roots && roots.length > 0) {
      roots.forEach((rootVal, i) => {
        const rx = originX + rootVal * scale;
        const ry = originY;
        ctx.fillStyle = '#16a34a'; // green
        ctx.beginPath();
        ctx.arc(rx, ry, 5, 0, 2 * Math.PI);
        ctx.fill();
        ctx.fillStyle = '#1e293b';
        ctx.font = '10px Inter';
        ctx.fillText(`x${i+1}=${rootVal.toFixed(1)}`, rx - 10, ry + 16);
      });
    }

  }, [graphData]);

  return (
    <div className="bg-white rounded-2xl border border-paper-border p-4 shadow-notebook space-y-3">
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-2">
          <TrendingUp className="w-4 h-4 text-marigold-600" />
          <h4 className="text-xs font-bold text-ink uppercase tracking-wider">
            Geometric Curve Visualization
          </h4>
        </div>
        <div className="flex items-center gap-3 text-[11px] text-ink-light">
          <span className="flex items-center gap-1">
            <span className="w-2.5 h-2.5 rounded-full bg-red-600"></span> Vertex
          </span>
          <span className="flex items-center gap-1">
            <span className="w-2.5 h-2.5 rounded-full bg-emerald-600"></span> Real Roots (x-intercepts)
          </span>
        </div>
      </div>

      <div className="flex justify-center bg-paper-50 rounded-xl p-2 border border-paper-border/60">
        <canvas
          ref={canvasRef}
          width={560}
          height={200}
          className="w-full max-w-[560px] h-[200px]"
        />
      </div>
    </div>
  );
}
