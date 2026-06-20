import { useState } from 'react';
import { FileSearch, Search, Image, AlertTriangle } from 'lucide-react';
import { VIOLATION_LABELS } from '../types';

// The evidence viewer works with the local evidence store
export default function EvidenceViewer() {
  const [searchId, setSearchId] = useState('');

  return (
    <div>
      <div className="mb-8">
        <h1 className="text-2xl font-bold text-white tracking-tight">Evidence Viewer</h1>
        <p className="text-sm text-slate-400 mt-1">View detailed evidence cards with annotated detection images</p>
      </div>

      {/* Search */}
      <div className="glass-card p-4 mb-6">
        <div className="flex items-center gap-3">
          <Search className="w-4 h-4 text-slate-500" />
          <input
            type="text"
            placeholder="Enter Evidence ID or plate number..."
            className="bg-transparent text-sm text-slate-200 placeholder-slate-500 outline-none flex-1"
            value={searchId}
            onChange={(e) => setSearchId(e.target.value)}
          />
          <button className="px-4 py-1.5 bg-blue-600 rounded-lg text-sm text-white hover:bg-blue-500 transition-colors">
            Search
          </button>
        </div>
      </div>

      {/* Evidence Cards Grid */}
      <div className="glass-card p-6">
        <div className="text-center py-16">
          <FileSearch className="w-16 h-16 text-slate-700 mx-auto mb-4" />
          <h3 className="text-lg font-medium text-slate-400 mb-2">Evidence cards appear here</h3>
          <p className="text-sm text-slate-500 max-w-md mx-auto">
            Upload and analyze traffic images to generate evidence cards. Each violation produces
            an annotated evidence card with bounding boxes, violation labels, timestamps, and
            license plate numbers.
          </p>
          <div className="mt-8 grid grid-cols-1 md:grid-cols-3 gap-4 max-w-2xl mx-auto">
            {['Original Image', 'Annotated Detection', 'Evidence Card'].map((label) => (
              <div key={label} className="p-4 rounded-xl bg-slate-900/50 border border-slate-800/30">
                <Image className="w-8 h-8 text-slate-600 mx-auto mb-2" />
                <p className="text-xs text-slate-500">{label}</p>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Evidence Format Info */}
      <div className="mt-6 glass-card p-6">
        <h3 className="text-sm font-semibold text-white mb-4 flex items-center gap-2">
          <AlertTriangle className="w-4 h-4 text-amber-400" />
          Evidence Card Format
        </h3>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
          {[
            { label: 'Header', desc: 'TrafficVision AI branding with timestamp' },
            { label: 'Detection Image', desc: 'Annotated image with bounding boxes' },
            { label: 'Violation Banner', desc: 'Color-coded violation type & severity' },
            { label: 'Metadata', desc: 'Evidence ID, confidence, plate #, fine amount' },
          ].map((item) => (
            <div key={item.label} className="p-3 rounded-lg bg-slate-900/50 border border-slate-800/30">
              <p className="text-xs font-medium text-slate-300 mb-1">{item.label}</p>
              <p className="text-[11px] text-slate-500">{item.desc}</p>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
