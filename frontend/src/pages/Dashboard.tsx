import { useEffect, useMemo, useRef } from 'react';
import { useNavigate } from 'react-router-dom';
import * as echarts from 'echarts';
import { detect, runReview, runRedTeam, sampleTxn } from '../api';
import { useTxnStore } from '../stores/useTxnStore';
import { TxnRow } from '../components/TxnRow';
import { StatCard } from '../components/StatCard';
import { LayerStatus } from '../components/LayerStatus';
import type { Transaction } from '../types';

const MERCHANTS = ['grocery', 'electronics', 'restaurant', 'travel', 'gaming'];
const LOCATIONS = ['Beijing', 'Shanghai', 'Shenzhen', 'Guangzhou', 'Chengdu'];

export function Dashboard() {
  const navigate = useNavigate();
  const { transactions, stats, addTransaction, setLayerStatus } = useTxnStore();
  const chartRef = useRef<HTMLDivElement>(null);
  const chartInstance = useRef<echarts.ECharts | null>(null);
  const scoreChartRef = useRef<HTMLDivElement>(null);
  const scoreChartInstance = useRef<echarts.ECharts | null>(null);

  useEffect(() => {
    if (!chartRef.current) return;
    chartInstance.current = echarts.init(chartRef.current);
    chartInstance.current.setOption({
      backgroundColor: 'transparent',
      series: [
        {
          type: 'pie',
          radius: ['40%', '70%'],
          data: [
            { value: stats.approve, name: '通过', itemStyle: { color: '#22c55e' } },
            { value: stats.reject, name: '拦截', itemStyle: { color: '#ef4444' } },
            { value: stats.grey, name: '灰色', itemStyle: { color: '#eab308' } },
          ],
          label: { color: '#94a3b8' },
        },
      ],
    });
    const resize = () => chartInstance.current?.resize();
    window.addEventListener('resize', resize);
    return () => {
      window.removeEventListener('resize', resize);
      chartInstance.current?.dispose();
    };
  }, []);

  useEffect(() => {
    chartInstance.current?.setOption({
      series: [
        {
          data: [
            { value: stats.approve, name: '通过', itemStyle: { color: '#22c55e' } },
            { value: stats.reject, name: '拦截', itemStyle: { color: '#ef4444' } },
            { value: stats.grey, name: '灰色', itemStyle: { color: '#eab308' } },
          ],
        },
      ],
    });
  }, [stats]);

  useEffect(() => {
    if (!scoreChartRef.current) return;
    scoreChartInstance.current = echarts.init(scoreChartRef.current);
    scoreChartInstance.current.setOption({
      backgroundColor: 'transparent',
      tooltip: { trigger: 'axis' },
      grid: { top: 30, right: 20, bottom: 30, left: 40 },
      xAxis: {
        type: 'category',
        data: ['0-0.2', '0.2-0.4', '0.4-0.6', '0.6-0.8', '0.8-1.0'],
        axisLine: { lineStyle: { color: '#475569' } },
        axisLabel: { color: '#94a3b8' },
      },
      yAxis: {
        type: 'value',
        axisLine: { lineStyle: { color: '#475569' } },
        axisLabel: { color: '#94a3b8' },
        splitLine: { lineStyle: { color: '#334155' } },
      },
      series: [
        {
          type: 'bar',
          data: [0, 0, 0, 0, 0],
          itemStyle: { color: '#6366f1', borderRadius: [4, 4, 0, 0] },
        },
      ],
    });
    const resize = () => scoreChartInstance.current?.resize();
    window.addEventListener('resize', resize);
    return () => {
      window.removeEventListener('resize', resize);
      scoreChartInstance.current?.dispose();
    };
  }, []);

  const scoreDistribution = useMemo(() => {
    const buckets = [0, 0, 0, 0, 0];
    transactions.forEach((t) => {
      const s = t.l1_score ?? 0;
      if (s < 0.2) buckets[0] += 1;
      else if (s < 0.4) buckets[1] += 1;
      else if (s < 0.6) buckets[2] += 1;
      else if (s < 0.8) buckets[3] += 1;
      else buckets[4] += 1;
    });
    return buckets;
  }, [transactions]);

  useEffect(() => {
    scoreChartInstance.current?.setOption({
      series: [{ data: scoreDistribution }],
    });
  }, [scoreDistribution]);

  const handleRunReview = async () => {
    const date = new Date().toISOString().split('T')[0];
    setLayerStatus('L3', true);
    try {
      await runReview(date);
      alert(`复盘任务完成: ${date}`);
      navigate('/review');
    } catch (err) {
      alert('复盘运行失败，请检查后端服务是否启动');
      console.error(err);
    } finally {
      setLayerStatus('L3', false);
    }
  };

  const handleRunRedTeam = async () => {
    setLayerStatus('L4', true);
    try {
      await runRedTeam('A-001');
      alert('红队攻击完成');
      navigate('/redteam');
    } catch (err) {
      alert('红队运行失败，请检查后端服务是否启动');
      console.error(err);
    } finally {
      setLayerStatus('L4', false);
    }
  };

  const simulateTxn = async () => {
    try {
      const base = await sampleTxn();
      const txn: Transaction = {
        ...base,
        timestamp: new Date().toISOString(),
      };
      const result = await detect(txn);
      addTransaction({ ...txn, ...result });
    } catch {
      // Fallback if sample endpoint is unavailable.
      const txn: Transaction = {
        txn_id: `tx_${Date.now()}`,
        account_id: `acc_${Math.floor(Math.random() * 1000)}`,
        amount: Math.floor(Math.random() * 20000),
        merchant: MERCHANTS[Math.floor(Math.random() * MERCHANTS.length)],
        device_id: `dev_${Math.floor(Math.random() * 100)}`,
        ip: `192.168.${Math.floor(Math.random() * 255)}.${Math.floor(Math.random() * 255)}`,
        location: LOCATIONS[Math.floor(Math.random() * LOCATIONS.length)],
        timestamp: new Date().toISOString(),
        velocity_1h: Math.floor(Math.random() * 20),
      };
      const result = await detect(txn);
      addTransaction({ ...txn, ...result });
    }
  };

  return (
    <div className="p-6 grid grid-cols-12 gap-6">
      <div className="col-span-12 flex items-center justify-between">
        <h1 className="text-2xl font-bold text-slate-100">Fast Anti Fraud 监控台</h1>
        <div className="flex items-center gap-3">
          <button
            onClick={simulateTxn}
            className="px-4 py-2 bg-indigo-600 rounded-lg text-white hover:bg-indigo-500 transition-colors"
          >
            模拟交易
          </button>
          <button
            onClick={handleRunReview}
            className="px-4 py-2 bg-slate-800 border border-slate-700 rounded-lg text-slate-100 hover:bg-slate-700 transition-colors"
          >
            运行复盘
          </button>
          <button
            onClick={handleRunRedTeam}
            className="px-4 py-2 bg-slate-800 border border-slate-700 rounded-lg text-slate-100 hover:bg-slate-700 transition-colors"
          >
            运行红队
          </button>
        </div>
      </div>

      <div className="col-span-12 lg:col-span-3 space-y-4">
        <StatCard label="总交易" value={stats.total} color="text-slate-100" />
        <StatCard label="通过" value={stats.approve} color="text-emerald-400" />
        <StatCard label="拦截" value={stats.reject} color="text-red-400" />
        <StatCard label="灰色" value={stats.grey} color="text-amber-400" />
      </div>

      <div className="col-span-12 lg:col-span-6 space-y-4">
        <div className="bg-slate-800 rounded-lg border border-slate-700/50 p-4">
          <h2 className="text-slate-100 font-semibold mb-4">实时交易流</h2>
          <div className="max-h-[400px] overflow-y-auto">
            {transactions.length === 0 ? (
              <p className="text-slate-400 text-sm py-8 text-center">暂无交易</p>
            ) : (
              transactions.map((txn) => <TxnRow key={txn.txn_id} txn={txn} />)
            )}
          </div>
        </div>
      </div>

      <div className="col-span-12 lg:col-span-3 space-y-4">
        <LayerStatus />
        <div className="bg-slate-800 rounded-lg p-4 border border-slate-700/50">
          <h3 className="text-slate-100 font-semibold mb-3">决策分布</h3>
          <div ref={chartRef} className="h-48" />
        </div>
        <div className="bg-slate-800 rounded-lg p-4 border border-slate-700/50">
          <h3 className="text-slate-100 font-semibold mb-3">L1 风险分分布</h3>
          <div ref={scoreChartRef} className="h-48" />
        </div>
      </div>
    </div>
  );
}
