import React, { useEffect, useState } from 'react';
import { motion } from 'framer-motion';
import { Activity, Clock, CheckCircle, Bell, PlusCircle } from 'lucide-react';
import { useNavigate } from 'react-router-dom';
import api from '../services/api';
import { useAuth } from '../context/AuthContext';

const PatientDashboard = () => {
  const [cases, setCases] = useState([]);
  const [loading, setLoading] = useState(true);
  const { user } = useAuth();
  const navigate = useNavigate();

  useEffect(() => {
    const fetchData = async () => {
      try {
        const res = await api.get('/cases/');
        setCases(res.data.cases);
      } catch (err) {
        console.error(err);
      } finally {
        setLoading(false);
      }
    };
    if (user && user.role === 'Patient') {
      fetchData();
    }
  }, [user]);

  if (!user || user.role !== 'Patient') {
    return <div className="glass-panel text-center">Unauthorized</div>;
  }

  const openCases = cases.filter(c => !['CLOSED', 'RESOLVED', 'REJECTED'].includes(c.status));
  const resolvedCases = cases.filter(c => ['RESOLVED', 'CLOSED'].includes(c.status));

  const cardVariants = {
    hidden: { opacity: 0, scale: 0.9 },
    visible: { opacity: 1, scale: 1, transition: { type: 'spring', bounce: 0.4, duration: 0.8 } }
  };

  return (
    <div className="flex flex-col w-full">
      <div className="flex justify-between items-center mb-8">
        <h2>Welcome back, <span style={{ color: 'var(--neon-blue)' }}>{user.name}</span></h2>
        <button 
          className="btn-neon flex items-center gap-2" 
          onClick={() => navigate('/submit')}
        >
          <PlusCircle size={18} /> New Case
        </button>
      </div>

      {/* Summary KPI Cards */}
      <div className="grid" style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: '1.5rem', marginBottom: '3rem' }}>
        <motion.div variants={cardVariants} initial="hidden" animate="visible" className="glass-panel text-center flex flex-col items-center">
          <Activity size={32} color="var(--neon-blue)" style={{ margin: '0 auto 1rem' }} />
          <h3 style={{ fontSize: '3rem', margin: 0, color: 'white' }}>{cases.length}</h3>
          <p style={{ color: 'var(--text-muted)' }}>Total Cases</p>
        </motion.div>
        
        <motion.div variants={cardVariants} initial="hidden" animate="visible" transition={{ delay: 0.1 }} className="glass-panel text-center flex flex-col items-center">
          <Clock size={32} color="var(--neon-purple)" style={{ margin: '0 auto 1rem' }} />
          <h3 style={{ fontSize: '3rem', margin: 0, color: 'white' }}>{openCases.length}</h3>
          <p style={{ color: 'var(--text-muted)' }}>In Progress</p>
        </motion.div>

        <motion.div variants={cardVariants} initial="hidden" animate="visible" transition={{ delay: 0.2 }} className="glass-panel text-center flex flex-col items-center">
          <CheckCircle size={32} color="#00ff88" style={{ margin: '0 auto 1rem' }} />
          <h3 style={{ fontSize: '3rem', margin: 0, color: 'white' }}>{resolvedCases.length}</h3>
          <p style={{ color: 'var(--text-muted)' }}>Resolved</p>
        </motion.div>
      </div>

      <div className="flex gap-6 flex-col lg:flex-row">
        {/* Case List */}
        <motion.div className="glass-panel flex-2 w-full lg:w-2/3">
          <h3 className="mb-4">My Cases</h3>
          {loading ? (
            <p className="text-muted text-center">Loading cases...</p>
          ) : cases.length === 0 ? (
            <div className="text-center p-8 border border-white/10 rounded-xl bg-black/20">
              <p className="text-muted mb-4">You don't have any cases yet.</p>
              <button className="btn-neon" onClick={() => navigate('/submit')}>Submit your first case</button>
            </div>
          ) : (
            <div className="space-y-4">
              {cases.map((c, i) => (
                <motion.div 
                  key={c.id}
                  initial={{ opacity: 0, y: 10 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ delay: i * 0.05 }}
                  className="flex justify-between items-center p-4 bg-black/20 rounded-xl border border-white/5 cursor-pointer hover:bg-black/40 hover:border-white/20 transition-all"
                  onClick={() => navigate(`/case/${c.id}`)}
                >
                  <div className="flex flex-col">
                    <span className="font-bold text-lg mb-1">{c.title}</span>
                    <span className="text-sm text-muted">
                      Opened: {new Date(c.created_at).toLocaleDateString()} | ID: #{c.id}
                    </span>
                  </div>
                  
                  <div className="flex gap-2">
                    <span className={`badge ${['CLOSED', 'RESOLVED'].includes(c.status) ? 'badge-purple' : 'badge-blue'}`}>
                      {c.status}
                    </span>
                  </div>
                </motion.div>
              ))}
            </div>
          )}
        </motion.div>

        {/* Notifications or Activity side panel */}
        <motion.div className="glass-panel flex-1 h-fit w-full lg:w-1/3">
          <h3 className="flex items-center gap-2 mb-4"><Bell size={20} color="var(--neon-pink)"/> Alerts</h3>
          <div className="p-4 bg-black/20 rounded-xl border border-pink-500/20 text-sm">
            <p className="mb-2" style={{ color: 'var(--neon-pink)' }}>Remember:</p>
            <p className="text-muted">You can leave a Satisfaction Rating on any case once it has been officially marked as <strong>CLOSED</strong>. Your feedback helps us improve hospital quality!</p>
          </div>
        </motion.div>
      </div>
    </div>
  );
};

export default PatientDashboard;
