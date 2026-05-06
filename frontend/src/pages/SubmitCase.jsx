import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { motion } from 'framer-motion';
import api from '../services/api';

const SubmitCase = () => {
  const navigate = useNavigate();
  const [formData, setFormData] = useState({
    title: '',
    description: '',
    priority: 'Medium',
    category_id: '',
    department_id: '',
    contact_preference: 'in_app'
  });
  const [loading, setLoading] = useState(false);
  const [categories, setCategories] = useState([]);
  const [departments, setDepartments] = useState([]);

  useEffect(() => {
    // Fetch categories and departments for the form
    const fetchData = async () => {
      try {
        const catRes = await api.get('/admin/categories');
        const deptRes = await api.get('/admin/departments');
        setCategories(catRes.data);
        setDepartments(deptRes.data);
      } catch (err) {
        console.error("Failed to load options", err);
      }
    };
    fetchData();
  }, []);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    try {
      const payload = { ...formData };
      if (!payload.category_id) delete payload.category_id;
      if (!payload.department_id) delete payload.department_id;

      const res = await api.post('/cases/', payload);
      const token = res.data.anonymous_token;
      if (token) {
        // Anonymous user — navigate with the tracking token
        navigate(`/case/${token}`, { state: { justSubmitted: true, token } });
      } else {
        // Logged-in user — navigate with the case ID
        navigate(`/case/${res.data.id}`, { state: { justSubmitted: true } });
      }
    } catch (err) {
      alert("Error submitting case. Please try again.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="flex flex-col items-center w-full">
      <motion.div className="glass-panel" style={{ maxWidth: '800px', width: '100%' }}>
        <h2 style={{ marginBottom: '1.5rem', color: 'var(--neon-pink)' }}>Submit Complaint / Feedback</h2>
        <form onSubmit={handleSubmit} className="flex flex-col gap-4">
          <div>
            <label>Title / Subject *</label>
            <input 
              type="text" 
              className="input-glass" 
              value={formData.title}
              onChange={e => setFormData({...formData, title: e.target.value})}
              required 
            />
          </div>
          <div>
            <label>Description *</label>
            <textarea 
              className="input-glass" 
              rows="6"
              value={formData.description}
              onChange={e => setFormData({...formData, description: e.target.value})}
              placeholder="Please provide details about your experience..."
              required 
            ></textarea>
          </div>
          
          <div className="flex gap-4 flex-wrap">
            <div style={{ flex: '1 1 200px' }}>
              <label>Severity / Priority</label>
              <select 
                className="input-glass"
                value={formData.priority}
                onChange={e => setFormData({...formData, priority: e.target.value})}
              >
                <option value="Low" style={{ color: 'black' }}>Low (Feedback)</option>
                <option value="Medium" style={{ color: 'black' }}>Medium (Standard Complaint)</option>
                <option value="High" style={{ color: 'black' }}>High (Urgent Issue)</option>
                <option value="Critical" style={{ color: 'black' }}>Critical (Emergency/Safety)</option>
              </select>
            </div>
            <div style={{ flex: '1 1 200px' }}>
              <label>Category (Optional)</label>
              <select 
                className="input-glass"
                value={formData.category_id}
                onChange={e => setFormData({...formData, category_id: e.target.value})}
              >
                <option value="" style={{ color: 'black' }}>-- Select Category --</option>
                {categories.map(c => (
                  <option key={c.id} value={c.id} style={{ color: 'black' }}>{c.name}</option>
                ))}
              </select>
            </div>
            <div style={{ flex: '1 1 200px' }}>
              <label>Department (Optional)</label>
              <select 
                className="input-glass"
                value={formData.department_id}
                onChange={e => setFormData({...formData, department_id: e.target.value})}
              >
                <option value="" style={{ color: 'black' }}>-- Select Department --</option>
                {departments.map(d => (
                  <option key={d.id} value={d.id} style={{ color: 'black' }}>{d.name}</option>
                ))}
              </select>
            </div>
          </div>

          <button 
            type="submit" 
            className="btn-neon" 
            style={{ marginTop: '1rem', alignSelf: 'flex-start' }}
            disabled={loading}
          >
            {loading ? 'Submitting...' : 'Submit Securely'}
          </button>
        </form>
      </motion.div>
    </div>
  );
};

export default SubmitCase;
