import React, { useEffect, useState } from 'react';
import { useLocation, useNavigate } from 'react-router-dom';
import { predictImage } from '../services/api';
import { PredictionResponse } from '../types/prediction';
import { ResultCard } from '../components/ResultCard';
import { LoadingState } from '../components/LoadingState';
import { ErrorState } from '../components/ErrorState';
import { addToHistory } from '../utils/history';

export const Results: React.FC = () => {
  const location = useLocation();
  const navigate = useNavigate();
  const [result, setResult] = useState<PredictionResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const { imageBlob, imageUrl } = location.state || {};

  useEffect(() => {
    if (!imageBlob) {
      navigate('/scan');
      return;
    }

    const analyze = async () => {
      try {
        setLoading(true);
        setError(null);
        const res = await predictImage(imageBlob);
        setResult(res);
        
        const cls = res.classification;
        if (res.status === 'success' && cls.label && (cls.confidence ?? 0) >= 0.4) {
          addToHistory({
            label: cls.label,
            classificationConfidence: cls.confidence ?? 0,
            ripeness: res.ripeness.label ?? undefined,
            ripenessConfidence: res.ripeness.confidence ?? undefined,
            thumbnail: imageUrl
          });
        }
      } catch (err: any) {
        setError(err.message || 'Failed to analyze image. Please ensure the backend is running.');
      } finally {
        setLoading(false);
      }
    };

    analyze();
  }, [imageBlob, navigate, imageUrl]);

  if (loading) return <LoadingState />;
  if (error) return <ErrorState message={error} onRetry={() => navigate('/scan')} />;
  if (!result) return null;

  return (
    <div style={{ padding: '2rem 0' }}>
      <div style={{ marginBottom: '2rem', textAlign: 'center' }}>
        {imageUrl && (
          <img 
            src={imageUrl} 
            alt="Scanned item" 
            style={{ 
              width: '120px', 
              height: '120px', 
              objectFit: 'cover', 
              borderRadius: '16px', 
              border: '2px solid var(--border-light)',
              boxShadow: '0 8px 32px rgba(0,0,0,0.3)',
              marginBottom: '2rem'
            }} 
          />
        )}
      </div>
      <ResultCard result={result} onScanAgain={() => navigate('/scan')} />
    </div>
  );
};
