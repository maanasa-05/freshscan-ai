import { useState, useRef, useCallback, useEffect } from 'react';

export const useCamera = () => {
  const [stream, setStream] = useState<MediaStream | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [isLoading, setIsLoading] = useState<boolean>(false);
  const videoRef = useRef<HTMLVideoElement | null>(null);
  const streamRef = useRef<MediaStream | null>(null);
  const [facingMode, setFacingMode] = useState<'environment' | 'user'>('user');

  // Keep streamRef synchronized
  useEffect(() => {
    streamRef.current = stream;
  }, [stream]);

  const stopCamera = useCallback(() => {
    if (streamRef.current) {
      streamRef.current.getTracks().forEach(track => {
        try {
          track.stop();
        } catch {}
      });
      streamRef.current = null;
      setStream(null);
    }
    if (videoRef.current) {
      videoRef.current.srcObject = null;
    }
    setIsLoading(false);
  }, []);

  const startCamera = useCallback(async (mode?: 'environment' | 'user') => {
    const targetMode = mode ?? facingMode;
    setIsLoading(true);
    setError(null);

    // Stop any existing stream
    if (streamRef.current) {
      streamRef.current.getTracks().forEach(track => {
        try {
          track.stop();
        } catch {}
      });
      streamRef.current = null;
    }

    if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
      setError("Camera access requires a secure connection (localhost or HTTPS).");
      setIsLoading(false);
      return;
    }

    let newStream: MediaStream | null = null;

    try {
      // First attempt with ideal facingMode
      newStream = await navigator.mediaDevices.getUserMedia({
        video: {
          facingMode: { ideal: targetMode },
          width: { ideal: 1280 },
          height: { ideal: 720 }
        },
        audio: false
      });
    } catch (err1) {
      console.warn("Could not acquire preferred camera mode, trying generic video constraints...", err1);
      try {
        // Fallback: request any video device
        newStream = await navigator.mediaDevices.getUserMedia({
          video: true,
          audio: false
        });
      } catch (err2: any) {
        setIsLoading(false);
        if (err2.name === 'NotAllowedError' || err2.name === 'PermissionDeniedError') {
          setError("Camera permission denied. Please allow camera access in browser settings, or use the Upload tab.");
        } else if (err2.name === 'NotFoundError' || err2.name === 'DevicesNotFoundError') {
          setError("No camera found on this device. Please use the Upload tab to scan produce.");
        } else if (err2.name === 'NotReadableError' || err2.name === 'TrackStartError') {
          setError("Camera is currently in use by another application. Please close other camera apps and retry.");
        } else {
          setError(`Camera error: ${err2.message || 'Unable to open camera stream'}`);
        }
        return;
      }
    }

    if (newStream) {
      streamRef.current = newStream;
      setStream(newStream);
      setFacingMode(targetMode);

      if (videoRef.current) {
        videoRef.current.srcObject = newStream;
        videoRef.current.onloadedmetadata = () => {
          videoRef.current?.play().catch(e => {
            console.warn("Auto-play error:", e);
          });
          setIsLoading(false);
        };
      } else {
        setIsLoading(false);
      }
    }
  }, [facingMode]);

  const switchCamera = useCallback(() => {
    const nextMode = facingMode === 'environment' ? 'user' : 'environment';
    startCamera(nextMode);
  }, [facingMode, startCamera]);

  const captureImage = useCallback((): Promise<Blob | null> => {
    return new Promise((resolve) => {
      const video = videoRef.current;
      if (!video || !streamRef.current) {
        resolve(null);
        return;
      }

      // If video dimensions not yet loaded, wait briefly
      const w = video.videoWidth || 640;
      const h = video.videoHeight || 480;

      const canvas = document.createElement('canvas');
      canvas.width = w;
      canvas.height = h;
      const ctx = canvas.getContext('2d');
      if (!ctx) {
        resolve(null);
        return;
      }

      ctx.drawImage(video, 0, 0, w, h);
      canvas.toBlob((blob) => {
        resolve(blob);
      }, 'image/jpeg', 0.92);
    });
  }, []);

  return {
    videoRef,
    error,
    isLoading,
    startCamera,
    stopCamera,
    switchCamera,
    captureImage,
    hasCamera: stream !== null
  };
};
