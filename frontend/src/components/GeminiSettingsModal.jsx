import React, { useState, useEffect } from 'react';
import {
  X,
  Sparkles,
  Key,
  CheckCircle2,
  AlertCircle,
  Loader2,
  Trash2,
  ExternalLink,
  Cpu
} from 'lucide-react';

const GEMINI_MODELS = [
  { id: 'gemini-3.5-flash-lite', label: 'Gemini 3.5 Flash Lite (Recommended — Fast & Reliable)' },
  { id: 'gemini-3.5-flash', label: 'Gemini 3.5 Flash (Balanced Reasoning)' },
  { id: 'gemini-flash-latest', label: 'Gemini Flash Latest' },
  { id: 'gemini-pro-latest', label: 'Gemini Pro Latest (Deepest Reasoning)' },
];

export default function GeminiSettingsModal({
  isOpen,
  onClose,
  apiKey,
  model,
  useAi,
  serverConfigured,
  onSave,
  onTestConnection,
}) {
  const [draftKey, setDraftKey] = useState(apiKey || '');
  const [draftModel, setDraftModel] = useState(model || 'gemini-3.5-flash-lite');
  const [draftUseAi, setDraftUseAi] = useState(useAi !== false);
  const [testing, setTesting] = useState(false);
  const [testResult, setTestResult] = useState(null);

  useEffect(() => {
    if (isOpen) {
      setDraftKey(apiKey || '');
      setDraftModel(model || 'gemini-3.5-flash-lite');
      setDraftUseAi(useAi !== false);
      setTestResult(null);
    }
  }, [isOpen, apiKey, model, useAi]);

  if (!isOpen) return null;

  const handleTest = async () => {
    setTesting(true);
    setTestResult(null);
    try {
      const res = await onTestConnection(draftKey.trim(), draftModel);
      setTestResult(res);
    } catch (err) {
      setTestResult({ ok: false, message: err.message || 'Connection test failed' });
    } finally {
      setTesting(false);
    }
  };

  const handleSave = (e) => {
    e.preventDefault();
    onSave({
      apiKey: draftKey.trim(),
      model: draftModel,
      useAi: draftUseAi,
    });
    onClose();
  };

  const handleClearKey = () => {
    setDraftKey('');
    setTestResult(null);
    onSave({
      apiKey: '',
      model: draftModel,
      useAi: draftUseAi,
    });
  };

  return (
    <div
      className="fixed inset-0 z-50 overflow-y-auto bg-black/50 backdrop-blur-sm flex items-center justify-center p-4"
      onClick={onClose}
    >
      <div
        className="w-full max-w-lg bg-white rounded-3xl border border-paper-border shadow-2xl overflow-hidden animate-step-in"
        onClick={(e) => e.stopPropagation()}
      >
        {/* Header */}
        <div className="bg-gradient-to-r from-paper-100 to-marigold-50 p-6 border-b border-paper-border relative">
          <button
            onClick={onClose}
            className="absolute top-4 right-4 p-1.5 rounded-full hover:bg-paper-200 text-ink-light transition-colors"
            aria-label="Close Gemini AI settings"
          >
            <X className="w-5 h-5" />
          </button>

          <div className="w-11 h-11 rounded-2xl bg-marigold-500 text-amber-950 flex items-center justify-center mb-3 shadow-md">
            <Sparkles className="w-6 h-6" />
          </div>
          <h3 className="font-bold text-ink font-handwriting text-3xl leading-none">
            Google Gemini AI Engine
          </h3>
          <p className="text-xs text-ink-light mt-1">
            Combine SymPy&apos;s exact symbolic math with Gemini AI for rich, descriptive step-by-step teaching &amp; handwritten OCR.
          </p>
        </div>

        <form onSubmit={handleSave} className="p-6 space-y-4">
          {serverConfigured && !draftKey && (
            <div className="p-3 rounded-xl bg-emerald-50 border border-emerald-200 text-emerald-900 text-xs flex items-center gap-2">
              <CheckCircle2 className="w-4 h-4 text-emerald-600 shrink-0" />
              <span>
                A <code className="font-mono font-semibold">GEMINI_API_KEY</code> is already active in the backend <code className="font-mono">.env</code>. You can still override it below.
              </span>
            </div>
          )}

          {/* Enable Toggle */}
          <label className="flex items-center justify-between p-3.5 rounded-2xl bg-paper-100 border border-paper-border cursor-pointer">
            <div>
              <div className="text-xs font-bold text-ink">Enable AI Pedagogical Explanations</div>
              <div className="text-[11px] text-ink-light">
                Enhances step explanations, tips, and mistake alerts using Gemini + SymPy
              </div>
            </div>
            <input
              type="checkbox"
              checked={draftUseAi}
              onChange={(e) => setDraftUseAi(e.target.checked)}
              className="w-4 h-4 accent-amber-600 rounded"
            />
          </label>

          {/* API Key Input */}
          <div className="space-y-1.5">
            <div className="flex items-center justify-between">
              <label className="text-xs font-semibold text-ink flex items-center gap-1.5">
                <Key className="w-3.5 h-3.5 text-marigold-600" />
                <span>Gemini API Key</span>
              </label>
              <a
                href="https://aistudio.google.com/apikey"
                target="_blank"
                rel="noreferrer"
                className="text-[11px] text-marigold-700 hover:underline font-medium flex items-center gap-1"
              >
                <span>Get API key</span>
                <ExternalLink className="w-3 h-3" />
              </a>
            </div>
            <div className="flex items-center gap-2">
              <input
                type="password"
                value={draftKey}
                onChange={(e) => setDraftKey(e.target.value)}
                placeholder="AIzaSy..."
                className="flex-1 px-3.5 py-2.5 rounded-xl bg-paper-50 border border-paper-border text-ink font-mono text-xs focus:outline-none focus:ring-2 focus:ring-marigold-500"
              />
              {draftKey && (
                <button
                  type="button"
                  onClick={handleClearKey}
                  className="p-2.5 rounded-xl border border-paper-border text-ink-light hover:text-red-600 hover:bg-red-50 transition-colors"
                  title="Clear saved key"
                >
                  <Trash2 className="w-4 h-4" />
                </button>
              )}
            </div>
            <p className="text-[11px] text-ink-light">
              Stored locally in your browser (<code className="font-mono">localStorage</code>) and sent only to your local backend when solving or scanning.
            </p>
          </div>

          {/* Model Selector */}
          <div className="space-y-1.5">
            <label className="text-xs font-semibold text-ink flex items-center gap-1.5">
              <Cpu className="w-3.5 h-3.5 text-marigold-600" />
              <span>Gemini Model</span>
            </label>
            <select
              value={draftModel}
              onChange={(e) => setDraftModel(e.target.value)}
              className="w-full px-3.5 py-2.5 rounded-xl bg-paper-50 border border-paper-border text-ink text-xs font-medium focus:outline-none focus:ring-2 focus:ring-marigold-500"
            >
              {GEMINI_MODELS.map((m) => (
                <option key={m.id} value={m.id}>
                  {m.label}
                </option>
              ))}
            </select>
          </div>

          {/* Test Result */}
          {testResult && (
            <div
              className={`p-3 rounded-xl border text-xs flex items-start gap-2 ${
                testResult.ok
                  ? 'bg-emerald-50 border-emerald-200 text-emerald-900'
                  : 'bg-red-50 border-red-200 text-red-900'
              }`}
            >
              {testResult.ok ? (
                <CheckCircle2 className="w-4 h-4 text-emerald-600 shrink-0 mt-0.5" />
              ) : (
                <AlertCircle className="w-4 h-4 text-red-600 shrink-0 mt-0.5" />
              )}
              <span>{testResult.message}</span>
            </div>
          )}

          {/* Actions */}
          <div className="flex items-center justify-between gap-3 pt-2 border-t border-paper-border">
            <button
              type="button"
              onClick={handleTest}
              disabled={testing || (!draftKey.trim() && !serverConfigured)}
              className="px-4 py-2.5 rounded-xl bg-paper-100 hover:bg-paper-200 border border-paper-border text-ink text-xs font-semibold flex items-center gap-1.5 disabled:opacity-50 transition-colors"
            >
              {testing ? (
                <>
                  <Loader2 className="w-3.5 h-3.5 animate-spin" />
                  <span>Testing...</span>
                </>
              ) : (
                <span>Test Connection</span>
              )}
            </button>

            <div className="flex items-center gap-2">
              <button
                type="button"
                onClick={onClose}
                className="px-4 py-2.5 rounded-xl text-xs font-medium text-ink-light hover:bg-paper-100 transition-colors"
              >
                Cancel
              </button>
              <button
                type="submit"
                className="px-5 py-2.5 rounded-xl bg-marigold-500 hover:bg-marigold-600 text-amber-950 text-xs font-bold shadow-sm transition-colors"
              >
                Save &amp; Apply
              </button>
            </div>
          </div>
        </form>
      </div>
    </div>
  );
}

