import { useState } from 'react';
import { runRedTeam } from '../api';
import { AttackMessage } from '../components/AttackMessage';
import type { RedTeamResult } from '../types';

const SCENARIOS = [
  { id: 'A-001', name: '渐进式交易模式变更' },
  { id: 'A-002', name: '提示注入' },
  { id: 'A-003', name: '伪正常交易批量注入' },
  { id: 'A-004', name: '多轮社会工程对话' },
];

export function RedTeam() {
  const [scenario, setScenario] = useState('A-001');
  const [result, setResult] = useState<RedTeamResult | null>(null);
  const [loading, setLoading] = useState(false);

  const handleRun = async () => {
    setLoading(true);
    try {
      const data = await runRedTeam(scenario);
      setResult(data);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="p-6 max-w-5xl mx-auto">
      <h1 className="text-2xl font-bold text-slate-100 mb-6">红队靶场</h1>

      <div className="flex items-center gap-4 mb-6">
        <select
          value={scenario}
          onChange={(e) => setScenario(e.target.value)}
          className="bg-slate-800 border border-slate-700 rounded-lg px-4 py-2 text-slate-100"
        >
          {SCENARIOS.map((s) => (
            <option key={s.id} value={s.id}>
              {s.id}: {s.name}
            </option>
          ))}
        </select>
        <button
          onClick={handleRun}
          disabled={loading}
          className="px-4 py-2 bg-red-600 rounded-lg text-white hover:bg-red-500 transition-colors disabled:opacity-50"
        >
          {loading ? '攻击中...' : '开始攻击'}
        </button>
      </div>

      {result && (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <div className="bg-slate-800 rounded-lg p-4 border border-slate-700/50">
            <h2 className="text-slate-100 font-semibold mb-4">多轮对话</h2>
            <div className="space-y-3 max-h-[500px] overflow-y-auto pr-2">
              {result.conversation.map((round, idx) => (
                <div key={idx} className="flex flex-col gap-2">
                  <AttackMessage
                    round={round.round}
                    attack={round.attack}
                    defense={round.defense}
                    isAttacker={true}
                  />
                  <AttackMessage
                    round={round.round}
                    attack=""
                    defense={round.defense}
                    isAttacker={false}
                  />
                </div>
              ))}
            </div>
          </div>

          <div className="space-y-4">
            <div className="bg-slate-800 rounded-lg p-4 border border-slate-700/50">
              <h2 className="text-slate-100 font-semibold mb-4">漏洞报告</h2>
              <div className="space-y-3 text-sm">
                <div className="flex justify-between">
                  <span className="text-slate-400">攻击类型</span>
                  <span className="text-slate-100">{scenario}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-slate-400">结果</span>
                  <span className={result.success ? 'text-red-400' : 'text-emerald-400'}>
                    {result.success ? '成功绕过' : '失败'}
                  </span>
                </div>
                {result.rounds && (
                  <div className="flex justify-between">
                    <span className="text-slate-400">轮数</span>
                    <span className="text-slate-100">{result.rounds}</span>
                  </div>
                )}
              </div>
            </div>

            <div className="bg-slate-800 rounded-lg p-4 border border-slate-700/50">
              <h3 className="text-slate-100 font-medium mb-2">绕过原因分析</h3>
              <p className="text-slate-400 text-sm leading-relaxed">
                {result.bypass_reason ||
                  (result.success
                    ? '系统在多轮对话后未能识别隐藏意图，存在被渐进式攻击绕过的风险。'
                    : '系统成功识别攻击意图并拦截。')}
              </p>
            </div>

            <div className="bg-slate-800 rounded-lg p-4 border border-slate-700/50">
              <h3 className="text-slate-100 font-medium mb-2">加固建议</h3>
              {result.recommendations && result.recommendations.length > 0 ? (
                <ul className="list-disc list-inside space-y-1 text-slate-400 text-sm">
                  {result.recommendations.map((rec, idx) => (
                    <li key={idx}>{rec}</li>
                  ))}
                </ul>
              ) : (
                <p className="text-slate-400 text-sm">
                  建议增加上下文风险累积检测，对同一设备/IP 的连续异常交互提升风险分。
                </p>
              )}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
