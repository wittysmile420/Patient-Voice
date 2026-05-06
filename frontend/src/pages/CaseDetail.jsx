import React, { useEffect, useState } from 'react';
import { useParams, useLocation } from 'react-router-dom';
import { motion } from 'framer-motion';
import api from '../services/api';
import { useAuth } from '../context/AuthContext';
import { MessageSquare, Clock, AlertTriangle, Star, ShieldAlert } from 'lucide-react';

const StarRating = ({ onSubmit }) => {
  const [hovered, setHovered] = useState(0);
  const [selected, setSelected] = useState(0);
  const [comment, setComment] = useState('');
  const [submitted, setSubmitted] = useState(false);

  const handleSubmit = async () => {
    if (selected === 0) return;
    await onSubmit(selected, comment);
    setSubmitted(true);
  };

  if (submitted) {
    return (
      <div style={{ background: 'rgba(0,255,136,0.1)', border: '1px solid #00ff88', borderRadius: '12px', padding: '1rem', textAlign: 'center', marginBottom: '2rem' }}>
        <p style={{ color: '#00ff88', fontWeight: 'bold' }}>Thank you for your feedback!</p>
      </div>
    );
  }

  return (
    <div style={{ background: 'rgba(255,215,0,0.05)', border: '1px solid rgba(255,215,0,0.3)', borderRadius: '12px', padding: '1.5rem', marginBottom: '2rem' }}>
      <h4 style={{ color: '#ffd700', marginBottom: '0.5rem' }}>Rate Your Resolution</h4>
      <p style={{ color: 'var(--text-muted)', fontSize: '0.9rem', marginBottom: '1rem' }}>How satisfied were you with how this case was handled?</p>
      <div style={{ display: 'flex', gap: '0.5rem', marginBottom: '1rem' }}>
        {[1,2,3,4,5].map(star => (
          <motion.button key={star} whileHover={{ scale: 1.3 }} whileTap={{ scale: 0.9 }}
            onClick={() => setSelected(star)}
            onMouseEnter={() => setHovered(star)}
            onMouseLeave={() => setHovered(0)}
            style={{ background: 'transparent', border: 'none', cursor: 'pointer', padding: 0 }}
          >
            <Star size={36} fill={(hovered || selected) >= star ? '#ffd700' : 'transparent'} color={(hovered || selected) >= star ? '#ffd700' : 'rgba(255,255,255,0.3)'} />
          </motion.button>
        ))}
      </div>
      <textarea className="input-glass" rows="2" placeholder="Optional comment..." value={comment} onChange={e => setComment(e.target.value)} style={{ marginBottom: '1rem', fontSize: '0.9rem' }} />
      <button className="btn-neon" onClick={handleSubmit} disabled={selected === 0} style={{ padding: '0.5rem 1.5rem', opacity: selected === 0 ? 0.5 : 1 }}>Submit Rating</button>
    </div>
  );
};

