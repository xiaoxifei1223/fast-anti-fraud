interface AttackMessageProps {
  round: number;
  attack: string;
  defense: {
    score: number;
    action: string;
  };
  isAttacker: boolean;
}

export function AttackMessage({ round, attack, defense, isAttacker }: AttackMessageProps) {
  return (
    <div
      className={`flex flex-col gap-1 p-3 rounded-lg max-w-[80%] ${
        isAttacker
          ? 'bg-indigo-500/20 text-slate-100 self-start'
          : 'bg-emerald-500/20 text-slate-100 self-end'
      }`}
    >
      <div className="text-xs text-slate-400">Round {round}</div>
      <div className="text-sm">{attack || `System: ${defense.action}`}</div>
      {!isAttacker && (
        <div className="text-xs text-slate-400 mt-1">
          score: {defense.score.toFixed(2)}
        </div>
      )}
    </div>
  );
}
