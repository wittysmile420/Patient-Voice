import React from 'react';
import { BrowserRouter as Router, Routes, Route, Link, useNavigate } from 'react-router-dom';
import { motion, AnimatePresence } from 'framer-motion';
import { useAuth } from './context/AuthContext';
import Home from './pages/Home';
import Auth from './pages/Auth';
import SubmitCase from './pages/SubmitCase';
import CaseDetail from './pages/CaseDetail';
import StaffInbox from './pages/StaffInbox';
import ManagerDashboard from './pages/ManagerDashboard';
import PatientDashboard from './pages/PatientDashboard';

const Navbar = () => {
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  return (
    <nav className="navbar">
      <Link to="/" className="navbar-brand">Patient Voice</Link>
      <div className="nav-links">
        {user ? (
          <>
            <span className="nav-link" style={{ color: 'var(--neon-pink)' }}>Hi, {user.name} ({user.role})</span>
            {user.role === 'Patient' ? (
              <>
                <Link to="/patient-dashboard" className="nav-link">Dashboard</Link>
                <Link to="/submit" className="nav-link">New Complaint</Link>
              </>
            ) : null}
            {['Staff', 'Triage', 'Manager', 'Admin'].includes(user.role) ? (
              <Link to="/inbox" className="nav-link">Inbox</Link>
            ) : null}
            {['Manager', 'Admin'].includes(user.role) ? (
              <Link to="/dashboard" className="nav-link">Dashboard</Link>
            ) : null}
            <button className="btn-neon" style={{ padding: '0.4rem 1rem', fontSize: '0.9rem' }} onClick={() => { logout(); navigate('/'); }}>Logout</button>
          </>
        ) : (
          <Link to="/auth" className="btn-neon" style={{ padding: '0.4rem 1rem', fontSize: '0.9rem' }}>Login / Register</Link>
        )}
      </div>
    </nav>
  );
};

const PageWrapper = ({ children }) => (
  <motion.div
    initial={{ opacity: 0, y: 20 }}
    animate={{ opacity: 1, y: 0 }}
    exit={{ opacity: 0, y: -20 }}
    transition={{ duration: 0.4 }}
    className="container flex flex-col"
  >
    {children}
  </motion.div>
);

function App() {
  return (
    <Router>
      <div className="app-container">
        <Navbar />
        <AnimatePresence mode="wait">
          <Routes>
            <Route path="/" element={<PageWrapper><Home /></PageWrapper>} />
            <Route path="/auth" element={<PageWrapper><Auth /></PageWrapper>} />
            <Route path="/submit" element={<PageWrapper><SubmitCase /></PageWrapper>} />
            <Route path="/patient-dashboard" element={<PageWrapper><PatientDashboard /></PageWrapper>} />
            <Route path="/case/:idOrToken" element={<PageWrapper><CaseDetail /></PageWrapper>} />
            <Route path="/inbox" element={<PageWrapper><StaffInbox /></PageWrapper>} />
            <Route path="/dashboard" element={<PageWrapper><ManagerDashboard /></PageWrapper>} />
          </Routes>
        </AnimatePresence>
      </div>
    </Router>
  );
}

export default App;
