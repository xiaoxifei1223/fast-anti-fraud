interface RiskBadgeProps {
  action: string;
}

export function RiskBadge({ action }: RiskBadgeProps) {
  const styles = {
    APPROVE: 'bg-emerald-500/20 text-emerald-400 border-emerald-500/30',
    GREY: 'bg-amber-500/20 text-amber-400 border-amber-500/30',
    REJECT: 'bg-red-500/20 text-red-400 border-red-500/30',
  };

  return (
    <span
      className={`px-2 py-1 rounded text-xs font-medium border ${
        styles[action as keyof typeof styles] || 'bg-slate-700 text-slate-300'
      }`}
    >
      {action}
    </span>
  );
}
