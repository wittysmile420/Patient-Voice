import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { motion, AnimatePresence } from 'framer-motion';
import { useAuth } from '../context/AuthContext';

const Auth = () => {
  const [isLogin, setIsLogin] = useState(true);
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [name, setName] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);
  const { login, register } = useAuth();
  const navigate = useNavigate();

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setLoading(true);
    try {
      if (isLogin) {
        await login(email, password);
      } else {
        await register(name, email, password);
      }
      navigate('/');
    } catch (err) {
      const detail = err.response?.data?.detail;
      if (typeof detail === 'string') {
        setError(detail);
      } else if (Array.isArray(detail)) {
        setError(detail.map(d => d.msg).join(', '));
      } else {
        setError('Authentication failed. Please check your credentials.');
      }
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="flex flex-col items-center justify-center w-full" style={{ minHeight: '60vh' }}>
      <motion.div
        className="glass-panel"
        style={{ maxWidth: '420px', width: '100%', textAlign: 'center' }}
        initial={{ scale: 0.9, opacity: 0 }}
        animate={{ scale: 1, opacity: 1 }}
      >
        <div className="flex justify-between mb-4">
          <button 
            className="btn-neon"
            style={{ 
              width: '48%', 
              background: isLogin ? '' : 'transparent', 
              border: isLogin ? 'none' : '1px solid var(--neon-blue)',
              opacity: isLogin ? 1 : 0.5
            }}
            onClick={() => { setIsLogin(true); setError(''); }}
          >
            Login
          </button>
          <button 
            className="btn-neon"
            style={{ 
              width: '48%', 
              background: !isLogin ? '' : 'transparent', 
              border: !isLogin ? 'none' : '1px solid var(--neon-pink)',
              opacity: !isLogin ? 1 : 0.5
            }}
            onClick={() => { setIsLogin(false); setError(''); }}
          >
            Register
          </button>
        </div>

        <h2 style={{ marginBottom: '1.5rem', color: isLogin ? 'var(--neon-blue)' : 'var(--neon-pink)' }}>
          {isLogin ? 'Welcome Back' : 'Create Patient Account'}
        </h2>

        {error && <p style={{ color: 'var(--neon-pink)', marginBottom: '1rem', fontSize: '0.9rem' }}>{error}</p>}

        <form onSubmit={handleSubmit} className="flex flex-col gap-4 text-left">
          <AnimatePresence>
            {!isLogin && (
              <motion.div
                key="name-field"
                initial={{ height: 0, opacity: 0 }}
                animate={{ height: 'auto', opacity: 1 }}
                exit={{ height: 0, opacity: 0 }}
              >
                <label>Full Name</label>
                <input
                  type="text"
                  className="input-glass"
                  value={name}
                  onChange={(e) => setName(e.target.value)}
                  placeholder="John Doe"
                  required={!isLogin}
                />
              </motion.div>
            )}
          </AnimatePresence>
          <div>
            <label>Email Address</label>
            <input
              type="email"
              className="input-glass"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              placeholder="you@example.com"
              required
            />
          </div>
          <div>
            <label>Password</label>
            <input
              type="password"
              className="input-glass"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder="••••••••"
              required
            />
          </div>
          <button 
            type="submit" 
            className="btn-neon" 
            style={{ marginTop: '1rem' }}
            disabled={loading}
          >
            {loading ? 'Please wait...' : (isLogin ? 'Sign In' : 'Sign Up')}
          </button>
        </form>

        <div style={{ marginTop: '1.5rem', borderTop: '1px solid rgba(255,255,255,0.1)', paddingTop: '1rem' }}>
          <p style={{ color: 'var(--text-muted)', fontSize: '0.85rem' }}>
            {isLogin ? "Don't have an account? " : "Already registered? "}
            <button
              onClick={() => { setIsLogin(!isLogin); setError(''); }}
              style={{ background: 'none', border: 'none', color: 'var(--neon-blue)', cursor: 'pointer', textDecoration: 'underline' }}
            >
              {isLogin ? 'Register here' : 'Sign in instead'}
            </button>
          </p>
        </div>

        {isLogin && (
          <div style={{ marginTop: '1rem', padding: '1rem', background: 'rgba(0,0,0,0.3)', borderRadius: '8px', textAlign: 'left' }}>
            <p style={{ color: 'var(--text-muted)', fontSize: '0.8rem', marginBottom: '0.5rem' }}>Demo Accounts (password: <code>password123</code>)</p>
            <p style={{ color: 'var(--text-muted)', fontSize: '0.75rem', lineHeight: '1.6' }}>
              Admin: <span style={{ color: 'var(--neon-blue)' }}>admin@hospital.com</span><br/>
              Manager: <span style={{ color: 'var(--neon-blue)' }}>manager@hospital.com</span><br/>
              Triage: <span style={{ color: 'var(--neon-blue)' }}>triage@hospital.com</span><br/>
              Staff (Billing): <span style={{ color: 'var(--neon-blue)' }}>staff.billing@hospital.com</span><br/>
              Patient: <span style={{ color: 'var(--neon-blue)' }}>john.doe@example.com</span>
            </p>
          </div>
        )}
      </motion.div>
    </div>
  );
};

export default Auth;
