import { HistoryItem } from '../types/prediction';

const HISTORY_KEY = 'freshscan_history';
const MAX_HISTORY = 20;

export const getHistory = (): HistoryItem[] => {
  try {
    const item = localStorage.getItem(HISTORY_KEY);
    return item ? JSON.parse(item) : [];
  } catch (e) {
    return [];
  }
};

export const addToHistory = (item: Omit<HistoryItem, 'id' | 'timestamp'>) => {
  const history = getHistory();
  const newItem: HistoryItem = {
    ...item,
    id: Math.random().toString(36).substring(2, 9),
    timestamp: Date.now(),
  };
  
  const newHistory = [newItem, ...history].slice(0, MAX_HISTORY);
  localStorage.setItem(HISTORY_KEY, JSON.stringify(newHistory));
  return newItem;
};

export const clearHistory = () => {
  localStorage.removeItem(HISTORY_KEY);
};
