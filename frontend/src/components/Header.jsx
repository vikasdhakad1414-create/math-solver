import React from 'react';
import { 
  BookOpen, 
  History, 
  Sparkles, 
  GraduationCap, 
  Zap, 
  User as UserIcon, 
  LogOut,
  PenTool
} from 'lucide-react';

export default function Header({ 
  teachingMode, 
  setTeachingMode, 
  onOpenHistory, 
  user, 
  onOpenAuth, 
  onLogout,
  historyCount = 0,
  aiEnabled = false,
  onOpenAiSettings
}) {
  return (
    <header className="sticky top-0 z-30 bg-paper-100/90 backdrop-blur-md border-b border-paper-border transition-all">
      {/* Notebook Spiral Binder Bar */}
      <div className="spiral-binder w-full border-b border-paper-border/60"></div>

      <div className="max-w-6xl mx-auto px-4 sm:px-6 py-3 flex items-center justify-between gap-4">
        {/* Brand */}
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 rounded-xl bg-gradient-to-tr from-marigold-500 to-amber-400 flex items-center justify-center text-white shadow-md shadow-marigold-500/20 transform -rotate-2">
            <PenTool className="w-5 h-5 text-amber-950" />
          </div>
          <div>
            <div className="flex items-center gap-2">
              <h1 className="text-2xl font-bold tracking-tight text-ink font-handwriting text-3xl leading-none">
                Math<span className="text-marigold-600">Solver</span>
              </h1>
              <span className="text-[10px] uppercase font-semibold px-2 py-0.5 rounded-full bg-marigold-100 text-marigold-800 border border-marigold-200">
                FYP Project
              </span>
            </div>
            <p className="text-xs text-ink-light hidden sm:block">
              Visual handwritten OCR & step-by-step teaching tutor
            </p>
          </div>
        </div>

        {/* Center / Controls: Mode Toggle */}
        <div className="flex items-center gap-2 bg-paper-200 p-1 rounded-xl border border-paper-border">
          <button
            onClick={() => setTeachingMode(true)}
            className={`flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-medium transition-all ${
              teachingMode 
                ? 'bg-white text-marigold-700 shadow-sm border border-marigold-200' 
                : 'text-ink-light hover:text-ink'
            }`}
            title="Detailed explanations, common mistakes, and step-by-step logic"
          >
            <GraduationCap className="w-3.5 h-3.5 text-marigold-600" />
            <span className="hidden sm:inline">Teaching Mode</span>
            <span className="sm:hidden">Teach</span>
          </button>
          
          <button
            onClick={() => setTeachingMode(false)}
            className={`flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-medium transition-all ${
              !teachingMode 
                ? 'bg-white text-amber-900 shadow-sm border border-paper-border' 
                : 'text-ink-light hover:text-ink'
            }`}
            title="Fast direct solution without extended narrative"
          >
            <Zap className="w-3.5 h-3.5 text-amber-500" />
            <span className="hidden sm:inline">Quick Answer</span>
            <span className="sm:hidden">Quick</span>
          </button>
        </div>

        {/* Right Actions: Gemini AI, History & Auth */}
        <div className="flex items-center gap-2">
          {onOpenAiSettings && (
            <button
              onClick={onOpenAiSettings}
              className={`flex items-center gap-1.5 px-3 py-2 rounded-xl text-xs font-semibold border transition-colors ${
                aiEnabled
                  ? 'bg-emerald-50 hover:bg-emerald-100 text-emerald-900 border-emerald-200'
                  : 'bg-marigold-50 hover:bg-marigold-100 text-marigold-900 border-marigold-200'
              }`}
              title="Configure Google Gemini AI Engine"
            >
              <Sparkles className={`w-3.5 h-3.5 ${aiEnabled ? 'text-emerald-600' : 'text-marigold-600'}`} />
              <span className="hidden lg:inline">{aiEnabled ? 'Gemini AI On' : 'Gemini AI Key'}</span>
              <span className="lg:hidden">AI</span>
            </button>
          )}

          <button
            onClick={onOpenHistory}
            className="flex items-center gap-1.5 px-3 py-2 rounded-xl bg-paper-50 hover:bg-paper-200 text-ink text-xs font-medium border border-paper-border transition-colors relative"
            title="View problem history"
          >
            <History className="w-4 h-4 text-ink-light" />
            <span className="hidden md:inline">Notebook History</span>
            {historyCount > 0 && (
              <span className="px-1.5 py-0.2 text-[10px] font-bold rounded-full bg-marigold-500 text-amber-950">
                {historyCount}
              </span>
            )}
          </button>

          {user ? (
            <div className="flex items-center gap-2 pl-2 border-l border-paper-border">
              <div className="flex items-center gap-1.5 bg-marigold-50 px-2.5 py-1.5 rounded-xl border border-marigold-200 text-xs font-medium text-marigold-900">
                <div className="w-5 h-5 rounded-full bg-marigold-400 text-amber-950 flex items-center justify-center font-bold text-[10px]">
                  {user.name ? user.name[0].toUpperCase() : 'S'}
                </div>
                <span className="hidden lg:inline">{user.name || user.email.split('@')[0]}</span>
              </div>
              <button
                onClick={onLogout}
                className="p-1.5 text-ink-light hover:text-red-600 rounded-lg hover:bg-red-50 transition-colors"
                title="Log out"
              >
                <LogOut className="w-4 h-4" />
              </button>
            </div>
          ) : (
            <button
              onClick={onOpenAuth}
              className="flex items-center gap-1.5 px-3.5 py-2 rounded-xl bg-ink text-paper-50 hover:bg-ink-dark text-xs font-medium shadow-sm transition-colors"
            >
              <UserIcon className="w-3.5 h-3.5 text-marigold-400" />
              <span>Sign In / Demo</span>
            </button>
          )}
        </div>
      </div>
    </header>
  );
}
