export const formatConfidence = (value: number): string => {
  return `${(value * 100).toFixed(1)}%`;
};

export const getConfidenceColor = (value: number): string => {
  if (value >= 0.8) return 'var(--success)';
  if (value >= 0.5) return 'var(--warning)';
  return 'var(--danger)';
};
