import { useParams, Link } from 'react-router-dom';
import { useTxnStore } from '../stores/useTxnStore';
import { Timeline } from '../components/Timeline';
import { ReasoningBlock } from '../components/ReasoningBlock';
import { submitFeedback } from '../api';

export function TxnDetail() {
  const { id } = useParams<{ id: string }>();
  const txn = useTxnStore((s) => s.transactions.find((t) => t.txn_id === id));

  if (!txn) {
    return (
      <div className="p-6">
        <Link to="/" className="text-indigo-400 hover:underline">← 返回</Link>
        <p className="text-slate-400 mt-4">交易不存在</p>
      </div>
    );
  }

  const handleFeedback = async (trueLabel: number) => {
    await submitFeedback([
      {
        txn_id: txn.txn_id,
        true_label: trueLabel,
        model_action: txn.final_action,
      },
    ]);
    alert('反馈已提交');
  };

  return (
    <div className="p-6 max-w-5xl mx-auto">
      <Link to="/" className="text-indigo-400 hover:underline">← 返回</Link>
      <h1 className="text-2xl font-bold text-slate-100 mt-4 mb-6">
        交易详情: {txn.txn_id}
      </h1>

      <div className="mb-8">
        <Timeline
          l1Score={txn.l1_score ?? 0}
          l1Action={txn.l1_action ?? ''}
          l2Score={txn.l2_score}
          l2Action={txn.l2_action}
        />
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <div className="bg-slate-800 rounded-lg p-6 border border-slate-700/50">
          <h2 className="text-slate-100 font-semibold mb-4">原始数据</h2>
          <div className="space-y-2 text-sm">
            <div className="flex justify-between">
              <span className="text-slate-400">金额</span>
              <span className="text-slate-100">¥{txn.amount.toLocaleString()}</span>
            </div>
            <div className="flex justify-between">
              <span className="text-slate-400">商户</span>
              <span className="text-slate-100">{txn.merchant}</span>
            </div>
            <div className="flex justify-between">
              <span className="text-slate-400">设备</span>
              <span className="text-slate-100">{txn.device_id}</span>
            </div>
            <div className="flex justify-between">
              <span className="text-slate-400">IP</span>
              <span className="text-slate-100">{txn.ip}</span>
            </div>
            <div className="flex justify-between">
              <span className="text-slate-400">位置</span>
              <span className="text-slate-100">{txn.location}</span>
            </div>
            <div className="flex justify-between">
              <span className="text-slate-400">1h速度</span>
              <span className="text-slate-100">{txn.velocity_1h}</span>
            </div>
          </div>
        </div>

        <div className="space-y-4">
          {txn.l1_reasoning && <ReasoningBlock reasoning={txn.l1_reasoning} title="Layer 1 判分理由" />}

          <div className="bg-slate-800 rounded-lg p-6 border border-slate-700/50">
            <h2 className="text-slate-100 font-semibold mb-4">Layer 2 研判结果</h2>
            <div className="space-y-2 text-sm">
              <div className="flex justify-between">
                <span className="text-slate-400">文本风险</span>
                <span className="text-slate-100">{txn.l2_score ? (txn.l2_score * 0.3).toFixed(2) : '-'}</span>
              </div>
              <div className="flex justify-between">
                <span className="text-slate-400">业务风险</span>
                <span className="text-slate-100">{txn.l2_score ? (txn.l2_score * 0.5).toFixed(2) : '-'}</span>
              </div>
              <div className="flex justify-between">
                <span className="text-slate-400">安全风险</span>
                <span className="text-slate-100">{txn.l2_score ? (txn.l2_score * 0.2).toFixed(2) : '-'}</span>
              </div>
              <div className="flex justify-between">
                <span className="text-slate-400">综合</span>
                <span className="text-slate-100">{txn.l2_score?.toFixed(2) ?? '-'} → {txn.l2_action}</span>
              </div>
            </div>
          </div>

          {txn.l2_reasoning && <ReasoningBlock reasoning={txn.l2_reasoning} />}
        </div>
      </div>

      <div className="mt-8 flex gap-3">
        <button
          onClick={() => handleFeedback(0)}
          className="px-4 py-2 bg-emerald-500/20 text-emerald-400 rounded-lg hover:bg-emerald-500/30 transition-colors"
        >
          确认误报
        </button>
        <button
          onClick={() => handleFeedback(1)}
          className="px-4 py-2 bg-red-500/20 text-red-400 rounded-lg hover:bg-red-500/30 transition-colors"
        >
          确认欺诈
        </button>
      </div>
    </div>
  );
}
