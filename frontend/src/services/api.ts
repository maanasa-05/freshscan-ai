import { PredictionResponse } from '../types/prediction';

const API_BASE_URL = 'http://localhost:8000';

export interface HealthStatus {
  status: string;
  version?: string;
  model_loaded: boolean;
  mock_mode: boolean;
  classifier_loaded: boolean;
  ripeness_models_loaded: string[];
}

export const getHealth = async (): Promise<HealthStatus | null> => {
  try {
    const res = await fetch(`${API_BASE_URL}/health`, { signal: AbortSignal.timeout(3000) });
    if (!res.ok) return null;
    return res.json();
  } catch {
    return null;
  }
};

export const checkHealth = async (): Promise<boolean> => {
  const h = await getHealth();
  return h?.status === 'ok';
};

export const getClasses = async (): Promise<string[]> => {
  try {
    const res = await fetch(`${API_BASE_URL}/classes`);
    if (!res.ok) return [];
    const data = await res.json();
    return data.classes ?? [];
  } catch {
    return [];
  }
};

export const predictImage = async (imageBlob: Blob): Promise<PredictionResponse> => {
  const formData = new FormData();
  formData.append('file', imageBlob, 'capture.jpg');

  const res = await fetch(`${API_BASE_URL}/api/v1/predict`, {
    method: 'POST',
    body: formData,
  });

  if (!res.ok) {
    let msg = `Server error (${res.status})`;
    try {
      const err = await res.json();
      msg = err.message || err.detail || msg;
    } catch { /* ignore */ }
    throw new Error(msg);
  }

  return res.json();
};
