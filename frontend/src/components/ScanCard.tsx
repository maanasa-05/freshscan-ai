import React from 'react';
import { HistoryItem } from '../types/prediction';
import { formatConfidence } from '../utils/confidence';

interface ScanCardProps {
  item: HistoryItem;
}

export const ScanCard: React.FC<ScanCardProps> = ({ item }) => {
  const date = new Date(item.timestamp).toLocaleString();

  return (
    <div className="glass-panel" style={{ padding: '1rem', display: 'flex', gap: '1rem', alignItems: 'center', marginBottom: '1rem' }}>
      {item.thumbnail ? (
        <img src={item.thumbnail} alt={item.label} style={{ width: '64px', height: '64px', borderRadius: '8px', objectFit: 'cover' }} />
      ) : (
        <div style={{ width: '64px', height: '64px', borderRadius: '8px', background: 'var(--bg-elevated)', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
          📷
        </div>
      )}
      
      <div style={{ flex: 1 }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
          <h3 style={{ margin: 0, fontSize: '1.125rem', textTransform: 'capitalize' }}>{item.label}</h3>
          <span style={{ fontSize: '0.875rem', color: 'var(--primary)' }}>{formatConfidence(item.classificationConfidence)}</span>
        </div>
        
        {item.ripeness && (
          <p style={{ margin: '0.25rem 0 0', fontSize: '0.875rem', color: 'var(--text-secondary)' }}>
            Ripeness: <span style={{ color: 'var(--text-primary)', textTransform: 'capitalize' }}>{item.ripeness}</span>
          </p>
        )}
        
        <div style={{ marginTop: '0.5rem', fontSize: '0.75rem', color: 'var(--text-muted)' }}>
          {date}
        </div>
      </div>
    </div>
  );
};
