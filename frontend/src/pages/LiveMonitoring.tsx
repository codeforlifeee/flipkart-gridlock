import { useState, useEffect, useRef } from 'react';
import { MonitorPlay, Play, Pause, Video, AlertTriangle, Zap } from 'lucide-react';

export default function LiveMonitoring() {
  const [isRunning, setIsRunning] = useState(false);
  const [frameCount, setFrameCount] = useState(0);
  const [violations, setViolations] = useState<{ type: string; time: string; confidence: number }[]>([]);
  const intervalRef = useRef<ReturnType<typeof setInterval>>();

  useEffect(() => {
    if (isRunning) {
      intervalRef.current = setInterval(() => {
        setFrameCount((c) => c + 1);
        // Simulate random violation detection
        if (Math.random() < 0.15) {
          const types = ['helmet_violation', 'seatbelt_violation', 'triple_riding', 'wrong_side_driving'];
          setViolations((prev) => [
            {
              type: types[Math.floor(Math.random() * types.length)],
              time: new Date().toLocaleTimeString(),
              confidence: 0.6 + Math.random() * 0.35,
            },
            ...prev.slice(0, 19),
          ]);
        }
      }, 100);
    } else {
      clearInterval(intervalRef.current);
    }
    return () => clearInterval(intervalRef.current);
  }, [isRunning]);

  return (
    <div>
      <div className="mb-8 flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-white tracking-tight">Live Monitoring</h1>
          <p className="text-sm text-slate-400 mt-1">Real-time traffic feed analysis (simulated)</p>
        </div>
        <button
          onClick={() => setIsRunning(!isRunning)}
          className={`px-5 py-2.5 rounded-lg text-sm font-semibold flex items-center gap-2 transition-all ${
            isRunning
              ? 'bg-red-500/20 text-red-400 border border-red-500/30 hover:bg-red-500/30'
              : 'bg-gradient-to-r from-emerald-600 to-cyan-600 text-white hover:from-emerald-500 hover:to-cyan-500 shadow-lg shadow-emerald-500/20'
          }`}
        >
          {isRunning ? <Pause className="w-4 h-4" /> : <Play className="w-4 h-4" />}
          {isRunning ? 'Stop Feed' : 'Start Feed'}
        </button>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Video Feed */}
        <div className="lg:col-span-2 glass-card p-6">
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-sm font-semibold text-white flex items-center gap-2">
              <Video className="w-4 h-4 text-red-400" />
              Camera Feed — CAM-01
            </h3>
            {isRunning && (
              <div className="flex items-center gap-2">
                <div className="w-2 h-2 rounded-full bg-red-500 animate-pulse" />
                <span className="text-xs text-red-400 font-medium">LIVE</span>
              </div>
            )}
          </div>
          <div className="aspect-video bg-slate-900 rounded-xl border border-slate-800/50 flex items-center justify-center relative overflow-hidden">
            {isRunning ? (
              <>
                <div className="absolute inset-0 bg-gradient-to-br from-slate-800/50 to-slate-900/80" />
                <div className="relative z-10 text-center">
                  <MonitorPlay className="w-16 h-16 text-blue-400/40 mx-auto mb-3" />
                  <p className="text-slate-400 text-sm">Simulated live feed active</p>
                  <p className="text-xs text-slate-500 mt-1">Frame: {frameCount}</p>
                  <div className="mt-4 grid grid-cols-3 gap-2 text-center">
                    <div className="p-2 rounded bg-blue-500/10 border border-blue-500/20">
                      <p className="text-lg font-bold text-blue-400">{Math.floor(frameCount * 0.3)}</p>
                      <p className="text-[10px] text-slate-500">Vehicles</p>
                    </div>
                    <div className="p-2 rounded bg-violet-500/10 border border-violet-500/20">
                      <p className="text-lg font-bold text-violet-400">{Math.floor(frameCount * 0.15)}</p>
                      <p className="text-[10px] text-slate-500">People</p>
                    </div>
                    <div className="p-2 rounded bg-red-500/10 border border-red-500/20">
                      <p className="text-lg font-bold text-red-400">{violations.length}</p>
                      <p className="text-[10px] text-slate-500">Violations</p>
                    </div>
                  </div>
                </div>
                {/* Scanning effect */}
                <div
                  className="absolute left-0 right-0 h-0.5 bg-gradient-to-r from-transparent via-blue-500/60 to-transparent"
                  style={{
                    top: `${(frameCount * 3) % 100}%`,
                    transition: 'top 0.1s linear',
                  }}
                />
              </>
            ) : (
              <div className="text-center">
                <MonitorPlay className="w-16 h-16 text-slate-700 mx-auto mb-3" />
                <p className="text-slate-500">Click "Start Feed" to begin monitoring</p>
              </div>
            )}
          </div>
        </div>

        {/* Live Detection Log */}
        <div className="glass-card p-6">
          <h3 className="text-sm font-semibold text-white mb-4 flex items-center gap-2">
            <Zap className="w-4 h-4 text-amber-400" />
            Detection Log
          </h3>
          <div className="space-y-2 max-h-[500px] overflow-y-auto">
            {violations.length > 0 ? (
              violations.map((v, i) => (
                <div
                  key={i}
                  className="p-2.5 rounded-lg bg-red-500/5 border border-red-500/15 animate-fade-in-up"
                  style={{ opacity: 0, animationFillMode: 'forwards', animationDelay: '0s' }}
                >
                  <div className="flex items-center justify-between">
                    <div className="flex items-center gap-2">
                      <AlertTriangle className="w-3 h-3 text-red-400" />
                      <span className="text-xs font-medium text-slate-300">
                        {v.type.replace(/_/g, ' ')}
                      </span>
                    </div>
                    <span className="text-[10px] text-slate-500">{v.time}</span>
                  </div>
                  <div className="mt-1 flex items-center gap-2">
                    <div className="flex-1 h-1 bg-slate-800 rounded-full overflow-hidden">
                      <div
                        className="h-full bg-gradient-to-r from-red-500 to-amber-500 rounded-full"
                        style={{ width: `${v.confidence * 100}%` }}
                      />
                    </div>
                    <span className="text-[10px] text-slate-500">
                      {(v.confidence * 100).toFixed(0)}%
                    </span>
                  </div>
                </div>
              ))
            ) : (
              <div className="text-center py-12 text-slate-500 text-sm">
                {isRunning ? 'Monitoring...' : 'Start the feed to see detections'}
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
