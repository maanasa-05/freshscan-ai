import React, { useEffect, useState, useRef } from 'react';
import { useNavigate, useSearchParams } from 'react-router-dom';
import { useCamera } from '../hooks/useCamera';
import { CameraPreview } from '../components/CameraPreview';
import { Button } from '../components/Button';
import { Camera, Upload, Image as ImageIcon, Cpu, AlertTriangle } from 'lucide-react';
import { getHealth, HealthStatus } from '../services/api';

export const Scanner: React.FC = () => {
  const [searchParams] = useSearchParams();
  const initialMode = searchParams.get('mode') === 'upload' ? 'upload' : 'camera';

  const [mode, setMode] = useState<'camera' | 'upload'>(initialMode);
  const [health, setHealth] = useState<HealthStatus | null>(null);
  const { videoRef, error, isLoading, startCamera, stopCamera, switchCamera, captureImage } = useCamera();
  const navigate = useNavigate();
  const fileInputRef = useRef<HTMLInputElement>(null);

  // Fetch model status on mount
  useEffect(() => {
    getHealth().then(setHealth);
  }, []);

  // Camera lifecycle
  useEffect(() => {
    if (mode === 'camera') {
      startCamera();
    } else {
      stopCamera();
    }
    return () => stopCamera();
  }, [mode, startCamera, stopCamera]);

  const handleCapture = async () => {
    const blob = await captureImage();
    if (blob) processImage(blob);
  };

  const handleFileUpload = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (file) processImage(file);
  };

  const processImage = (blob: Blob) => {
    const imageUrl = URL.createObjectURL(blob);
    navigate('/results', { state: { imageBlob: blob, imageUrl } });
  };

  const isMock = health?.mock_mode === true;

  return (
    <div style={{ maxWidth: '800px', margin: '0 auto', padding: '2rem 0' }}>

      {/* Model status badge */}
      {health && (
        <div style={{
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          gap: '0.5rem',
          marginBottom: '1.25rem',
          padding: '0.5rem 1rem',
          borderRadius: '999px',
          fontSize: '0.8rem',
          fontWeight: 600,
          letterSpacing: '0.03em',
          width: 'fit-content',
          margin: '0 auto 1.5rem',
          background: isMock
            ? 'rgba(245, 158, 11, 0.12)'
            : 'rgba(52, 211, 153, 0.12)',
          border: `1px solid ${isMock ? 'rgba(245,158,11,0.4)' : 'rgba(52,211,153,0.4)'}`,
          color: isMock ? '#f59e0b' : '#34d399',
        }}>
          {isMock
            ? <><AlertTriangle size={14} /> DEMO MODE — predictions are random</>
            : <><Cpu size={14} /> Real AI Model Active — MobileNetV3 (70.8% accuracy)</>
          }
        </div>
      )}

      {/* Mode toggle */}
      <div style={{ display: 'flex', justifyContent: 'center', gap: '1rem', marginBottom: '2rem' }}>
        <Button
          variant={mode === 'camera' ? 'primary' : 'secondary'}
          onClick={() => setMode('camera')}
        >
          <Camera size={18} /> Camera
        </Button>
        <Button
          variant={mode === 'upload' ? 'primary' : 'secondary'}
          onClick={() => setMode('upload')}
        >
          <Upload size={18} /> Upload
        </Button>
      </div>

      <div className="glass-panel" style={{ padding: '2rem' }}>
        {mode === 'camera' ? (
          <CameraPreview
            videoRef={videoRef}
            error={error}
            isLoading={isLoading}
            onCapture={handleCapture}
            onSwitchCamera={switchCamera}
          />
        ) : (
          <div
            style={{
              border: '2px dashed var(--border-light)',
              borderRadius: '16px',
              padding: '4rem 2rem',
              textAlign: 'center',
              cursor: 'pointer',
              background: 'rgba(255,255,255,0.02)',
              transition: 'border-color 0.2s',
            }}
            onClick={() => fileInputRef.current?.click()}
            onDragOver={(e) => e.preventDefault()}
            onDrop={(e) => {
              e.preventDefault();
              const file = e.dataTransfer.files?.[0];
              if (file) processImage(file);
            }}
          >
            <input
              type="file"
              ref={fileInputRef}
              style={{ display: 'none' }}
              accept="image/*"
              onChange={handleFileUpload}
            />
            <ImageIcon size={48} color="var(--text-muted)" style={{ margin: '0 auto 1rem' }} />
            <h3 style={{ marginBottom: '0.5rem' }}>Drag &amp; Drop or Click to Upload</h3>
            <p style={{ color: 'var(--text-secondary)', fontSize: '0.875rem' }}>
              Supports JPG, PNG (Max 10 MB)
            </p>
            <p style={{ color: 'var(--text-muted)', fontSize: '0.75rem', marginTop: '0.5rem' }}>
              Supported: Apple, Banana, Carrot, Cucumber, Lemon, Mango, Orange, Papaya, Potato, Strawberry, Tomato, Watermelon
            </p>
          </div>
        )}
      </div>
    </div>
  );
};
