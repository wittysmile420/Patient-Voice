import React, { useEffect, useState } from 'react';
import { motion } from 'framer-motion';
import { Activity, AlertTriangle, CheckCircle, Package, Clock, Users } from 'lucide-react';
import api from '../services/api';
import { useAuth } from '../context/AuthContext';

const ManagerDashboard = () => {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const { user } = useAuth();

  useEffect(() => {
    const fetchDashboard = async () => {
      try {
        const res = await api.get('/analytics/dashboard');
        setData(res.data);
      } catch (err) {
        console.error(err);
      } finally {
        setLoading(false);
      }
    };
    if (user && ['Manager', 'Admin', 'Triage'].includes(user.role)) {
      fetchDashboard();
    }
  }, [user]);

  if (!user || !['Manager', 'Admin', 'Triage'].includes(user.role)) {
    return <div className="glass-panel text-center">Unauthorized</div>;
  }

  if (loading) return <div className="text-center mt-4">Loading dashboard data...</div>;
  if (!data) return <div className="text-center mt-4 text-red-500">Failed to load analytics.</div>;

  const { summary, cases_by_department } = data;

  const cardVariants = {
    hidden: { opacity: 0, scale: 0.9 },
    visible: { opacity: 1, scale: 1, transition: { type: 'spring', bounce: 0.4, duration: 0.8 } }
  };

  return (
    <div className="flex flex-col w-full">
      <h2 style={{ marginBottom: '2rem', color: 'var(--neon-blue)' }}>Manager Analytics Dashboard</h2>
      
      <div className="grid" style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: '1.5rem', marginBottom: '2rem' }}>
        <motion.div variants={cardVariants} initial="hidden" animate="visible" className="glass-panel text-center">
          <Package size={32} color="var(--neon-blue)" style={{ margin: '0 auto 1rem' }} />
          <h3 style={{ fontSize: '3rem', margin: 0, color: 'white' }}>{summary.total_cases}</h3>
          <p style={{ color: 'var(--text-muted)' }}>Total Cases</p>
        </motion.div>
        
        <motion.div variants={cardVariants} initial="hidden" animate="visible" transition={{ delay: 0.1 }} className="glass-panel text-center">
          <Activity size={32} color="var(--neon-purple)" style={{ margin: '0 auto 1rem' }} />
          <h3 style={{ fontSize: '3rem', margin: 0, color: 'white' }}>{summary.open_cases}</h3>
          <p style={{ color: 'var(--text-muted)' }}>Open Cases</p>
        </motion.div>

        <motion.div variants={cardVariants} initial="hidden" animate="visible" transition={{ delay: 0.2 }} className="glass-panel text-center">
          <CheckCircle size={32} color="#00ff88" style={{ margin: '0 auto 1rem' }} />
          <h3 style={{ fontSize: '3rem', margin: 0, color: 'white' }}>{summary.resolved_cases}</h3>
          <p style={{ color: 'var(--text-muted)' }}>Resolved Cases</p>
        </motion.div>

        <motion.div variants={cardVariants} initial="hidden" animate="visible" transition={{ delay: 0.3 }} className="glass-panel text-center" style={{ borderColor: summary.sla_breached_cases > 0 ? 'var(--neon-pink)' : '' }}>
          <AlertTriangle size={32} color="var(--neon-pink)" style={{ margin: '0 auto 1rem' }} />
          <h3 style={{ fontSize: '3rem', margin: 0, color: 'var(--neon-pink)' }}>{summary.sla_breached_cases}</h3>
          <p style={{ color: 'var(--text-muted)' }}>SLA Breached</p>
        </motion.div>
      </div>

      <div className="flex gap-4 flex-col lg:flex-row">
        <motion.div className="glass-panel flex-1">
          <h3 className="flex items-center gap-2 mb-4"><Clock size={20} color="var(--neon-blue)"/> Performance KPIs</h3>
          <div className="space-y-4">
            <div className="flex justify-between items-center p-3" style={{ background: 'rgba(0,0,0,0.3)', borderRadius: '8px' }}>
              <span>Avg Resolution Time</span>
              <span style={{ fontWeight: 'bold', color: 'var(--neon-blue)' }}>{summary.average_resolution_hours ? `${summary.average_resolution_hours} hrs` : 'N/A'}</span>
            </div>
            <div className="flex justify-between items-center p-3" style={{ background: 'rgba(0,0,0,0.3)', borderRadius: '8px' }}>
              <span>Avg First Response</span>
              <span style={{ fontWeight: 'bold', color: 'var(--neon-blue)' }}>{summary.average_first_response_hours ? `${summary.average_first_response_hours} hrs` : 'N/A'}</span>
            </div>
            <div className="flex justify-between items-center p-3" style={{ background: 'rgba(0,0,0,0.3)', borderRadius: '8px' }}>
              <span>SLA Breach Rate</span>
              <span style={{ fontWeight: 'bold', color: summary.sla_breach_rate > 10 ? 'var(--neon-pink)' : '#00ff88' }}>
                {summary.sla_breach_rate !== null ? `${summary.sla_breach_rate}%` : '0%'}
              </span>
            </div>
          </div>
        </motion.div>

        <motion.div className="glass-panel flex-1">
          <h3 className="flex items-center gap-2 mb-4"><Users size={20} color="var(--neon-purple)"/> Cases by Department</h3>
          <div className="space-y-2">
            {cases_by_department.map(dept => (
              <div key={dept.department_name} className="flex justify-between items-center p-2" style={{ borderBottom: '1px solid rgba(255,255,255,0.1)' }}>
                <span>{dept.department_name}</span>
                <span className="badge badge-purple">{dept.count}</span>
              </div>
            ))}
            {cases_by_department.length === 0 && <p className="text-muted">No data available.</p>}
          </div>
        </motion.div>
      </div>
    </div>
  );
};

export default ManagerDashboard;
