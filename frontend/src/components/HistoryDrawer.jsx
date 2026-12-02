import React, { useMemo, useState } from 'react';
import {
  X,
  History,
  Star,
  Trash2,
  Search,
  BookOpen,
  ArrowRight,
  Clock
} from 'lucide-react';
import MathView from './MathView';

const TOPIC_FILTERS = [
  { id: 'all', label: 'All' },
  { id: 'favorites', label: 'Bookmarked' },
  { id: 'algebra', label: 'Algebra' },
  { id: 'calculus', label: 'Calculus' },
  { id: 'trigonometry', label: 'Trig' },
];

export default function HistoryDrawer({
  isOpen,
  onClose,
  history = [],
  onSelectProblem,
  onToggleFavorite,
  onDeleteProblem,
}) {
  const [activeFilter, setActiveFilter] = useState('all');
  const [searchQuery, setSearchQuery] = useState('');

  const filteredHistory = useMemo(() => {
    return history.filter((item) => {
      if (activeFilter === 'favorites' && !item.is_favorite) {
        return false;
      }
      if (
        activeFilter !== 'all' &&
        activeFilter !== 'favorites' &&
        (item.topic || '').toLowerCase() !== activeFilter
      ) {
        return false;
      }
      if (searchQuery.trim()) {
        const q = searchQuery.toLowerCase();
        const haystack = `${item.raw_input || ''} ${item.latex_input || ''} ${item.quick_answer || ''} ${item.topic || ''}`.toLowerCase();
        if (!haystack.includes(q)) return false;
      }
      return true;
    });
  }, [history, activeFilter, searchQuery]);

  if (!isOpen) return null;

  const formatDate = (isoString) => {
    if (!isoString) return '';
    try {
      return new Date(isoString).toLocaleDateString(undefined, {
        month: 'short',
        day: 'numeric',
        hour: '2-digit',
        minute: '2-digit',
      });
    } catch {
      return '';
    }
  };

  return (
    <div
      className="fixed inset-0 z-50 bg-black/40 backdrop-blur-sm flex justify-end"
      onClick={onClose}
    >
      <aside
        className="w-full max-w-md bg-paper-50 h-full shadow-2xl border-l border-paper-border flex flex-col animate-step-in"
        onClick={(e) => e.stopPropagation()}
      >
        {/* Header */}
        <div className="p-5 bg-gradient-to-r from-paper-100 to-marigold-50 border-b border-paper-border flex items-center justify-between">
          <div className="flex items-center gap-2.5">
            <div className="w-9 h-9 rounded-xl bg-marigold-500 text-amber-950 flex items-center justify-center shadow-sm">
              <History className="w-5 h-5" />
            </div>
            <div>
              <h3 className="font-bold text-ink font-handwriting text-2xl leading-none">
                Notebook History
              </h3>
              <p className="text-[11px] text-ink-light mt-0.5">
                {history.length} saved {history.length === 1 ? 'problem' : 'problems'}
              </p>
            </div>
          </div>

          <button
            onClick={onClose}
            className="p-1.5 rounded-full hover:bg-paper-200 text-ink-light transition-colors"
            aria-label="Close history drawer"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        {/* Search & Topic Filters */}
        <div className="p-4 border-b border-paper-border bg-white space-y-3">
          <div className="relative">
            <Search className="w-4 h-4 text-ink-light absolute left-3 top-1/2 -translate-y-1/2" />
            <input
              type="text"
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              placeholder="Search equations or answers..."
              className="w-full pl-9 pr-3 py-2 text-xs rounded-xl bg-paper-100 border border-paper-border text-ink placeholder:text-ink-light/60 focus:outline-none focus:ring-2 focus:ring-marigold-400"
            />
          </div>

          <div className="flex items-center gap-1.5 overflow-x-auto pb-0.5">
            {TOPIC_FILTERS.map((filter) => (
              <button
                key={filter.id}
                onClick={() => setActiveFilter(filter.id)}
                className={`px-2.5 py-1 rounded-lg text-[11px] font-semibold whitespace-nowrap transition-colors ${
                  activeFilter === filter.id
                    ? 'bg-marigold-500 text-amber-950 shadow-sm'
                    : 'bg-paper-100 text-ink-light hover:bg-paper-200 hover:text-ink'
                }`}
              >
                {filter.label}
              </button>
            ))}
          </div>
        </div>

        {/* History List */}
        <div className="flex-1 overflow-y-auto p-4 space-y-3 bg-grid-notebook">
          {filteredHistory.length === 0 ? (
            <div className="text-center py-12 px-4 bg-white/80 rounded-2xl border border-paper-border space-y-2">
              <BookOpen className="w-10 h-10 mx-auto text-marigold-400" />
              <p className="text-sm font-semibold text-ink">No problems found</p>
              <p className="text-xs text-ink-light">
                {history.length === 0
                  ? 'Solve an equation to save it automatically to your notebook.'
                  : 'Try clearing your search or selecting another topic filter.'}
              </p>
            </div>
          ) : (
            filteredHistory.map((item) => (
              <div
                key={item.id}
                onClick={() => {
                  onSelectProblem?.(item);
                  onClose?.();
                }}
                className="group p-3.5 rounded-2xl bg-white border border-paper-border hover:border-marigold-400 hover:shadow-notebook transition-all cursor-pointer space-y-2"
              >
                <div className="flex items-start justify-between gap-2">
                  <div className="flex items-center gap-1.5 flex-wrap">
                    <span className="text-[10px] uppercase font-bold px-2 py-0.5 rounded-full bg-marigold-100 text-marigold-800 border border-marigold-200">
                      {item.topic || 'math'}
                    </span>
                    {item.difficulty && (
                      <span className="text-[10px] uppercase font-semibold px-2 py-0.5 rounded-full bg-paper-200 text-ink-light">
                        {item.difficulty}
                      </span>
                    )}
                  </div>

                  <div className="flex items-center gap-1">
                    <button
                      type="button"
                      onClick={(e) => {
                        e.stopPropagation();
                        onToggleFavorite?.(item.id);
                      }}
                      className={`p-1 rounded-lg transition-colors ${
                        item.is_favorite
                          ? 'text-marigold-500 bg-marigold-50'
                          : 'text-ink-light/60 hover:text-marigold-500 hover:bg-paper-100'
                      }`}
                      title={item.is_favorite ? 'Remove bookmark' : 'Bookmark problem'}
                    >
                      <Star className={`w-3.5 h-3.5 ${item.is_favorite ? 'fill-current' : ''}`} />
                    </button>
                    <button
                      type="button"
                      onClick={(e) => {
                        e.stopPropagation();
                        onDeleteProblem?.(item.id);
                      }}
                      className="p-1 rounded-lg text-ink-light/60 hover:text-red-600 hover:bg-red-50 transition-colors"
                      title="Delete from history"
                    >
                      <Trash2 className="w-3.5 h-3.5" />
                    </button>
                  </div>
                </div>

                <div className="py-1 text-sm text-ink overflow-x-auto">
                  <MathView math={item.latex_input || item.raw_input} />
                </div>

                {item.quick_answer && (
                  <div className="text-xs text-ink-light bg-paper-100 px-2.5 py-1.5 rounded-lg border border-paper-border/70 truncate">
                    <span className="font-semibold text-ink">Answer: </span>
                    <MathView math={item.quick_answer} />
                  </div>
                )}

                <div className="flex items-center justify-between text-[11px] text-ink-light pt-1">
                  <span className="flex items-center gap-1">
                    <Clock className="w-3 h-3" />
                    {formatDate(item.created_at)}
                  </span>
                  <span className="flex items-center gap-1 font-medium text-marigold-700 opacity-0 group-hover:opacity-100 transition-opacity">
                    Load solution <ArrowRight className="w-3 h-3" />
                  </span>
                </div>
              </div>
            ))
          )}
        </div>
      </aside>
    </div>
  );
}
