import React from 'react';
import { Camera, RefreshCw, Loader2, AlertCircle } from 'lucide-react';
import { Button } from './Button';

interface CameraPreviewProps {
  videoRef: React.RefObject<HTMLVideoElement | null>;
  error: string | null;
  isLoading?: boolean;
  onCapture: () => void;
  onSwitchCamera: () => void;
}

export const CameraPreview: React.FC<CameraPreviewProps> = ({
  videoRef,
  error,
  isLoading = false,
  onCapture,
  onSwitchCamera
}) => {
  if (error) {
    return (
      <div 
        className="glass-panel" 
        style={{ 
          padding: '2.5rem', 
          minHeight: '340px', 
          display: 'flex', 
          flexDirection: 'column', 
          alignItems: 'center', 
          justifyContent: 'center', 
          textAlign: 'center',
          maxWidth: '560px',
          margin: '0 auto',
          background: 'rgba(239, 68, 68, 0.05)',
          border: '1px solid rgba(239, 68, 68, 0.2)'
        }}
      >
        <AlertCircle size={48} color="var(--danger)" style={{ marginBottom: '1rem' }} />
        <h3 style={{ fontSize: '1.25rem', fontWeight: 600, marginBottom: '0.75rem', color: 'var(--danger)' }}>
          Camera Unavailable
        </h3>
        <p style={{ color: 'var(--text-secondary)', fontSize: '0.9rem', lineHeight: 1.6, maxWidth: '420px', marginBottom: '1.5rem' }}>
          {error}
        </p>
      </div>
    );
  }

  return (
    <div 
      style={{ 
        position: 'relative', 
        borderRadius: '16px', 
        overflow: 'hidden', 
        backgroundColor: '#090d16', 
        width: '100%', 
        maxWidth: '580px', 
        margin: '0 auto',
        minHeight: '360px',
        boxShadow: '0 20px 40px rgba(0,0,0,0.4)',
        border: '1px solid var(--border)'
      }}
    >
      {/* Video Element */}
      <video 
        ref={videoRef} 
        autoPlay 
        playsInline 
        muted 
        style={{ 
          width: '100%', 
          height: '100%', 
          minHeight: '360px',
          maxHeight: '68vh', 
          display: 'block', 
          objectFit: 'cover' 
        }} 
      />

      {/* Loading Overlay */}
      {isLoading && (
        <div style={{
          position: 'absolute',
          inset: 0,
          background: 'rgba(9, 13, 22, 0.85)',
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'center',
          justifyContent: 'center',
          gap: '1rem',
          zIndex: 5
        }}>
          <Loader2 size={38} className="animate-spin" color="var(--primary)" />
          <p style={{ fontSize: '0.95rem', color: 'var(--text-secondary)' }}>
            Initializing camera feed…
          </p>
        </div>
      )}

      {/* Target Focus Frame */}
      {!isLoading && (
        <div style={{
          position: 'absolute',
          top: '50%',
          left: '50%',
          transform: 'translate(-50%, -55%)',
          width: '200px',
          height: '200px',
          border: '2px dashed rgba(52, 211, 153, 0.45)',
          borderRadius: '24px',
          pointerEvents: 'none',
          boxShadow: '0 0 0 9999px rgba(0, 0, 0, 0.25)'
        }}>
          <span style={{
            position: 'absolute',
            bottom: '-28px',
            left: '50%',
            transform: 'translateX(-50%)',
            fontSize: '0.75rem',
            color: 'rgba(255, 255, 255, 0.75)',
            whiteSpace: 'nowrap',
            textShadow: '0 1px 3px rgba(0,0,0,0.8)'
          }}>
            Center produce here
          </span>
        </div>
      )}

      {/* Bottom Controls Bar */}
      <div style={{ 
        position: 'absolute', 
        bottom: '20px', 
        left: 0, 
        right: 0, 
        display: 'flex', 
        alignItems: 'center',
        justifyContent: 'center', 
        gap: '20px',
        zIndex: 10
      }}>
        {/* Shutter Button */}
        <Button 
          onClick={onCapture} 
          disabled={isLoading}
          style={{ 
            borderRadius: '50%', 
            width: '68px', 
            height: '68px', 
            padding: 0,
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            boxShadow: '0 4px 20px rgba(16, 185, 129, 0.5)'
          }}
        >
          <Camera size={30} />
        </Button>

        {/* Camera Switch Button */}
        <Button 
          onClick={onSwitchCamera} 
          disabled={isLoading}
          variant="secondary" 
          style={{ 
            borderRadius: '50%', 
            width: '46px', 
            height: '46px', 
            padding: 0, 
            position: 'absolute', 
            right: '24px',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            background: 'rgba(30, 41, 59, 0.85)',
            backdropFilter: 'blur(8px)'
          }}
          title="Switch camera"
        >
          <RefreshCw size={20} />
        </Button>
      </div>
    </div>
  );
};
