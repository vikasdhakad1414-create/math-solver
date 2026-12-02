import React, { useState } from 'react';
import { 
  Sparkles, 
  HelpCircle, 
  ArrowRight, 
  RefreshCw, 
  CheckCircle2, 
  Eye, 
  EyeOff,
  BookOpen
} from 'lucide-react';
import MathView from './MathView';

export default function SimilarProblemCard({ 
  similarProblem, 
  onGenerateNew, 
  onLoadProblem, 
  isGenerating = false 
}) {
  const [difficulty, setDifficulty] = useState('medium');
  const [showHint, setShowHint] = useState(false);
  const [showSolution, setShowSolution] = useState(false);

  if (!similarProblem) return null;

  const handleDifficultyChange = (newDiff) => {
    setDifficulty(newDiff);
    setShowHint(false);
    setShowSolution(false);
    onGenerateNew(newDiff);
  };

  return (
    <div className="bg-gradient-to-br from-paper-50 to-marigold-50/40 rounded-2xl border-2 border-marigold-200/80 p-5 sm:p-7 shadow-notebook space-y-4">
      {/* Header */}
      <div className="flex items-center justify-between flex-wrap gap-2 pb-3 border-b border-marigold-200/60">
        <div className="flex items-center gap-2">
          <div className="p-1.5 rounded-xl bg-marigold-500 text-amber-950 font-bold">
            <Sparkles className="w-4 h-4" />
          </div>
          <div>
            <h3 className="text-base font-bold text-ink">
              Try a Similar Practice Problem
            </h3>
            <p className="text-xs text-ink-light">
              Reinforce understanding with an auto-generated variation of this topic.
            </p>
          </div>
        </div>

        {/* Difficulty Selector */}
        <div className="flex items-center gap-1 bg-white p-1 rounded-xl border border-paper-border text-xs">
          {['easy', 'medium', 'hard'].map((diff) => (
            <button
              key={diff}
              onClick={() => handleDifficultyChange(diff)}
              className={`px-2.5 py-1 rounded-lg font-semibold capitalize transition-all ${
                difficulty === diff
                  ? 'bg-marigold-500 text-amber-950 shadow-sm'
                  : 'text-ink-light hover:text-ink'
              }`}
            >
              {diff}
            </button>
          ))}
        </div>
      </div>

      {/* Problem Display Box */}
      <div className="bg-white rounded-xl border border-marigold-200 p-4 sm:p-6 text-center shadow-inner">
        <div className="text-xs font-bold text-marigold-800 uppercase tracking-wider mb-2">
          Practice Challenge:
        </div>
        <div className="text-xl sm:text-2xl font-bold text-ink py-2 overflow-x-auto">
          <MathView math={similarProblem.latex || similarProblem.problem_text} block={false} />
        </div>
      </div>

      {/* Interactive Actions: Hint & Solve */}
      <div className="flex items-center justify-between flex-wrap gap-3 pt-1">
        <div className="flex items-center gap-2">
          <button
            onClick={() => setShowHint(!showHint)}
            className="flex items-center gap-1.5 px-3 py-1.5 rounded-xl bg-white hover:bg-paper-100 text-ink text-xs font-semibold border border-paper-border transition-colors"
          >
            <HelpCircle className="w-3.5 h-3.5 text-amber-600" />
            <span>{showHint ? 'Hide Hint' : 'Show Hint'}</span>
          </button>

          <button
            onClick={() => setShowSolution(!showSolution)}
            className="flex items-center gap-1.5 px-3 py-1.5 rounded-xl bg-white hover:bg-paper-100 text-ink text-xs font-semibold border border-paper-border transition-colors"
          >
            {showSolution ? <EyeOff className="w-3.5 h-3.5 text-ink-light" /> : <Eye className="w-3.5 h-3.5 text-ink-light" />}
            <span>{showSolution ? 'Hide Solution' : 'Reveal Answer'}</span>
          </button>
        </div>

        <div className="flex items-center gap-2">
          <button
            onClick={() => onGenerateNew(difficulty)}
            disabled={isGenerating}
            className="flex items-center gap-1.5 px-3 py-1.5 rounded-xl bg-white hover:bg-paper-100 text-ink text-xs font-semibold border border-paper-border disabled:opacity-50 transition-colors"
          >
            <RefreshCw className={`w-3.5 h-3.5 text-marigold-600 ${isGenerating ? 'animate-spin' : ''}`} />
            <span>Another One</span>
          </button>

          <button
            onClick={() => onLoadProblem(similarProblem.latex || similarProblem.problem_text)}
            className="flex items-center gap-1.5 px-4 py-2 rounded-xl bg-marigold-500 hover:bg-marigold-600 text-amber-950 text-xs font-bold shadow-sm transition-all"
          >
            <span>Solve in Step Tutor</span>
            <ArrowRight className="w-3.5 h-3.5" />
          </button>
        </div>
      </div>

      {/* Hint Banner */}
      {showHint && similarProblem.hint && (
        <div className="p-3.5 rounded-xl bg-amber-50 border border-amber-200 text-amber-900 text-xs flex items-start gap-2 animate-step-in">
          <HelpCircle className="w-4 h-4 text-amber-700 shrink-0 mt-0.5" />
          <div>
            <span className="font-bold">Guided Hint: </span>
            <span>{similarProblem.hint}</span>
          </div>
        </div>
      )}

      {/* Solution Banner */}
      {showSolution && similarProblem.solution_summary && (
        <div className="p-3.5 rounded-xl bg-emerald-50 border border-emerald-200 text-emerald-900 text-xs flex items-start gap-2 animate-step-in">
          <CheckCircle2 className="w-4 h-4 text-emerald-600 shrink-0 mt-0.5" />
          <div>
            <span className="font-bold">Solution Check: </span>
            <span>{similarProblem.solution_summary}</span>
          </div>
        </div>
      )}
    </div>
  );
}
