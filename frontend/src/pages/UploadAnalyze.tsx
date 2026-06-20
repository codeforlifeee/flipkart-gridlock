import { useState, useCallback } from 'react';
import { Upload as UploadIcon, Loader2, CheckCircle2, AlertTriangle, Car, Users, Shield, FileText } from 'lucide-react';
import { analyzeImage } from '../lib/api';
import type { AnalysisResponse } from '../types';
import { VIOLATION_LABELS } from '../types';

export default function UploadAnalyze() {
  const [file, setFile] = useState<File | null>(null);
  const [preview, setPreview] = useState<string>('');
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<AnalysisResponse | null>(null);
  const [error, setError] = useState('');
  const [dragActive, setDragActive] = useState(false);

  const handleFile = useCallback((f: File) => {
    setFile(f);
    setPreview(URL.createObjectURL(f));
    setResult(null);
    setError('');
  }, []);

  const handleDrop = useCallback((e: React.DragEvent) => {
    e.preventDefault();
    setDragActive(false);
    const f = e.dataTransfer.files[0];
    if (f && f.type.startsWith('image/')) handleFile(f);
  }, [handleFile]);

  const handleAnalyze = async () => {
    if (!file) return;
    setLoading(true);
    setError('');
    try {
      const data = await analyzeImage(file);
      setResult(data);
    } catch (err: unknown) {
      const msg = err instanceof Error ? err.message : 'Analysis failed';
      setError(msg);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div>
      <div className="mb-8">
        <h1 className="text-2xl font-bold text-white tracking-tight">Upload & Analyze</h1>
        <p className="text-sm text-slate-400 mt-1">Upload a traffic image for instant violation detection</p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Upload Panel */}
        <div className="glass-card p-6">
          <div
            className={`upload-zone ${dragActive ? 'drag-active' : ''}`}
            onDragOver={(e) => { e.preventDefault(); setDragActive(true); }}
            onDragLeave={() => setDragActive(false)}
            onDrop={handleDrop}
            onClick={() => document.getElementById('file-input')?.click()}
          >
            <input
              id="file-input"
              type="file"
              accept="image/*"
              className="hidden"
              onChange={(e) => {
                const f = e.target.files?.[0];
                if (f) handleFile(f);
              }}
            />
            {preview ? (
              <img
                src={preview}
                alt="Preview"
                className="max-h-80 mx-auto rounded-lg object-contain"
              />
            ) : (
              <>
                <UploadIcon className="w-12 h-12 text-slate-500 mx-auto mb-4" />
                <p className="text-slate-300 font-medium">Drop an image here or click to browse</p>
                <p className="text-xs text-slate-500 mt-2">Supports JPG, PNG, WEBP</p>
              </>
            )}
          </div>

          {file && (
            <div className="mt-4 flex items-center justify-between">
              <div className="flex items-center gap-2">
                <FileText className="w-4 h-4 text-slate-400" />
                <span className="text-sm text-slate-300">{file.name}</span>
                <span className="text-xs text-slate-500">({(file.size / 1024).toFixed(0)} KB)</span>
              </div>
              <button
                onClick={handleAnalyze}
                disabled={loading}
                className="px-5 py-2 bg-gradient-to-r from-blue-600 to-violet-600 rounded-lg text-sm font-semibold text-white hover:from-blue-500 hover:to-violet-500 disabled:opacity-50 disabled:cursor-not-allowed transition-all flex items-center gap-2 shadow-lg shadow-blue-500/20"
              >
                {loading ? (
                  <>
                    <Loader2 className="w-4 h-4 animate-spin" />
                    Analyzing...
                  </>
                ) : (
                  <>
                    <Shield className="w-4 h-4" />
                    Analyze
                  </>
                )}
              </button>
            </div>
          )}

          {error && (
            <div className="mt-4 p-3 rounded-lg bg-red-500/10 border border-red-500/20 text-red-400 text-sm">
              {error}
            </div>
          )}
        </div>

        {/* Results Panel */}
        <div className="glass-card p-6">
          <h3 className="text-sm font-semibold text-white mb-4">Analysis Results</h3>

          {loading ? (
            <div className="flex flex-col items-center justify-center py-20 gap-4">
              <div className="w-16 h-16 rounded-full border-4 border-blue-500/20 border-t-blue-500 animate-spin" />
              <p className="text-sm text-slate-400">Running detection pipeline...</p>
              <div className="space-y-2 text-xs text-slate-500">
                <p>→ Vehicle Detection (YOLO11n)</p>
                <p>→ People Detection (YOLO11n)</p>
                <p>→ Helmet & Seatbelt Check</p>
                <p>→ Violation Analysis</p>
                <p>→ License Plate OCR</p>
              </div>
            </div>
          ) : result ? (
            <div className="space-y-4 animate-fade-in-up" style={{ opacity: 0, animationFillMode: 'forwards' }}>
              {/* Summary */}
              <div className="grid grid-cols-2 gap-3">
                <div className="p-3 rounded-lg bg-blue-500/10 border border-blue-500/20">
                  <div className="flex items-center gap-2 mb-1">
                    <Car className="w-4 h-4 text-blue-400" />
                    <span className="text-xs text-blue-300">Vehicles</span>
                  </div>
                  <p className="text-xl font-bold text-white">{result.vehicles_detected}</p>
                </div>
                <div className="p-3 rounded-lg bg-violet-500/10 border border-violet-500/20">
                  <div className="flex items-center gap-2 mb-1">
                    <Users className="w-4 h-4 text-violet-400" />
                    <span className="text-xs text-violet-300">People</span>
                  </div>
                  <p className="text-xl font-bold text-white">{result.people_detected}</p>
                </div>
                <div className={`p-3 rounded-lg ${result.violations_found > 0 ? 'bg-red-500/10 border border-red-500/20' : 'bg-emerald-500/10 border border-emerald-500/20'}`}>
                  <div className="flex items-center gap-2 mb-1">
                    <AlertTriangle className={`w-4 h-4 ${result.violations_found > 0 ? 'text-red-400' : 'text-emerald-400'}`} />
                    <span className={`text-xs ${result.violations_found > 0 ? 'text-red-300' : 'text-emerald-300'}`}>Violations</span>
                  </div>
                  <p className="text-xl font-bold text-white">{result.violations_found}</p>
                </div>
                <div className="p-3 rounded-lg bg-cyan-500/10 border border-cyan-500/20">
                  <div className="flex items-center gap-2 mb-1">
                    <CheckCircle2 className="w-4 h-4 text-cyan-400" />
                    <span className="text-xs text-cyan-300">Time</span>
                  </div>
                  <p className="text-xl font-bold text-white">{result.processing_time_ms.toFixed(0)}<span className="text-xs font-normal text-slate-400">ms</span></p>
                </div>
              </div>

              {/* Evidence Card */}
              {result.evidence && typeof result.evidence === 'object' && result.evidence !== null && 'card_filename' in result.evidence && (
                <div className="mb-4">
                  <h4 className="text-xs font-semibold text-blue-400 uppercase tracking-wider mb-2">
                    Evidence Card
                  </h4>
                  <div className="rounded-lg overflow-hidden border border-blue-500/20 bg-slate-900/50">
                    <img 
                      src={`http://localhost:8000/evidence/images/${result.evidence.card_filename}`} 
                      alt="Generated Evidence" 
                      className="w-full h-auto object-contain"
                    />
                  </div>
                </div>
              )}

              {/* Violations List */}
              {result.violations.length > 0 && (
                <div>
                  <h4 className="text-xs font-semibold text-red-400 uppercase tracking-wider mb-2">
                    ⚠ Violations Detected
                  </h4>
                  {result.violations.map((v, i) => (
                    <div
                      key={i}
                      className="p-3 rounded-lg bg-red-500/5 border border-red-500/15 mb-2"
                    >
                      <div className="flex items-center justify-between">
                        <span className="text-sm font-medium text-slate-200">
                          {VIOLATION_LABELS[v.type] || v.type}
                        </span>
                        <span className={`badge ${v.severity === 'critical' ? 'badge-critical' : v.severity === 'high' ? 'badge-high' : 'badge-medium'}`}>
                          {v.severity}
                        </span>
                      </div>
                      <p className="text-xs text-slate-400 mt-1">{v.reason}</p>
                      <div className="flex items-center gap-4 mt-2 text-xs text-slate-500">
                        <span>Confidence: {(v.confidence * 100).toFixed(1)}%</span>
                        <span>Fine: ₹{v.fine_amount}</span>
                        {v.vehicle_type && <span>Vehicle: {v.vehicle_type}</span>}
                      </div>
                    </div>
                  ))}
                </div>
              )}

              {/* Plate Numbers */}
              {result.plate_numbers.length > 0 && (
                <div>
                  <h4 className="text-xs font-semibold text-emerald-400 uppercase tracking-wider mb-2">
                    License Plates
                  </h4>
                  <div className="flex flex-wrap gap-2">
                    {result.plate_numbers.map((plate, i) => (
                      <span
                        key={i}
                        className="px-3 py-1 rounded-lg bg-emerald-500/10 border border-emerald-500/20 text-emerald-300 text-sm font-mono font-semibold"
                      >
                        {plate}
                      </span>
                    ))}
                  </div>
                </div>
              )}

              {/* Detections Detail */}
              <div>
                <h4 className="text-xs font-semibold text-slate-400 uppercase tracking-wider mb-2">
                  All Detections
                </h4>
                <div className="max-h-48 overflow-y-auto space-y-1.5">
                  {result.vehicle_detections.map((d, i) => (
                    <div key={`v-${i}`} className="flex items-center justify-between py-1.5 px-2 rounded bg-slate-900/50 text-xs">
                      <span className="text-blue-300">🚗 {d.vehicle_type || d.class_name}</span>
                      <span className="text-slate-400">{(d.confidence * 100).toFixed(1)}%</span>
                    </div>
                  ))}
                  {result.helmet_detections.map((d, i) => (
                    <div key={`h-${i}`} className="flex items-center justify-between py-1.5 px-2 rounded bg-slate-900/50 text-xs">
                      <span className={d.has_helmet ? 'text-emerald-300' : 'text-red-300'}>
                        {d.has_helmet ? '✅' : '❌'} {d.class_name}
                      </span>
                      <span className="text-slate-400">{(d.confidence * 100).toFixed(1)}%</span>
                    </div>
                  ))}
                  {result.seatbelt_detections.map((d, i) => (
                    <div key={`s-${i}`} className="flex items-center justify-between py-1.5 px-2 rounded bg-slate-900/50 text-xs">
                      <span className={d.has_seatbelt ? 'text-emerald-300' : 'text-red-300'}>
                        {d.has_seatbelt ? '✅' : '❌'} {d.class_name}
                      </span>
                      <span className="text-slate-400">{(d.confidence * 100).toFixed(1)}%</span>
                    </div>
                  ))}
                </div>
              </div>
            </div>
          ) : (
            <div className="flex flex-col items-center justify-center py-20 text-slate-500">
              <Shield className="w-12 h-12 mb-3 opacity-30" />
              <p className="text-sm">Upload an image to begin analysis</p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
