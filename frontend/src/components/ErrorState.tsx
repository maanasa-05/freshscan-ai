import React from 'react';
import { AlertTriangle } from 'lucide-react';
import { Button } from './Button';

interface ErrorStateProps {
  message: string;
  onRetry: () => void;
}

export const ErrorState: React.FC<ErrorStateProps> = ({ message, onRetry }) => {
  return (
    <div className="glass-panel" style={{ 
      maxWidth: '500px', 
      margin: '2rem auto', 
      padding: '2rem',
      textAlign: 'center'
    }}>
      <AlertTriangle size={48} color="var(--danger)" style={{ margin: '0 auto 1rem' }} />
      <h3 style={{ marginBottom: '1rem' }}>Something went wrong</h3>
      <p style={{ color: 'var(--text-secondary)', marginBottom: '2rem' }}>{message}</p>
      <Button onClick={onRetry} variant="secondary">Try Again</Button>
    </div>
  );
};
