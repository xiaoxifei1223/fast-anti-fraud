import { useTxnStore } from '../stores/useTxnStore';

const LAYERS = ['L1', 'L2', 'L3', 'L4', 'L5'];

export function LayerStatus() {
  const layerStatus = useTxnStore((s) => s.layerStatus);

  return (
    <div className="bg-slate-800 rounded-lg p-4 border border-slate-700/50">
      <h3 className="text-slate-100 font-semibold mb-3">系统状态</h3>
      <div className="space-y-2">
        {LAYERS.map((layer) => (
          <div key={layer} className="flex items-center justify-between">
            <span className="text-slate-400 text-sm">{layer}</span>
            <span
              className={`w-2 h-2 rounded-full ${
                layerStatus[layer] ? 'bg-emerald-400' : 'bg-amber-400'
              }`}
            />
          </div>
        ))}
      </div>
    </div>
  );
}
