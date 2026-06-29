import { Link } from 'react-router-dom';
import { RiskBadge } from './RiskBadge';
import type { Transaction, DetectionResult } from '../types';

interface TxnRowProps {
  txn: Transaction & DetectionResult;
}

export function TxnRow({ txn }: TxnRowProps) {
  return (
    <Link
      to={`/txn/${txn.txn_id}`}
      className="flex items-center justify-between px-4 py-3 hover:bg-slate-800/50 border-b border-slate-700/50 transition-colors"
    >
      <div className="flex items-center gap-4">
        <span className="text-slate-400 text-sm font-mono">{txn.txn_id}</span>
        <span className="text-slate-100">¥{txn.amount.toLocaleString()}</span>
        <span className="text-slate-400 text-sm">{txn.merchant}</span>
      </div>
      <div className="flex items-center gap-4">
        <span className="text-slate-400 text-sm">
          {(txn.l1_score ?? 0).toFixed(2)}
        </span>
        <RiskBadge action={txn.final_action || 'REVIEW'} />
      </div>
    </Link>
  );
}