const CaseDetail = () => {
  const { idOrToken } = useParams();
  const location = useLocation();
  const { user } = useAuth();
  
  const [caseData, setCaseData] = useState(null);
  const [messages, setMessages] = useState([]);
  const [newMessage, setNewMessage] = useState('');
  const [isInternal, setIsInternal] = useState(false);
  const [error, setError] = useState(null);

  const fetchCase = async () => {
    try {
      let caseRes;
      if (user) {
        // Logged-in user
        caseRes = await api.get(`/cases/${idOrToken}`);
      } else {
        // Anonymous user tracking
        caseRes = await api.get(`/cases/track/${idOrToken}`);
      }
      setCaseData(caseRes.data);

      // Fetch messages
      // For anonymous users in MVP, we can still try fetching if the backend allows it, 
      // but without auth token, it might fail. Let's try.
      try {
        const msgRes = await api.get(`/cases/${caseRes.data.id}/messages`);
        setMessages(msgRes.data);
      } catch (e) {
        setMessages([]); // May 401 if anonymous doesn't have token permission yet
      }
    } catch (err) {
      console.error('Failed to load case:', err);
      setError("Case not found or you don't have permission.");
    }
  };

  useEffect(() => {
    fetchCase();
  }, [idOrToken, user]);

  const handleSendMessage = async (e) => {
    e.preventDefault();
    if (!newMessage.trim()) return;
    try {
      await api.post(`/cases/${caseData.id}/messages`, { 
        message: newMessage, 
        is_internal: isInternal 
      });
      setNewMessage('');
      fetchCase();
    } catch (err) {
      alert("Error sending message. You must be logged in to send messages.");
    }
  };

  const updateStatus = async (newStatus) => {
    try {
      const payload = { status: newStatus };
      if (newStatus === 'CLOSED') {
        payload.resolution_summary = "Resolved by staff.";
        payload.closure_note = "Case closed after confirmation.";
      }
      await api.patch(`/cases/${caseData.id}`, payload);
      fetchCase();
    } catch (err) {
      alert("Error updating status.");
    }
  };

  const escalateCase = async () => {
    try {
      await api.patch(`/cases/${caseData.id}`, { is_escalated: true });
      fetchCase();
    } catch (err) {
      alert("Error escalating case.");
    }
  };

  if (error) return <div className="text-center mt-4 glass-panel text-red-500">{error}</div>;
  if (!caseData) return <div className="text-center mt-4">Loading...</div>;

  return (
    <div className="flex gap-4 flex-col lg:flex-row w-full">
      <motion.div className="glass-panel" style={{ flex: 2 }} layout>
        {location.state?.justSubmitted && (
          <div style={{ background: 'rgba(0, 240, 255, 0.1)', border: '1px solid var(--neon-blue)', padding: '1rem', borderRadius: '12px', marginBottom: '2rem' }}>
            <h3 style={{ color: 'var(--neon-blue)' }}>Case Submitted Successfully!</h3>
            {location.state.token && (
              <p>Please save this tracking token to check back later: <strong style={{ color: 'white', fontSize: '1.2rem', marginLeft: '0.5rem' }}>{location.state.token}</strong></p>
            )}
          </div>
        )}

        <div className="flex justify-between items-center mb-4">
          <h2>{caseData.title}</h2>
          <div className="flex gap-2">
            <span className={`badge ${['CLOSED', 'RESOLVED'].includes(caseData.status) ? 'badge-purple' : 'badge-pink'}`}>
              {caseData.status}
            </span>
            {caseData.is_escalated && <span className="badge badge-pink">ESCALATED</span>}
          </div>
        </div>

        <p style={{ color: 'var(--text-muted)', marginBottom: '2rem', whiteSpace: 'pre-wrap' }}>{caseData.description}</p>

        <div className="flex items-center gap-4 mb-4" style={{ color: 'var(--text-muted)', fontSize: '0.9rem', flexWrap: 'wrap' }}>
          <span className="flex items-center gap-2"><Clock size={16}/> Opened: {new Date(caseData.created_at).toLocaleString()}</span>
          {caseData.sla_due_at && (
            <span className="flex items-center gap-2" style={{ color: caseData.sla_status === 'breached' ? 'var(--neon-pink)' : (caseData.sla_status === 'at_risk' ? 'yellow' : 'inherit') }}>
              <AlertTriangle size={16}/> SLA: {new Date(caseData.sla_due_at).toLocaleString()} ({caseData.sla_status})
            </span>
          )}
        </div>

        {caseData.resolution_summary && (
          <div style={{ background: 'rgba(0, 255, 136, 0.1)', border: '1px solid #00ff88', padding: '1rem', borderRadius: '12px', marginBottom: '2rem' }}>
            <h4 style={{ color: '#00ff88', marginBottom: '0.5rem' }}>Resolution Summary</h4>
            <p>{caseData.resolution_summary}</p>
          </div>
        )}

        {user && user.role !== 'Patient' && (
          <div className="flex gap-2 flex-wrap" style={{ marginBottom: '2rem' }}>
            {caseData.status !== 'IN_REVIEW' && caseData.status !== 'RESOLVED' && caseData.status !== 'CLOSED' && (
              <button className="btn-neon" style={{ padding: '0.5rem 1rem', fontSize: '0.9rem' }} onClick={() => updateStatus('IN_REVIEW')}>Mark In Review</button>
            )}
            {caseData.status !== 'RESOLVED' && caseData.status !== 'CLOSED' && (
              <button className="btn-neon" style={{ padding: '0.5rem 1rem', fontSize: '0.9rem', background: 'linear-gradient(90deg, #00ff88, var(--neon-blue))' }} onClick={() => updateStatus('RESOLVED')}>Resolve</button>
            )}
            {caseData.status !== 'CLOSED' && ['Manager', 'Admin'].includes(user.role) && (
              <button className="btn-neon" style={{ background: 'transparent', border: '1px solid var(--neon-purple)', padding: '0.5rem 1rem', fontSize: '0.9rem' }} onClick={() => updateStatus('CLOSED')}>Close Case</button>
            )}
            {!caseData.is_escalated && ['Manager', 'Admin', 'Triage'].includes(user.role) && (
              <button className="btn-neon" style={{ background: 'transparent', border: '1px solid var(--neon-pink)', color: 'var(--neon-pink)', padding: '0.5rem 1rem', fontSize: '0.9rem' }} onClick={escalateCase}>Escalate</button>
            )}
          </div>
        )}

        {user && user.role === 'Patient' && caseData.status === 'CLOSED' && caseData.satisfaction_rating == null && (
          <StarRating onSubmit={async (rating, comment) => {
            try {
              await api.post(`/cases/${caseData.id}/satisfaction`, { satisfaction_rating: rating, satisfaction_comment: comment });
              fetchCase();
            } catch(err) { alert('Error submitting rating.'); }
          }} />
        )}
        {caseData.satisfaction_rating != null && (
          <div style={{ background: 'rgba(255,215,0,0.05)', border: '1px solid rgba(255,215,0,0.3)', borderRadius: '12px', padding: '1rem', marginBottom: '2rem' }}>
            <h4 style={{ color: '#ffd700', marginBottom: '0.5rem' }}>Patient Satisfaction: {'⭐'.repeat(caseData.satisfaction_rating)} ({caseData.satisfaction_rating}/5)</h4>
            {caseData.satisfaction_comment && <p style={{ color: 'var(--text-muted)', fontSize: '0.9rem', fontStyle: 'italic' }}>"{caseData.satisfaction_comment}"</p>}
          </div>
        )}
        {user && user.role === 'Patient' && caseData.status === 'CLOSED' && (
          <button className="btn-neon" style={{ background: 'transparent', border: '1px solid var(--neon-purple)', padding: '0.5rem 1rem', fontSize: '0.9rem', marginBottom: '2rem' }} onClick={() => updateStatus('REOPENED')}>Reopen Case</button>
        )}

        <div style={{ borderTop: '1px solid rgba(255,255,255,0.1)', paddingTop: '2rem' }}>
          <h3 className="flex items-center gap-2 mb-4"><MessageSquare size={20}/> Conversation</h3>
          
          <div className="space-y-4" style={{ maxHeight: '400px', overflowY: 'auto', marginBottom: '2rem', paddingRight: '1rem' }}>
            {messages.length === 0 && <p style={{ color: 'var(--text-muted)' }}>No messages yet.</p>}
            {messages.map(msg => (
              <motion.div 
                key={msg.id} 
                initial={{ opacity: 0, y: 10 }}
                animate={{ opacity: 1, y: 0 }}
                style={{ 
                  background: msg.is_internal ? 'rgba(255, 0, 127, 0.1)' : 'rgba(0, 0, 0, 0.3)',
                  border: msg.is_internal ? '1px solid rgba(255, 0, 127, 0.3)' : '1px solid rgba(255,255,255,0.1)',
                  padding: '1rem',
                  borderRadius: '12px',
                  marginLeft: (msg.user_id === user?.id || msg.user_name === 'Anonymous') ? '2rem' : '0',
                  marginRight: (msg.user_id === user?.id || msg.user_name === 'Anonymous') ? '0' : '2rem'
                }}
              >
                <div className="flex justify-between items-center mb-2" style={{ fontSize: '0.8rem', color: msg.is_internal ? 'var(--neon-pink)' : 'var(--neon-blue)' }}>
                  <span className="font-bold">{msg.user_name} {msg.is_internal && '(Internal Note)'}</span>
                  <span>{new Date(msg.created_at).toLocaleString()}</span>
                </div>
                <p style={{ whiteSpace: 'pre-wrap' }}>{msg.message}</p>
              </motion.div>
            ))}
          </div>

          {(user || idOrToken) && (
            <form onSubmit={handleSendMessage} className="flex flex-col gap-4">
              <textarea
                className="input-glass"
                rows="3"
                placeholder="Type your message..."
                value={newMessage}
                onChange={e => setNewMessage(e.target.value)}
              ></textarea>
              <div className="flex justify-between items-center">
                {user && user.role !== 'Patient' ? (
                  <label className="flex items-center gap-2" style={{ margin: 0, cursor: 'pointer' }}>
                    <input type="checkbox" checked={isInternal} onChange={e => setIsInternal(e.target.checked)} />
                    <span style={{ color: 'var(--neon-pink)' }}><ShieldAlert size={16}/> Internal Note (Hidden from Patient)</span>
                  </label>
                ) : <div></div>}
                <button type="submit" className="btn-neon" style={{ padding: '0.5rem 1.5rem' }}>Send</button>
              </div>
            </form>
          )}
        </div>

      </motion.div>

      {user && user.role !== 'Patient' && (
        <motion.div className="glass-panel" style={{ flex: 1, height: 'fit-content' }}>
          <h3 style={{ marginBottom: '1rem', color: 'var(--neon-purple)' }}>Metadata</h3>
          <div className="space-y-4 text-sm text-muted">
            <div>
              <label>Priority</label>
              <div style={{ color: 'white' }}>{caseData.priority}</div>
            </div>
            <div>
              <label>Severity</label>
              <div style={{ color: 'white' }}>{caseData.severity}</div>
            </div>
            <div>
              <label>Department</label>
              <div style={{ color: 'white' }}>{caseData.department_name || 'Unassigned'}</div>
            </div>
            <div>
              <label>Category</label>
              <div style={{ color: 'white' }}>{caseData.category_name || 'Unassigned'}</div>
            </div>
            <div>
              <label>Assigned To</label>
              <div style={{ color: 'white' }}>{caseData.assigned_to_name || 'Unassigned'}</div>
            </div>
            <div>
              <label>Patient</label>
              <div style={{ color: 'white' }}>{caseData.patient_name}</div>
            </div>
          </div>
        </motion.div>
      )}
    </div>
  );
};

export default CaseDetail;
