// Shape returned by the FastAPI backend
export interface ClassificationResult {
  label: string | null;
  confidence: number | null;
}

export interface RipenessResult {
  supported: boolean;
  label: string | null;
  confidence: number | null;
}

export interface PredictionResponse {
  status: 'success' | 'unknown';
  classification: ClassificationResult;
  ripeness: RipenessResult;
  message: string;
}

export interface HistoryItem {
  id: string;
  timestamp: number;
  label: string;
  classificationConfidence: number;
  ripeness?: string;
  ripenessConfidence?: number;
  thumbnail?: string;
}

export type SupportedCategory =
  | 'apple' | 'banana' | 'mango' | 'orange' | 'tomato'
  | 'potato' | 'onion' | 'capsicum' | 'carrot' | 'cucumber'
  | 'lemon' | 'strawberry' | 'watermelon' | 'papaya';

export const RIPENESS_SUPPORTED = ['banana', 'mango', 'tomato'];
