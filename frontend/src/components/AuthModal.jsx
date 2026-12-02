import React, { useState } from 'react';
import { 
  X, 
  Mail, 
  Lock, 
  User, 
  Sparkles, 
  ArrowRight,
  GraduationCap
} from 'lucide-react';

export default function AuthModal({ 
  isOpen, 
  onClose, 
  onLogin, 
  onRegister, 
  onGuestDemo 
}) {
  const [isRegister, setIsRegister] = useState(false);
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [name, setName] = useState('');
  const [error, setError] = useState(null);
  const [loading, setLoading] = useState(false);

  if (!isOpen) return null;

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError(null);
    setLoading(true);
    try {
      if (isRegister) {
        await onRegister({ email, password, name });
      } else {
        await onLogin({ email, password });
      }
      onClose();
    } catch (err) {
      setError(err.message || 'Authentication failed. Check your credentials.');
    } finally {
      setLoading(false);
    }
  };

  const handleDemoClick = async () => {
    setError(null);
    setLoading(true);
    try {
      await onGuestDemo();
      onClose();
    } catch (err) {
      setError(err.message || 'Could not launch demo account');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="fixed inset-0 z-50 overflow-y-auto bg-black/50 backdrop-blur-sm flex items-center justify-center p-4">
      <div 
        className="w-full max-w-md bg-white rounded-3xl border border-paper-border shadow-2xl overflow-hidden animate-step-in"
        onClick={(e) => e.stopPropagation()}
      >
        {/* Top Header */}
        <div className="bg-gradient-to-r from-paper-100 to-marigold-50/50 p-6 border-b border-paper-border relative">
          <button
            onClick={onClose}
            className="absolute top-4 right-4 p-1.5 rounded-full hover:bg-paper-200 text-ink-light transition-colors"
          >
            <X className="w-5 h-5" />
          </button>
          
          <div className="w-12 h-12 rounded-2xl bg-marigold-500 text-amber-950 flex items-center justify-center font-bold mb-3 shadow-md">
            <GraduationCap className="w-6 h-6" />
          </div>
          <h3 className="text-xl font-bold text-ink font-handwriting text-3xl">
            {isRegister ? 'Create Student Account' : 'Welcome to MathSolver'}
          </h3>
          <p className="text-xs text-ink-light mt-0.5">
            Save your problem history and track your step-by-step progress.
          </p>
        </div>

        {/* Body Form */}
        <div className="p-6 space-y-4">
          {error && (
            <div className="p-3 rounded-xl bg-red-50 border border-red-200 text-red-800 text-xs font-medium">
              {error}
            </div>
          )}

          {/* Quick Demo Button */}
          <button
            type="button"
            onClick={handleDemoClick}
            disabled={loading}
            className="w-full flex items-center justify-between p-3.5 rounded-2xl bg-gradient-to-r from-amber-100 to-marigold-100 hover:from-amber-200 hover:to-marigold-200 border border-marigold-300 text-amber-950 font-bold text-xs shadow-sm transition-all"
          >
            <div className="flex items-center gap-2">
              <Sparkles className="w-4 h-4 text-marigold-700" />
              <span>Continue as Instant Demo Student</span>
            </div>
            <ArrowRight className="w-4 h-4" />
          </button>

          <div className="relative flex py-1 items-center">
            <div className="flex-grow border-t border-paper-border"></div>
            <span className="flex-shrink mx-4 text-xs font-semibold text-ink-light uppercase">or email login</span>
            <div className="flex-grow border-t border-paper-border"></div>
          </div>

          <form onSubmit={handleSubmit} className="space-y-3">
            {isRegister && (
              <div>
                <label className="text-xs font-semibold text-ink-light block mb-1">Your Name</label>
                <div className="relative">
                  <User className="w-4 h-4 text-ink-light absolute left-3 top-3" />
                  <input
                    type="text"
                    required
                    value={name}
                    onChange={(e) => setName(e.target.value)}
                    placeholder="Alex Rivera"
                    className="w-full pl-9 pr-4 py-2.5 rounded-xl bg-paper-50 border border-paper-border text-xs focus:ring-2 focus:ring-marigold-500 focus:outline-none"
                  />
                </div>
              </div>
            )}

            <div>
              <label className="text-xs font-semibold text-ink-light block mb-1">Email Address</label>
              <div className="relative">
                <Mail className="w-4 h-4 text-ink-light absolute left-3 top-3" />
                <input
                  type="email"
                  required
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  placeholder="student@mathsolver.edu"
                  className="w-full pl-9 pr-4 py-2.5 rounded-xl bg-paper-50 border border-paper-border text-xs focus:ring-2 focus:ring-marigold-500 focus:outline-none"
                />
              </div>
            </div>

            <div>
              <label className="text-xs font-semibold text-ink-light block mb-1">Password</label>
              <div className="relative">
                <Lock className="w-4 h-4 text-ink-light absolute left-3 top-3" />
                <input
                  type="password"
                  required
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  placeholder="••••••••"
                  className="w-full pl-9 pr-4 py-2.5 rounded-xl bg-paper-50 border border-paper-border text-xs focus:ring-2 focus:ring-marigold-500 focus:outline-none"
                />
              </div>
            </div>

            <button
              type="submit"
              disabled={loading}
              className="w-full py-3 rounded-xl bg-ink hover:bg-ink-dark text-paper-50 font-bold text-xs shadow-md transition-colors disabled:opacity-50"
            >
              {loading ? 'Processing...' : (isRegister ? 'Sign Up' : 'Log In')}
            </button>
          </form>

          {/* Toggle Register / Login */}
          <div className="text-center pt-2">
            <button
              type="button"
              onClick={() => setIsRegister(!isRegister)}
              className="text-xs text-marigold-700 hover:text-marigold-800 font-semibold"
            >
              {isRegister ? 'Already have an account? Sign In' : "Don't have an account? Sign Up"}
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}
