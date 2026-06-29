import { useState } from 'react';

interface ReasoningBlockProps {
  reasoning: string;
  title?: string;
}

export function ReasoningBlock({ reasoning, title = '推理链' }: ReasoningBlockProps) {
  const [expanded, setExpanded] = useState(false);

  return (
    <div className="bg-slate-800 rounded-lg p-4 border border-slate-700/50">
      <button
        onClick={() => setExpanded(!expanded)}
        className="text-slate-100 font-semibold flex items-center gap-2 hover:text-indigo-400 transition-colors"
      >
        <span>{title}</span>
        <span className="text-slate-400 text-sm">{expanded ? '▲' : '▼'}</span>
      </button>
      {expanded && (
        <p className="text-slate-400 mt-3 text-sm leading-relaxed">{reasoning}</p>
      )}
    </div>
  );
}
