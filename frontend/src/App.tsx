
import { BrowserRouter as Router, Routes, Route, Link, useLocation } from 'react-router-dom';
import { Home } from './pages/Home';
import { Scanner } from './pages/Scanner';
import { Results } from './pages/Results';
import { History } from './pages/History';
import { Leaf } from 'lucide-react';

const Navigation = () => {
  const location = useLocation();
  const current = location.pathname;

  return (
    <nav className="header">
      <Link to="/" className="logo text-gradient">
        <Leaf size={28} color="var(--primary)" />
        FreshScan AI
      </Link>
      <div className="nav-links">
        <Link to="/" className={`nav-link ${current === '/' ? 'active' : ''}`}>Home</Link>
        <Link to="/scan" className={`nav-link ${current === '/scan' ? 'active' : ''}`}>Scan</Link>
        <Link to="/history" className={`nav-link ${current === '/history' ? 'active' : ''}`}>History</Link>
      </div>
    </nav>
  );
};

function App() {
  return (
    <Router>
      <div className="app-container">
        <Navigation />
        <main style={{ flex: 1 }}>
          <Routes>
            <Route path="/" element={<Home />} />
            <Route path="/scan" element={<Scanner />} />
            <Route path="/results" element={<Results />} />
            <Route path="/history" element={<History />} />
          </Routes>
        </main>
        <footer style={{ padding: '2rem 0', textAlign: 'center', color: 'var(--text-muted)', fontSize: '0.875rem' }}>
          &copy; {new Date().getFullYear()} FreshScan AI. For demonstration purposes.
        </footer>
      </div>
    </Router>
  );
}

export default App;
