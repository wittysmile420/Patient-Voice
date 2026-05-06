import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { motion } from 'framer-motion';
import api from '../services/api';
import { useAuth } from '../context/AuthContext';
import { Search, Filter } from 'lucide-react';

const StaffInbox = () => {
  const [cases, setCases] = useState([]);
  const [loading, setLoading] = useState(true);
  const [filter, setFilter] = useState('all'); // all, open, breached
  const navigate = useNavigate();
  const { user } = useAuth();

  useEffect(() => {
    const fetchCases = async () => {
      try {
        const res = await api.get('/cases/');
        setCases(res.data.cases);
      } catch (err) {
        console.error("Failed to load cases", err);
      } finally {
        setLoading(false);
      }
    };
    if (user) {
      fetchCases();
    }
  }, [user]);

  if (!user || user.role === 'Patient') return <div className="glass-panel text-center">Unauthorized</div>;

  const filteredCases = cases.filter(c => {
    if (filter === 'open') return ['SUBMITTED', 'ACKNOWLEDGED', 'IN_REVIEW', 'ACTION_REQUIRED', 'REOPENED'].includes(c.status);
    if (filter === 'breached') return c.sla_status === 'breached';
    return true;
  });

  return (
    <motion.div className="glass-panel w-full" layout>
      <div className="flex justify-between items-center mb-6" style={{ borderBottom: '1px solid rgba(255,255,255,0.1)', paddingBottom: '1.5rem', flexWrap: 'wrap', gap: '1rem' }}>
        <h2><span style={{ color: 'var(--neon-blue)' }}>Staff</span> Inbox</h2>
        
        <div className="flex gap-4 items-center flex-wrap">
          <select 
            className="input-glass" 
            style={{ width: 'auto', padding: '0.5rem 1rem' }}
            value={filter}
            onChange={e => setFilter(e.target.value)}
          >
            <option value="all" style={{ color: 'black' }}>All Cases</option>
            <option value="open" style={{ color: 'black' }}>Open Cases</option>
            <option value="breached" style={{ color: 'black' }}>SLA Breached</option>
          </select>

          <div className="relative">
            <Search className="absolute left-3 top-2.5" size={18} color="rgba(255,255,255,0.5)" />
            <input type="text" className="input-glass" placeholder="Search..." style={{ paddingLeft: '2.5rem', padding: '0.5rem 1rem 0.5rem 2.5rem' }} />
          </div>
        </div>
      </div>

      {loading ? (
        <div className="text-center py-8">Loading cases...</div>
      ) : (
        <div className="space-y-4">
          {filteredCases.map((c, i) => (
            <motion.div 
              key={c.id}
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: i * 0.05 }}
              className="flex justify-between items-center"
              style={{ 
                padding: '1.5rem', 
                background: 'rgba(0,0,0,0.2)', 
                borderRadius: '12px',
                border: c.is_escalated ? '1px solid var(--neon-pink)' : (c.sla_status === 'breached' ? '1px solid rgba(255,0,0,0.5)' : '1px solid transparent'),
                cursor: 'pointer'
              }}
              onClick={() => navigate(`/case/${c.id}`)}
              whileHover={{ scale: 1.01, background: 'rgba(0,0,0,0.4)' }}
            >
              <div className="flex flex-col">
                <span style={{ fontWeight: 800, fontSize: '1.1rem', marginBottom: '0.25rem' }}>{c.title}</span>
                <span style={{ color: 'var(--text-muted)', fontSize: '0.85rem' }}>
                  ID: #{c.id} | Opened: {new Date(c.created_at).toLocaleDateString()} | Dept: {c.department_name || 'None'}
                </span>
              </div>
              
              <div className="flex gap-2 items-center flex-wrap justify-end">
                <span className="badge badge-purple">{c.priority}</span>
                <span className="badge badge-blue">{c.status}</span>
                {c.sla_status === 'breached' && <span className="badge badge-pink">BREACHED</span>}
                {c.is_escalated && <span className="badge badge-pink">ESCALATED</span>}
              </div>
            </motion.div>
          ))}
          {filteredCases.length === 0 && <p style={{ textAlign: 'center', color: 'var(--text-muted)', padding: '2rem' }}>No cases found.</p>}
        </div>
      )}
    </motion.div>
  );
};

export default StaffInbox;
