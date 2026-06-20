import { useEffect, useState } from 'react';
import {
  Cpu, CheckCircle2, XCircle, Gauge, Clock, Layers, RefreshCw
} from 'lucide-react';
import { getModelHealth } from '../lib/api';
import type { ModelHealth } from '../types';

const MODEL_DISPLAY = {
  vehicle: { name: 'Vehicle Detector', color: '#3b82f6', desc: 'YOLO11n — 8 vehicle classes' },
  people: { name: 'People Detector', color: '#8b5cf6', desc: 'YOLO11n — 53→15 canonical classes' },
  helmet: { name: 'Helmet Detector', color: '#ef4444', desc: 'YOLO — helmet / no_helmet' },
  seatbelt: { name: 'Seatbelt Detector', color: '#f59e0b', desc: 'YOLO — seatbelt / no_seatbelt' },
};

export default function ModelHealthPage() {
  const [health, setHealth] = useState<ModelHealth | null>(null);
  const [loading, setLoading] = useState(true);

  const fetchHealth = () => {
    setLoading(true);
    getModelHealth()
      .then(setHealth)
      .catch(console.error)
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    fetchHealth();
  }, []);

  return (
    <div>
      <div className="mb-8 flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-white tracking-tight">Model Health</h1>
          <p className="text-sm text-slate-400 mt-1">Detection model status, classes, and performance</p>
        </div>
        <button
          onClick={fetchHealth}
          className="px-4 py-2 rounded-lg bg-slate-800 text-slate-300 hover:bg-slate-700 text-sm flex items-center gap-2 transition-colors"
        >
          <RefreshCw className={`w-4 h-4 ${loading ? 'animate-spin' : ''}`} />
          Refresh
        </button>
      </div>

      {/* Summary */}
      <div className={`glass-card p-5 mb-6 border-l-4 ${
        health?.initialized ? 'border-l-emerald-500' : 'border-l-amber-500'
      }`}>
        <div className="flex items-center gap-3">
          {health?.initialized ? (
            <CheckCircle2 className="w-5 h-5 text-emerald-400" />
          ) : (
            <XCircle className="w-5 h-5 text-amber-400" />
          )}
          <span className="text-sm font-medium text-white">
            {health?.initialized ? 'All models initialized' : 'Connecting to backend...'}
          </span>
        </div>
      </div>

      {/* Model Cards */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {Object.entries(MODEL_DISPLAY).map(([key, display]) => {
          const model = health?.models?.[key];
          const loadTime = health?.load_times?.[key];

          return (
            <div key={key} className="glass-card p-6">
              <div className="flex items-center justify-between mb-4">
                <div className="flex items-center gap-3">
                  <div
                    className="w-10 h-10 rounded-xl flex items-center justify-center"
                    style={{ background: `${display.color}20` }}
                  >
                    <Cpu className="w-5 h-5" style={{ color: display.color }} />
                  </div>
                  <div>
                    <h3 className="text-sm font-semibold text-white">{display.name}</h3>
                    <p className="text-[11px] text-slate-500">{display.desc}</p>
                  </div>
                </div>
                <span className={`badge ${model?.loaded ? 'badge-low' : 'badge-critical'}`}>
                  {model?.loaded ? 'loaded' : 'not loaded'}
                </span>
              </div>

              <div className="grid grid-cols-2 gap-3">
                <div className="p-3 rounded-lg bg-slate-900/50">
                  <div className="flex items-center gap-2 mb-1">
                    <Layers className="w-3 h-3 text-slate-500" />
                    <span className="text-[10px] text-slate-500 uppercase">Classes</span>
                  </div>
                  <p className="text-sm font-semibold text-white">
                    {model?.classes
                      ? Object.keys(model.classes).length
                      : model?.raw_classes ?? '—'}
                  </p>
                </div>
                <div className="p-3 rounded-lg bg-slate-900/50">
                  <div className="flex items-center gap-2 mb-1">
                    <Clock className="w-3 h-3 text-slate-500" />
                    <span className="text-[10px] text-slate-500 uppercase">Load Time</span>
                  </div>
                  <p className="text-sm font-semibold text-white">
                    {loadTime != null ? `${loadTime.toFixed(2)}s` : '—'}
                  </p>
                </div>
                <div className="p-3 rounded-lg bg-slate-900/50">
                  <div className="flex items-center gap-2 mb-1">
                    <Gauge className="w-3 h-3 text-slate-500" />
                    <span className="text-[10px] text-slate-500 uppercase">Conf Threshold</span>
                  </div>
                  <p className="text-sm font-semibold text-white">
                    {model?.confidence_threshold != null
                      ? `${(model.confidence_threshold * 100).toFixed(0)}%`
                      : '—'}
                  </p>
                </div>
                <div className="p-3 rounded-lg bg-slate-900/50">
                  <div className="flex items-center gap-2 mb-1">
                    <Cpu className="w-3 h-3 text-slate-500" />
                    <span className="text-[10px] text-slate-500 uppercase">Path</span>
                  </div>
                  <p className="text-[10px] font-mono text-slate-400 truncate">
                    {model?.model_path?.split(/[/\\]/).pop() ?? '—'}
                  </p>
                </div>
              </div>

              {/* Class List */}
              {model?.classes && (
                <div className="mt-4">
                  <p className="text-[10px] text-slate-500 uppercase mb-2">Class Names</p>
                  <div className="flex flex-wrap gap-1.5">
                    {Object.entries(model.classes).map(([id, name]) => (
                      <span
                        key={id}
                        className="px-2 py-0.5 rounded text-[10px] bg-slate-800 text-slate-300 border border-slate-700/50"
                      >
                        {String(name)}
                      </span>
                    ))}
                  </div>
                </div>
              )}
              {model?.canonical_classes && (
                <div className="mt-4">
                  <p className="text-[10px] text-slate-500 uppercase mb-2">Canonical Classes</p>
                  <div className="flex flex-wrap gap-1.5">
                    {model.canonical_classes.map((cls) => (
                      <span
                        key={cls}
                        className="px-2 py-0.5 rounded text-[10px] bg-violet-900/30 text-violet-300 border border-violet-700/30"
                      >
                        {cls}
                      </span>
                    ))}
                  </div>
                </div>
              )}
            </div>
          );
        })}
      </div>

      {/* OCR Pipeline Info */}
      <div className="mt-6 glass-card p-6">
        <h3 className="text-sm font-semibold text-white mb-4">OCR Pipeline</h3>
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
          {[
            { label: 'Plate Detector', desc: 'YOLO-based license plate detection' },
            { label: 'Plate Enhancer', desc: 'CLAHE + sharpness + deskew' },
            { label: 'OCR Recognizer', desc: 'EasyOCR (English, beam search)' },
            { label: 'Plate Validator', desc: 'Indian format validation + correction' },
          ].map((module) => (
            <div key={module.label} className="p-3 rounded-lg bg-emerald-500/5 border border-emerald-500/15">
              <p className="text-xs font-medium text-emerald-300">{module.label}</p>
              <p className="text-[10px] text-slate-500 mt-1">{module.desc}</p>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
