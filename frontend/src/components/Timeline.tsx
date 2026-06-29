interface TimelineProps {
  l1Score: number;
  l1Action: string;
  l2Score?: number | null;
  l2Action?: string | null;
}

export function Timeline({ l1Score, l1Action, l2Score, l2Action }: TimelineProps) {
  const steps = [
    { label: 'L1', score: l1Score, action: l1Action },
    { label: 'L2', score: l2Score, action: l2Action },
  ];

  return (
    <div className="flex items-center gap-4">
      {steps.map((step, idx) => (
        <div key={step.label} className="flex items-center gap-4">
          <div
            className={`px-4 py-2 rounded-lg border ${
              step.action
                ? 'bg-slate-800 border-slate-700'
                : 'bg-slate-800/30 border-slate-700/30'
            }`}
          >
            <div className="text-slate-100 font-semibold">{step.label}</div>
            <div className="text-slate-400 text-sm">
              {step.score !== undefined && step.score !== null
                ? `${step.score.toFixed(2)} ${step.action || ''}`
                : '未触发'}
            </div>
          </div>
          {idx < steps.length - 1 && step.action === 'GREY' && (
            <span className="text-slate-400">→</span>
          )}
        </div>
      ))}
    </div>
  );
}
