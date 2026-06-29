import { useEffect, useRef, useState } from 'react';
import * as echarts from 'echarts';
import { runReview } from '../api';
import { GangCard } from '../components/GangCard';
import type { ReviewReport } from '../types';

export function Review() {
  const [date, setDate] = useState(new Date().toISOString().split('T')[0]);
  const [report, setReport] = useState<ReviewReport | null>(null);
  const [loading, setLoading] = useState(false);
  const chartRef = useRef<HTMLDivElement>(null);
  const chartInstance = useRef<echarts.ECharts | null>(null);

  useEffect(() => {
    if (!chartRef.current) return;
    chartInstance.current = echarts.init(chartRef.current);
    const resize = () => chartInstance.current?.resize();
    window.addEventListener('resize', resize);
    return () => {
      window.removeEventListener('resize', resize);
      chartInstance.current?.dispose();
    };
  }, []);

  useEffect(() => {
    if (!report?.graph) return;
    const categories = [
      { name: 'account', itemStyle: { color: '#6366f1' } },
      { name: 'device', itemStyle: { color: '#22c55e' } },
      { name: 'ip', itemStyle: { color: '#f59e0b' } },
    ];
    chartInstance.current?.setOption({
      backgroundColor: 'transparent',
      tooltip: {},
      legend: { data: categories.map((c) => c.name), textStyle: { color: '#94a3b8' } },
      series: [
        {
          type: 'graph',
          layout: 'force',
          data: report.graph.nodes.map((n) => ({
            ...n,
            category: categories.findIndex((c) => c.name === n.category),
          })),
          links: report.graph.links,
          categories,
          roam: true,
          label: { show: false },
          force: { repulsion: 200, edgeLength: 60 },
          lineStyle: { color: '#475569', curveness: 0.1 },
          emphasis: { focus: 'adjacency' },
        },
      ],
    });
  }, [report]);

  const handleRun = async () => {
    setLoading(true);
    try {
      const data = await runReview(date);
      setReport(data);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="p-6 max-w-6xl mx-auto">
      <h1 className="text-2xl font-bold text-slate-100 mb-6">复盘报告</h1>

      <div className="flex items-center gap-4 mb-6">
        <input
          type="date"
          value={date}
          onChange={(e) => setDate(e.target.value)}
          className="bg-slate-800 border border-slate-700 rounded-lg px-4 py-2 text-slate-100"
        />
        <button
          onClick={handleRun}
          disabled={loading}
          className="px-4 py-2 bg-indigo-600 rounded-lg text-white hover:bg-indigo-500 transition-colors disabled:opacity-50"
        >
          {loading ? '分析中...' : '运行分析'}
        </button>
      </div>

      {report && (
        <>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-6">
            <div className="bg-slate-800 rounded-lg p-4 border border-slate-700/50">
              <div className="text-2xl font-bold text-slate-100">{report.analyzed}</div>
              <div className="text-slate-400 text-sm">分析交易</div>
            </div>
            <div className="bg-slate-800 rounded-lg p-4 border border-slate-700/50">
              <div className="text-2xl font-bold text-slate-100">{report.nodes}</div>
              <div className="text-slate-400 text-sm">图节点</div>
            </div>
            <div className="bg-slate-800 rounded-lg p-4 border border-slate-700/50">
              <div className="text-2xl font-bold text-slate-100">{report.edges}</div>
              <div className="text-slate-400 text-sm">图边</div>
            </div>
            <div className="bg-slate-800 rounded-lg p-4 border border-slate-700/50">
              <div className="text-2xl font-bold text-slate-100">{report.communities}</div>
              <div className="text-slate-400 text-sm">发现团伙</div>
            </div>
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-3 gap-6 mb-6">
            <div className="lg:col-span-1 bg-slate-800 rounded-lg p-4 border border-slate-700/50">
              <h2 className="text-slate-100 font-semibold mb-4">分析过程</h2>
              <div className="space-y-3">
                {report.steps.map((step, idx) => (
                  <div key={idx} className="flex items-start gap-3">
                    <span className="flex-shrink-0 w-6 h-6 rounded-full bg-indigo-600 text-white text-xs flex items-center justify-center">
                      {idx + 1}
                    </span>
                    <p className="text-slate-300 text-sm">{step}</p>
                  </div>
                ))}
              </div>
            </div>

            <div className="lg:col-span-2 bg-slate-800 rounded-lg p-4 border border-slate-700/50">
              <h2 className="text-slate-100 font-semibold mb-4">关系图与社区检测</h2>
              <div ref={chartRef} className="h-96" />
            </div>
          </div>

          <h2 className="text-slate-100 font-semibold mb-4">可疑团伙</h2>
          <div className="space-y-4">
            {report.suspicious.map((gang, idx) => (
              <GangCard
                key={idx}
                index={idx}
                members={gang.members}
                fraudRate={gang.fraud_rate}
              />
            ))}
            {report.suspicious.length === 0 && (
              <p className="text-slate-400 text-center py-8">未发现可疑团伙</p>
            )}
          </div>
        </>
      )}
    </div>
  );
}
