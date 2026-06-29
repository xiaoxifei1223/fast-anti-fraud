import { create } from 'zustand';
import type { DetectionResult, Transaction } from '../types';

interface TxnState {
  transactions: (Transaction & DetectionResult)[];
  stats: {
    total: number;
    approve: number;
    reject: number;
    grey: number;
  };
  layerStatus: Record<string, boolean>;
  addTransaction: (txn: Transaction & DetectionResult) => void;
  setLayerStatus: (layer: string, active: boolean) => void;
}

export const useTxnStore = create<TxnState>((set) => ({
  transactions: [],
  stats: { total: 0, approve: 0, reject: 0, grey: 0 },
  layerStatus: {
    L1: true,
    L2: true,
    L3: false,
    L4: false,
    L5: true,
  },
  addTransaction: (txn) =>
    set((state) => {
      const next = [txn, ...state.transactions].slice(0, 50);
      const action = txn.final_action;
      return {
        transactions: next,
        stats: {
          total: state.stats.total + 1,
          approve: state.stats.approve + (action === 'APPROVE' ? 1 : 0),
          reject: state.stats.reject + (action === 'REJECT' ? 1 : 0),
          grey: state.stats.grey + (action === 'GREY' ? 1 : 0),
        },
      };
    }),
  setLayerStatus: (layer, active) =>
    set((state) => ({
      layerStatus: { ...state.layerStatus, [layer]: active },
    })),
}));
