import React, { useState, useEffect } from 'react';
import Header from './components/Header';
import CapturePanel from './components/CapturePanel';
import EquationEditor from './components/EquationEditor';
import SolutionViewer from './components/SolutionViewer';
import SimilarProblemCard from './components/SimilarProblemCard';
import HistoryDrawer from './components/HistoryDrawer';
import AuthModal from './components/AuthModal';
import GeminiSettingsModal from './components/GeminiSettingsModal';
import { 
  Sparkles, 
  HelpCircle, 
  BookOpen, 
  Layers, 
  Flame, 
  Check, 
  ArrowRight,
  TrendingUp,
  AlertCircle
} from 'lucide-react';

const API_BASE = window.location.port === '3000' ? '/api' : 'http://127.0.0.1:8000/api';

export default function App() {
  // State
  const [equation, setEquation] = useState('x^2 - 5x + 6 = 0');
  const [capturedImage, setCapturedImage] = useState(null);
  const [ocrConfidence, setOcrConfidence] = useState(null);
  const [ocrMessage, setOcrMessage] = useState(null);
  const [ocrAlternatives, setOcrAlternatives] = useState([]);
  const [solveError, setSolveError] = useState(null);
  
  const [solution, setSolution] = useState(null);
  const [similarProblem, setSimilarProblem] = useState(null);
  const [samples, setSamples] = useState([]);
  const [history, setHistory] = useState([]);

  // UI State
  const [teachingMode, setTeachingMode] = useState(true);
  const [isScanning, setIsScanning] = useState(false);
  const [isSolving, setIsSolving] = useState(false);
  const [isGeneratingSimilar, setIsGeneratingSimilar] = useState(false);
  const [isHistoryOpen, setIsHistoryOpen] = useState(false);
  const [isAuthOpen, setIsAuthOpen] = useState(false);
  const [isAiModalOpen, setIsAiModalOpen] = useState(false);

  // Google Gemini AI Settings
  const [geminiApiKey, setGeminiApiKey] = useState(() => localStorage.getItem('gemini_api_key') || '');
  const [geminiModel, setGeminiModel] = useState(() => localStorage.getItem('gemini_model') || 'gemini-3.5-flash-lite');
  const [useAi, setUseAi] = useState(() => localStorage.getItem('gemini_use_ai') !== 'false');
  const [serverGeminiConfigured, setServerGeminiConfigured] = useState(false);

  // User State
  const [user, setUser] = useState(null);
  const [token, setToken] = useState(localStorage.getItem('math_token') || null);

  const getAiHeaders = (overrideKey = geminiApiKey, overrideModel = geminiModel) => {
    const headers = {};
    if (overrideKey) headers['X-Gemini-Api-Key'] = overrideKey;
    if (overrideModel) headers['X-Gemini-Model'] = overrideModel;
    return headers;
  };

  // Initial Load: Fetch AI status, samples, history, and auto-solve initial equation
  useEffect(() => {
    fetchAiStatus();
    fetchSamples();
    fetchHistory();
    if (token) {
      fetchCurrentUser(token);
    }
    // Auto-solve initial demo problem
    handleSolve('x^2 - 5x + 6 = 0');
  }, []);

  const fetchAiStatus = async () => {
    try {
      const res = await fetch(`${API_BASE}/ai/status`);
      if (res.ok) {
        const data = await res.json();
        setServerGeminiConfigured(Boolean(data.gemini_configured));
      }
    } catch (e) {
      console.warn("Could not fetch AI status:", e);
    }
  };

  const fetchSamples = async () => {
    try {
      const res = await fetch(`${API_BASE}/samples`);
      if (res.ok) {
        const data = await res.json();
        setSamples(data);
      }
    } catch (e) {
      console.warn("Could not fetch samples:", e);
    }
  };

  const fetchHistory = async () => {
    try {
      const headers = token ? { 'Authorization': `Bearer ${token}` } : {};
      const res = await fetch(`${API_BASE}/history`, { headers });
      if (res.ok) {
        const data = await res.json();
        setHistory(data);
      }
    } catch (e) {
      console.warn("Could not fetch history:", e);
    }
  };

  const fetchCurrentUser = async (authToken) => {
    try {
      const res = await fetch(`${API_BASE}/auth/me`, {
        headers: { 'Authorization': `Bearer ${authToken}` }
      });
      if (res.ok) {
        const data = await res.json();
        setUser(data);
      } else {
        localStorage.removeItem('math_token');
        setToken(null);
      }
    } catch (e) {
      console.warn("Auth error:", e);
    }
  };

  // OCR Action
  const handleImageCaptured = async (base64Image) => {
    setCapturedImage(base64Image);
    setIsScanning(true);
    setOcrMessage("Scanning image with Math OCR...");
    setSolveError(null);
    try {
      const res = await fetch(`${API_BASE}/ocr/recognize`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          ...getAiHeaders(),
        },
        body: JSON.stringify({ image_base64: base64Image })
      });
      if (res.ok) {
        const data = await res.json();
        const extracted = data.latex || 'x^2 - 5x + 6 = 0';
        setEquation(extracted);
        setOcrConfidence(data.confidence || 0.92);
        setOcrAlternatives(data.alternatives || []);
        setOcrMessage(data.message || "Math expression recognized! Solving step-by-step...");
        // Auto-solve immediately so the output is shown to the student!
        handleSolve(extracted);
      } else {
        setOcrMessage("Could not recognize formula from image. You can type or edit the equation below.");
      }
    } catch (e) {
      console.error("OCR error:", e);
      setOcrMessage("OCR service error. You can still type or edit the equation manually below.");
    } finally {
      setIsScanning(false);
    }
  };

  const handleSampleSelected = (sample) => {
    setCapturedImage(null);
    setEquation(sample.expression || sample.latex);
    setOcrConfidence(1.0);
    setOcrAlternatives([]);
    setOcrMessage(`Loaded sample: ${sample.title}`);
    handleSolve(sample.expression || sample.latex);
  };

  // Solve Action
  const handleSolve = async (exprToSolve = equation, aiOverride = null) => {
    if (!exprToSolve || !exprToSolve.trim()) return;
    setIsSolving(true);
    setSolveError(null);
    const activeKey = aiOverride ? aiOverride.apiKey : geminiApiKey;
    const activeModel = aiOverride ? aiOverride.model : geminiModel;
    const activeUseAi = aiOverride ? aiOverride.useAi : useAi;
    try {
      const headers = {
        'Content-Type': 'application/json',
        ...getAiHeaders(activeKey, activeModel),
      };
      if (token) headers['Authorization'] = `Bearer ${token}`;

      const res = await fetch(`${API_BASE}/solve`, {
        method: 'POST',
        headers,
        body: JSON.stringify({
          expression: exprToSolve,
          mode: teachingMode ? 'detailed' : 'quick',
          use_ai: activeUseAi,
        })
      });

      if (res.ok) {
        const solData = await res.json();
        setSolution(solData);
        // Refresh history
        fetchHistory();
        // Generate a companion similar problem
        generateSimilarProblem(solData.topic, solData.subtopic, 'medium');
      } else {
        const errData = await res.json().catch(() => ({}));
        setSolveError(errData.detail || "Unable to solve equation. Please check mathematical syntax.");
      }
    } catch (e) {
      console.error("Solve error:", e);
      setSolveError("Cannot connect to backend server at http://127.0.0.1:8000. Please ensure backend is running.");
    } finally {
      setIsSolving(false);
    }
  };

  // Generate Similar Problem
  const generateSimilarProblem = async (topic = 'algebra', subtopic = 'quadratic_equation', difficulty = 'medium') => {
    setIsGeneratingSimilar(true);
    try {
      const res = await fetch(`${API_BASE}/generate-similar`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ topic, subtopic, difficulty })
      });
      if (res.ok) {
        const data = await res.json();
        setSimilarProblem(data);
      }
    } catch (e) {
      console.warn("Could not generate similar problem:", e);
    } finally {
      setIsGeneratingSimilar(false);
    }
  };

  // Auth Handlers
  const handleLogin = async ({ email, password }) => {
    const res = await fetch(`${API_BASE}/auth/login`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ email, password })
    });
    if (!res.ok) {
      const err = await res.json();
      throw new Error(err.detail || 'Login failed');
    }
    const data = await res.json();
    setToken(data.access_token);
    setUser(data.user);
    localStorage.setItem('math_token', data.access_token);
    fetchHistory();
  };

  const handleRegister = async ({ email, password, name }) => {
    const res = await fetch(`${API_BASE}/auth/register`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ email, password, name })
    });
    if (!res.ok) {
      const err = await res.json();
      throw new Error(err.detail || 'Registration failed');
    }
    const data = await res.json();
    setToken(data.access_token);
    setUser(data.user);
    localStorage.setItem('math_token', data.access_token);
    fetchHistory();
  };

  const handleGuestDemo = async () => {
    // Log into seeded demo student account
    await handleLogin({ email: 'student@mathsolver.edu', password: 'studymath123' });
  };

  const handleLogout = () => {
    localStorage.removeItem('math_token');
    setToken(null);
    setUser(null);
    fetchHistory();
  };

  const handleToggleFavorite = async (id) => {
    try {
      const res = await fetch(`${API_BASE}/history/${id}/toggle-favorite`, { method: 'POST' });
      if (res.ok) {
        fetchHistory();
      }
    } catch (e) {
      console.warn(e);
    }
  };

  const handleDeleteProblem = async (id) => {
    try {
      const res = await fetch(`${API_BASE}/history/${id}`, { method: 'DELETE' });
      if (res.ok) {
        fetchHistory();
      }
    } catch (e) {
      console.warn(e);
    }
  };

  const handleSaveAiSettings = ({ apiKey, model, useAi: nextUseAi }) => {
    setGeminiApiKey(apiKey);
    setGeminiModel(model);
    setUseAi(nextUseAi);
    if (apiKey) {
      localStorage.setItem('gemini_api_key', apiKey);
    } else {
      localStorage.removeItem('gemini_api_key');
    }
    localStorage.setItem('gemini_model', model);
    localStorage.setItem('gemini_use_ai', String(nextUseAi));

    if (equation && equation.trim()) {
      handleSolve(equation, { apiKey, model, useAi: nextUseAi });
    }
  };

  const handleTestAiConnection = async (keyToTest, modelToTest) => {
    const res = await fetch(`${API_BASE}/ai/test`, {
      method: 'POST',
      headers: getAiHeaders(keyToTest, modelToTest),
    });
    if (!res.ok) {
      throw new Error(`HTTP ${res.status}`);
    }
    return await res.json();
  };

  const aiEnabled = useAi && (Boolean(geminiApiKey) || serverGeminiConfigured);

  return (
    <div className="min-h-screen bg-grid-notebook flex flex-col font-sans">
      {/* Top Notebook Header */}
      <Header
        teachingMode={teachingMode}
        setTeachingMode={setTeachingMode}
        onOpenHistory={() => setIsHistoryOpen(true)}
        user={user}
        onOpenAuth={() => setIsAuthOpen(true)}
        onLogout={handleLogout}
        historyCount={history.length}
        aiEnabled={aiEnabled}
        onOpenAiSettings={() => setIsAiModalOpen(true)}
      />

      {/* Main Content Body */}
      <main className="flex-1 max-w-6xl w-full mx-auto px-4 sm:px-6 py-8 space-y-8">
        
        {/* Notebook Intro Banner */}
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 p-6 rounded-3xl bg-white border border-paper-border shadow-notebook">
          <div className="space-y-1">
            <div className="flex items-center gap-2">
              <span className="w-2.5 h-2.5 rounded-full bg-marigold-500 animate-pulse"></span>
              <span className="text-xs uppercase font-bold tracking-wider text-marigold-800">
                Visual Step-by-Step Math Engine
              </span>
            </div>
            <h2 className="text-2xl sm:text-3xl font-bold text-ink font-handwriting text-4xl">
              Turn Photographed Math into Clear Explanations
            </h2>
            <p className="text-xs sm:text-sm text-ink-light max-w-2xl">
              Upload handwritten problems, verify equations, and master complex mathematics through guided step-by-step reasoning and mistake prevention.
            </p>
          </div>

          <div className="flex items-center gap-2">
            <button
              onClick={() => handleSampleSelected({ expression: 'x^2 - 5x + 6 = 0', title: 'Quadratic Equation' })}
              className="px-3 py-1.5 rounded-xl bg-paper-100 hover:bg-marigold-100 border border-paper-border text-xs font-semibold text-ink transition-colors"
            >
              📐 Quadratic
            </button>
            <button
              onClick={() => handleSampleSelected({ expression: '3x + 7 = 22', title: 'Linear Equation' })}
              className="px-3 py-1.5 rounded-xl bg-paper-100 hover:bg-marigold-100 border border-paper-border text-xs font-semibold text-ink transition-colors"
            >
              📏 Linear
            </button>
            <button
              onClick={() => handleSampleSelected({ expression: 'd/dx (x^3 - 4x + 5)', title: 'Calculus Derivative' })}
              className="px-3 py-1.5 rounded-xl bg-paper-100 hover:bg-marigold-100 border border-paper-border text-xs font-semibold text-ink transition-colors"
            >
              ∫ Calculus
            </button>
          </div>
        </div>

        {/* 2-Column or Stacked Main Workflow */}
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-8">
          
          {/* Left Column: Image Capture & Verification (5 cols on lg) */}
          <div className="lg:col-span-5 space-y-6">
            <CapturePanel
              onImageCaptured={handleImageCaptured}
              onSampleSelected={handleSampleSelected}
              samples={samples}
              isScanning={isScanning}
              capturedImage={capturedImage}
              onClearImage={() => setCapturedImage(null)}
            />

            <EquationEditor
              equation={equation}
              setEquation={setEquation}
              onSolve={() => handleSolve(equation)}
              isSolving={isSolving}
              ocrConfidence={ocrConfidence}
              ocrMessage={ocrMessage}
              ocrAlternatives={ocrAlternatives}
              solveError={solveError}
              capturedImage={capturedImage}
              onClearImage={() => setCapturedImage(null)}
            />
          </div>

          {/* Right Column: Step-by-Step Solution & Practice (7 cols on lg) */}
          <div className="lg:col-span-7 space-y-6">
            {solution ? (
              <>
                <SolutionViewer
                  solution={solution}
                  teachingMode={teachingMode}
                  capturedImage={capturedImage}
                  onTrySimilar={() => generateSimilarProblem(solution.topic, solution.subtopic, 'medium')}
                  onOpenAiSettings={() => setIsAiModalOpen(true)}
                />

                {similarProblem && (
                  <SimilarProblemCard
                    similarProblem={similarProblem}
                    onGenerateNew={(diff) => generateSimilarProblem(solution.topic, solution.subtopic, diff)}
                    onLoadProblem={(probStr) => {
                      setEquation(probStr);
                      handleSolve(probStr);
                      window.scrollTo({ top: 300, behavior: 'smooth' });
                    }}
                    isGenerating={isGeneratingSimilar}
                  />
                )}
              </>
            ) : (
              <div className="notebook-sheet p-12 text-center text-ink-light space-y-3 border border-paper-border">
                <BookOpen className="w-12 h-12 mx-auto text-marigold-400" />
                <h3 className="text-lg font-bold text-ink font-handwriting text-2xl">
                  Your Notebook is Ready
                </h3>
                <p className="text-xs max-w-md mx-auto">
                  Snap a photo of your math assignment, upload an image, or pick a sample equation on the left to see the complete step-by-step proof.
                </p>
              </div>
            )}
          </div>
        </div>
      </main>

      {/* Slide-over Problem History Drawer */}
      <HistoryDrawer
        isOpen={isHistoryOpen}
        onClose={() => setIsHistoryOpen(false)}
        history={history}
        onSelectProblem={(item) => {
          setEquation(item.raw_input || item.latex_input);
          setSolution(item.solution_data);
          generateSimilarProblem(item.topic, item.solution_data?.subtopic, 'medium');
        }}
        onToggleFavorite={handleToggleFavorite}
        onDeleteProblem={handleDeleteProblem}
      />

      {/* Auth / Demo Modal */}
      <AuthModal
        isOpen={isAuthOpen}
        onClose={() => setIsAuthOpen(false)}
        onLogin={handleLogin}
        onRegister={handleRegister}
        onGuestDemo={handleGuestDemo}
      />

      {/* Google Gemini AI Settings Modal */}
      <GeminiSettingsModal
        isOpen={isAiModalOpen}
        onClose={() => setIsAiModalOpen(false)}
        apiKey={geminiApiKey}
        model={geminiModel}
        useAi={useAi}
        serverConfigured={serverGeminiConfigured}
        onSave={handleSaveAiSettings}
        onTestConnection={handleTestAiConnection}
      />

      {/* Sticky Notebook Footer */}
      <footer className="mt-auto border-t border-paper-border bg-paper-100/80 py-4 text-center text-xs text-ink-light">
        <p className="font-medium">
          MathSolver Final Year Project (FYP) — Hybrid SymPy + Google Gemini AI Engine
        </p>
      </footer>
    </div>
  );
}
