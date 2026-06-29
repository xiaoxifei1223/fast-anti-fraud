import axios from 'axios';
import type { DetectionResult, ReviewReport, RedTeamResult, Transaction } from './types';

const API_BASE = import.meta.env.VITE_API_BASE || '';

const api = axios.create({
  baseURL: API_BASE,
  headers: {
    'Content-Type': 'application/json',
  },
});

export async function detect(txn: Transaction): Promise<DetectionResult> {
  const res = await api.post('/detect', txn);
  return res.data;
}

export async function sampleTxn(): Promise<Transaction> {
  const res = await api.get('/sample-txn');
  return res.data;
}

export async function runReview(date: string): Promise<ReviewReport> {
  const res = await api.post('/review/run', null, { params: { date } });
  return res.data;
}

export async function runRedTeam(scenario: string): Promise<RedTeamResult> {
  const res = await api.post('/redteam/run', null, { params: { scenario } });
  return res.data;
}

export async function submitFeedback(feedback: unknown[]): Promise<{ threshold: number }> {
  const res = await api.post('/feedback', feedback);
  return res.data;
}

export function createEventSource(): EventSource {
  return new EventSource(`${API_BASE}/events`);
}
