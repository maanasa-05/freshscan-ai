import React, { useState } from 'react';
import { getHistory, clearHistory } from '../utils/history';
import { ScanCard } from '../components/ScanCard';
import { Button } from '../components/Button';
import { Trash2, History as HistoryIcon } from 'lucide-react';

export const History: React.FC = () => {
  const [history, setHistory] = useState(getHistory());

  const handleClear = () => {
    if (window.confirm('Are you sure you want to clear your scan history?')) {
      clearHistory();
      setHistory([]);
    }
  };

  return (
    <div style={{ maxWidth: '600px', margin: '0 auto', padding: '2rem 0' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '2rem' }}>
        <h1 style={{ fontSize: '2rem', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
          <HistoryIcon size={28} color="var(--primary)" /> Recent Scans
        </h1>
        {history.length > 0 && (
          <Button variant="secondary" onClick={handleClear} style={{ padding: '0.5rem 1rem', fontSize: '0.875rem' }}>
            <Trash2 size={16} /> Clear
          </Button>
        )}
      </div>

      {history.length === 0 ? (
        <div className="glass-panel" style={{ padding: '4rem 2rem', textAlign: 'center' }}>
          <HistoryIcon size={48} color="var(--text-muted)" style={{ margin: '0 auto 1rem' }} />
          <h3 style={{ marginBottom: '0.5rem' }}>No scans yet</h3>
          <p style={{ color: 'var(--text-secondary)' }}>Your recent classifications will appear here.</p>
        </div>
      ) : (
        <div>
          {history.map(item => (
            <ScanCard key={item.id} item={item} />
          ))}
        </div>
      )}
    </div>
  );
};
