import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { motion } from 'framer-motion';
import { useAuth } from '../context/AuthContext';

const Home = () => {
  const navigate = useNavigate();
  const { user } = useAuth();
  const [token, setToken] = useState('');

  const handleTrackCase = (e) => {
    e.preventDefault();
    if (token) navigate(`/case/${token}`);
  };

  return (
    <div className="flex flex-col items-center justify-center w-full" style={{ minHeight: '60vh' }}>
      <motion.div
        className="glass-panel"
        style={{ maxWidth: '600px', width: '100%', textAlign: 'center' }}
        initial={{ scale: 0.9, opacity: 0 }}
        animate={{ scale: 1, opacity: 1 }}
        transition={{ duration: 0.5 }}
      >
        <h1 style={{ marginBottom: '1rem', color: 'var(--neon-blue)', fontSize: '3rem' }}>
          Patient Voice
        </h1>
        <p style={{ color: 'var(--text-muted)', marginBottom: '3rem', fontSize: '1.2rem' }}>
          Your feedback shapes our care. Securely submit and track your hospital experience.
        </p>

        <button 
          className="btn-neon" 
          style={{ width: '100%', marginBottom: '3rem', padding: '1rem', fontSize: '1.2rem' }}
          onClick={() => navigate('/submit')}
        >
          Submit a New Complaint
        </button>

        <div style={{ borderTop: '1px solid rgba(255,255,255,0.1)', paddingTop: '2rem', marginBottom: '2rem' }}>
          <h3 style={{ marginBottom: '1rem', color: 'var(--text-main)' }}>Track an Existing Anonymous Case</h3>
          <form onSubmit={handleTrackCase} className="flex gap-4">
            <input
              type="text"
              placeholder="Enter Tracking Token"
              className="input-glass"
              value={token}
              onChange={(e) => setToken(e.target.value)}
              required
            />
            <button type="submit" className="btn-neon" style={{ padding: '0.75rem 1.5rem', background: 'transparent', border: '1px solid var(--neon-purple)' }}>Track</button>
          </form>
        </div>

        {!user && (
          <div style={{ borderTop: '1px solid rgba(255,255,255,0.1)', paddingTop: '1.5rem' }}>
            <p style={{ color: 'var(--text-muted)', fontSize: '0.9rem' }}>
              Are you a registered patient or staff member?{' '}
              <button 
                onClick={() => navigate('/auth')} 
                style={{ background: 'none', border: 'none', color: 'var(--neon-pink)', cursor: 'pointer', fontWeight: 'bold', textDecoration: 'underline' }}
              >
                Log In / Register Here
              </button>
            </p>
          </div>
        )}
      </motion.div>
    </div>
  );
};

export default Home;
