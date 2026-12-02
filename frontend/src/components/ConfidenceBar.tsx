import React from 'react';
import { formatConfidence, getConfidenceColor } from '../utils/confidence';

interface ConfidenceBarProps {
  label: string;
  value: number;
}

export const ConfidenceBar: React.FC<ConfidenceBarProps> = ({ label, value }) => {
  const color = getConfidenceColor(value);
  const percentage = value * 100;

  return (
    <div style={{ marginBottom: '1rem' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '0.5rem', fontSize: '0.875rem' }}>
        <span style={{ fontWeight: 500 }}>{label}</span>
        <span style={{ color: 'var(--text-secondary)' }}>{formatConfidence(value)}</span>
      </div>
      <div style={{ height: '8px', background: 'var(--bg-elevated)', borderRadius: '4px', overflow: 'hidden' }}>
        <div 
          style={{ 
            height: '100%', 
            width: `${percentage}%`, 
            background: color, 
            borderRadius: '4px',
            transition: 'width 1s cubic-bezier(0.4, 0, 0.2, 1)',
            boxShadow: `0 0 10px ${color}80`
          }} 
        />
      </div>
    </div>
  );
};
