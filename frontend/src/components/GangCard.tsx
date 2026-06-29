interface GangCardProps {
  index: number;
  members: string[];
  fraudRate: number;
}

export function GangCard({ index, members, fraudRate }: GangCardProps) {
  return (
    <div className="bg-slate-800 rounded-lg p-4 border border-slate-700/50">
      <div className="flex items-center justify-between mb-3">
        <h3 className="text-slate-100 font-semibold">团伙 #{index + 1}</h3>
        <span className="text-red-400 font-medium">欺诈率: {(fraudRate * 100).toFixed(0)}%</span>
      </div>
      <p className="text-slate-400 text-sm mb-2">
        成员: {members.slice(0, 10).join(', ')}
        {members.length > 10 && ` ...等 ${members.length} 个`}
      </p>
      <p className="text-slate-500 text-xs">共同特征: 共享设备/IP</p>
    </div>
  );
}
