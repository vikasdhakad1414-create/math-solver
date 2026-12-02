import React, { useState, useEffect } from 'react';
import { 
  CheckCircle2, 
  AlertTriangle, 
  HelpCircle, 
  Play, 
  Sparkles, 
  RefreshCw,
  Edit2
} from 'lucide-react';
import MathView from './MathView';

export default function EquationEditor({ 
  equation, 
  setEquation, 
  onSolve, 
  isSolving = false, 
  ocrConfidence = null,
  ocrMessage = null,
  ocrAlternatives = [],
  solveError = null,
  capturedImage = null,
  onClearImage
}) {
  const [activeInput, setActiveInput] = useState(equation);

  useEffect(() => {
    setActiveInput(equation);
  }, [equation]);

  const handleInputChange = (val) => {
    setActiveInput(val);
    setEquation(val);
  };

  const insertSymbol = (symbol) => {
    const updated = (activeInput || '') + symbol;
    setActiveInput(updated);
    setEquation(updated);
  };

  const mathPalette = [
    { label: 'x²', insert: 'x^2' },
    { label: 'xⁿ', insert: 'x^' },
    { label: '√x', insert: '\\sqrt{x}' },
    { label: 'a/b', insert: '\\frac{a}{b}' },
    { label: '±', insert: '\\pm ' },
    { label: '=', insert: ' = 0' },
    { label: '+', insert: ' + ' },
    { label: '−', insert: ' - ' },
    { label: 'd/dx', insert: 'd/dx ' },
    { label: '∫', insert: 'integrate(' },
    { label: 'sin(x)', insert: 'sin(x)' },
    { label: 'cos(x)', insert: 'cos(x)' },
    { label: 'π', insert: '\\pi' },
    { label: 'Δ', insert: '\\Delta' },
  ];

  return (
    <div className="bg-white rounded-2xl border border-paper-border shadow-notebook p-4 sm:p-6 space-y-4">
      {/* Top Banner: Verification & Manual Correction Note */}
      <div className="flex items-center justify-between flex-wrap gap-2 pb-2 border-b border-paper-border">
        <div className="flex items-center gap-2">
          <div className="p-1 rounded-lg bg-amber-100 text-amber-900">
            <Edit2 className="w-4 h-4 text-marigold-700" />
          </div>
          <div>
            <h3 className="text-sm font-bold text-ink">
              Step 1: Verify & Confirm Equation
            </h3>
            <p className="text-[11px] text-ink-light">
              Review recognized OCR symbols below. You can tweak or edit freely before solving.
            </p>
          </div>
        </div>

        {ocrConfidence !== null && (
          <div className="flex items-center gap-1.5 px-2.5 py-1 rounded-full bg-emerald-50 border border-emerald-200 text-emerald-800 text-xs font-semibold">
            <CheckCircle2 className="w-3.5 h-3.5 text-emerald-600" />
            <span>OCR Confidence: {Math.round(ocrConfidence * 100)}%</span>
          </div>
        )}
      </div>

      {/* Captured Image Preview if present */}
      {capturedImage && (
        <div className="p-3 rounded-xl bg-paper-50 border border-paper-border flex items-center justify-between gap-3">
          <div className="flex items-center gap-3 overflow-hidden">
            <img
              src={capturedImage}
              alt="Source problem"
              className="w-16 h-12 object-cover rounded-lg border border-paper-border shadow-sm shrink-0"
            />
            <div>
              <span className="text-[10px] uppercase font-bold text-marigold-800 tracking-wider">
                Problem Image
              </span>
              <p className="text-xs text-ink-light truncate max-w-[200px] sm:max-w-xs">
                Formula transcribed from this image
              </p>
            </div>
          </div>
          {onClearImage && (
            <button
              onClick={onClearImage}
              className="text-xs text-ink-light hover:text-red-600 font-medium px-2 py-1 rounded-lg hover:bg-red-50 transition-colors shrink-0"
            >
              Clear
            </button>
          )}
        </div>
      )}

      {/* Solve Error Notice */}
      {solveError && (
        <div className="p-3 rounded-xl bg-red-50 border border-red-200 text-red-900 text-xs flex items-start gap-2.5">
          <AlertTriangle className="w-4 h-4 text-red-600 shrink-0 mt-0.5" />
          <div>
            <span className="font-bold">Solver Notice: </span>
            <span>{solveError}</span>
          </div>
        </div>
      )}

      {ocrMessage && (
        <div className="p-2.5 rounded-xl bg-marigold-50 border border-marigold-200 text-marigold-900 text-xs flex items-center gap-2">
          <Sparkles className="w-4 h-4 text-marigold-600 shrink-0" />
          <span>{ocrMessage}</span>
        </div>
      )}

      {/* Alternative OCR matches if detected */}
      {ocrAlternatives && ocrAlternatives.length > 0 && (
        <div className="space-y-1">
          <span className="text-[11px] font-semibold text-ink-light">Or select detected variation:</span>
          <div className="flex flex-wrap gap-1.5">
            {ocrAlternatives.map((alt, i) => (
              <button
                key={i}
                type="button"
                onClick={() => {
                  handleInputChange(alt);
                  onSolve();
                }}
                className="px-2 py-0.5 rounded-md bg-paper-100 hover:bg-marigold-100 border border-paper-border text-xs font-mono text-ink transition-colors"
              >
                {alt}
              </button>
            ))}
          </div>
        </div>
      )}

      {/* Editable Input Box */}
      <div className="space-y-1.5">
        <label className="text-xs font-semibold text-ink-light flex items-center justify-between">
          <span>Editable Expression / LaTeX:</span>
          <span className="text-[11px] text-ink-light/70 font-normal">e.g. x^2 - 5x + 6 = 0</span>
        </label>
        <div className="relative">
          <input
            type="text"
            value={activeInput}
            onChange={(e) => handleInputChange(e.target.value)}
            onKeyDown={(e) => {
              if (e.key === 'Enter') onSolve();
            }}
            placeholder="Type or edit math formula (e.g. x^2 - 5x + 6 = 0)..."
            className="w-full px-4 py-3 rounded-xl bg-paper-50 border border-paper-border text-ink font-mono text-base focus:outline-none focus:ring-2 focus:ring-marigold-500 focus:bg-white transition-all shadow-inner"
          />
        </div>
      </div>

      {/* Live KaTeX Rendered Preview */}
      <div className="p-3.5 rounded-xl bg-paper-100 border border-paper-border min-h-[60px] flex flex-col justify-center">
        <div className="text-[10px] uppercase font-bold tracking-wider text-ink-light/80 mb-1">
          Live Rendered Math Preview:
        </div>
        <div className="text-center py-1 text-lg sm:text-xl font-medium text-ink overflow-x-auto">
          {activeInput ? (
            <MathView math={activeInput} block={false} />
          ) : (
            <span className="text-xs text-ink-light/50 italic">
              Equation preview will appear here
            </span>
          )}
        </div>
      </div>

      {/* Quick Math Character Keyboard Palette */}
      <div className="space-y-1.5">
        <span className="text-[11px] font-semibold text-ink-light">Quick Symbol Inserts:</span>
        <div className="flex flex-wrap gap-1.5">
          {mathPalette.map((btn, idx) => (
            <button
              key={idx}
              type="button"
              onClick={() => insertSymbol(btn.insert)}
              className="px-2.5 py-1 rounded-lg bg-paper-50 hover:bg-marigold-100 border border-paper-border hover:border-marigold-300 text-xs font-medium text-ink transition-colors font-mono"
            >
              {btn.label}
            </button>
          ))}
        </div>
      </div>

      {/* Action Button: Solve Step-by-Step */}
      <div className="pt-2 flex justify-end">
        <button
          onClick={onSolve}
          disabled={!activeInput.trim() || isSolving}
          className="w-full sm:w-auto flex items-center justify-center gap-2 px-8 py-3 rounded-xl bg-gradient-to-r from-marigold-500 to-amber-500 hover:from-marigold-600 hover:to-amber-600 text-amber-950 font-bold text-sm shadow-md hover:shadow-lg disabled:opacity-50 disabled:cursor-not-allowed transform active:scale-98 transition-all"
        >
          {isSolving ? (
            <>
              <RefreshCw className="w-4 h-4 animate-spin text-amber-950" />
              <span>Analyzing & Solving Steps...</span>
            </>
          ) : (
            <>
              <Play className="w-4 h-4 fill-amber-950 text-amber-950" />
              <span>Solve Step-by-Step</span>
            </>
          )}
        </button>
      </div>
    </div>
  );
}
