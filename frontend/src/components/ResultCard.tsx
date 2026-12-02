import React from 'react';
import { PredictionResponse } from '../types/prediction';
import { ConfidenceBar } from './ConfidenceBar';
import { Button } from './Button';
import { CheckCircle2, AlertCircle, Leaf } from 'lucide-react';

interface ResultCardProps {
  result: PredictionResponse;
  onScanAgain: () => void;
}

const RIPENESS_EMOJI: Record<string, string> = {
  green: '🟢', semi_ripe: '🟡', ripe: '✅', overripe: '🟤',
  early_fruit: '🌱', premature: '🟡', mature: '🟠',
  unripe: '🔴', turning: '🟡',
};

export const ResultCard: React.FC<ResultCardProps> = ({ result, onScanAgain }) => {
  const isUnknown = result.status === 'unknown' || !result.classification.label;
  const label = result.classification.label ?? '';
  const confidence = result.classification.confidence ?? 0;
  const ripenessLabel = result.ripeness.label;
  const ripenessConf = result.ripeness.confidence;

  if (isUnknown) {
    return (
      <div className="glass-panel-elevated" style={{ padding: '2.5rem', textAlign: 'center', maxWidth: '500px', margin: '0 auto' }}>
        <AlertCircle size={56} color="var(--warning)" style={{ margin: '0 auto 1.25rem' }} />
        <h2 style={{ marginBottom: '0.75rem', fontSize: '1.5rem' }}>Not Recognized</h2>
        <p style={{ color: 'var(--text-secondary)', marginBottom: '2rem', lineHeight: 1.7 }}>
          We couldn't confidently identify this produce. Try again with better lighting, a clearer angle, or a different background.
        </p>
        <Button onClick={onScanAgain} style={{ width: '100%' }}>Scan Again</Button>
      </div>
    );
  }

  return (
    <div className="glass-panel-elevated" style={{ padding: '2rem', maxWidth: '500px', margin: '0 auto' }}>
      {/* Header */}
      <div style={{ textAlign: 'center', marginBottom: '2rem' }}>
        <div style={{
          display: 'inline-flex', alignItems: 'center', justifyContent: 'center',
          background: 'var(--primary-glow)', borderRadius: '50%',
          width: 72, height: 72, marginBottom: '1rem'
        }}>
          <Leaf size={36} color="var(--primary)" />
        </div>
        <CheckCircle2 size={20} color="var(--success)"
          style={{ position: 'relative', top: -28, left: 20, marginBottom: -20 }} />
        <h2 style={{
          textTransform: 'capitalize', fontSize: '2.25rem',
          fontWeight: 700, letterSpacing: '-0.02em'
        }} className="text-gradient">
          {label}
        </h2>
      </div>

      {/* Classification confidence */}
      <div style={{
        background: 'var(--bg-surface)', borderRadius: '12px',
        padding: '1.25rem', marginBottom: '1.25rem',
        border: '1px solid var(--border)'
      }}>
        <h3 style={{ marginBottom: '1rem', fontSize: '0.875rem', textTransform: 'uppercase', letterSpacing: '0.08em', color: 'var(--text-secondary)' }}>
          Classification Confidence
        </h3>
        <ConfidenceBar label={label} value={confidence} />
      </div>

      {/* Ripeness */}
      <div style={{
        background: 'var(--bg-surface)', borderRadius: '12px',
        padding: '1.25rem', marginBottom: '2rem',
        border: '1px solid var(--border)'
      }}>
        <h3 style={{ marginBottom: '1rem', fontSize: '0.875rem', textTransform: 'uppercase', letterSpacing: '0.08em', color: 'var(--text-secondary)' }}>
          Ripeness Analysis
        </h3>
        {result.ripeness.supported && ripenessLabel ? (
          <>
            <div style={{
              display: 'flex', alignItems: 'center', gap: '0.75rem',
              marginBottom: '1rem', padding: '0.75rem 1rem',
              background: 'var(--bg-elevated)', borderRadius: '8px'
            }}>
              <span style={{ fontSize: '1.5rem' }}>
                {RIPENESS_EMOJI[ripenessLabel] ?? '🍃'}
              </span>
              <span style={{ textTransform: 'capitalize', fontSize: '1.25rem', fontWeight: 600 }}>
                {ripenessLabel.replace(/_/g, ' ')}
              </span>
            </div>
            {ripenessConf != null && (
              <ConfidenceBar label="Ripeness Confidence" value={ripenessConf} />
            )}
          </>
        ) : (
          <p style={{
            color: 'var(--text-secondary)', fontStyle: 'italic',
            padding: '0.75rem 1rem', background: 'var(--bg-elevated)',
            borderRadius: '8px', fontSize: '0.875rem'
          }}>
            {result.ripeness.supported
              ? 'Ripeness model loading…'
              : 'Ripeness analysis not available for this category.'}
          </p>
        )}
      </div>

      <Button onClick={onScanAgain} style={{ width: '100%' }}>
        Scan Another Item
      </Button>
    </div>
  );
};
