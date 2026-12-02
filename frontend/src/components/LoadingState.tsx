import React from 'react';
import { Loader2 } from 'lucide-react';

export const LoadingState: React.FC = () => {
  return (
    <div style={{ 
      display: 'flex', 
      flexDirection: 'column', 
      alignItems: 'center', 
      justifyContent: 'center',
      minHeight: '400px',
      padding: '2rem'
    }}>
      <div style={{ position: 'relative' }}>
        <div style={{ 
          position: 'absolute', 
          inset: '-20px', 
          background: 'var(--primary-glow)', 
          borderRadius: '50%', 
          filter: 'blur(20px)',
          animation: 'pulse 2s infinite'
        }} />
        <Loader2 size={48} color="var(--primary)" className="animate-spin" style={{ animation: 'spin 1.5s linear infinite' }} />
      </div>
      <h3 style={{ marginTop: '2rem', fontSize: '1.25rem' }}>Analyzing Image...</h3>
      <p style={{ color: 'var(--text-secondary)', marginTop: '0.5rem' }}>Our AI is processing the visual features.</p>

      <style>{`
        @keyframes spin {
          from { transform: rotate(0deg); }
          to { transform: rotate(360deg); }
        }
        @keyframes pulse {
          0% { opacity: 0.5; transform: scale(0.8); }
          50% { opacity: 1; transform: scale(1.2); }
          100% { opacity: 0.5; transform: scale(0.8); }
        }
      `}</style>
    </div>
  );
};
