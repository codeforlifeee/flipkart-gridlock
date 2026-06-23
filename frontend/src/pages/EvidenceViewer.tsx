import { useState, useEffect } from 'react';
import { FileSearch, Search, Image, AlertTriangle, Loader2 } from 'lucide-react';
import { getViolations } from '../lib/api';
import type { ViolationRecord } from '../types';

// The evidence viewer works with the local evidence store
export default function EvidenceViewer() {
  const [searchId, setSearchId] = useState('');
  const [evidenceCards, setEvidenceCards] = useState<ViolationRecord[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchRecentEvidence = async () => {
      try {
        setLoading(true);
        // Fetch most recent violations to extract their evidence cards
        const data = await getViolations({ page: 1, page_size: 12 });
        // Filter out any violations that might not have an associated image
        setEvidenceCards(data.violations.filter((v: ViolationRecord) => v.image_path));
      } catch (error) {
        console.error("Failed to fetch evidence:", error);
      } finally {
        setLoading(false);
      }
    };
    fetchRecentEvidence();
  }, []);

  const filteredCards = evidenceCards.filter(card => 
    card.id.toLowerCase().includes(searchId.toLowerCase()) || 
    (card.plate_number && card.plate_number.toLowerCase().includes(searchId.toLowerCase()))
  );

  // Extract just the filename from the absolute path returned by the backend
  const getFileName = (path: string) => {
    if (!path) return '';
    return path.split('\\').pop()?.split('/').pop() || '';
  };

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
        </div>
      </div>

      {/* Evidence Cards Grid */}
      <div className="glass-card p-6">
        {loading ? (
          <div className="flex flex-col items-center justify-center py-16">
            <Loader2 className="w-8 h-8 animate-spin text-blue-500 mb-4" />
            <p className="text-slate-400">Loading recent evidence...</p>
          </div>
        ) : filteredCards.length > 0 ? (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {filteredCards.map((card) => (
              <div key={card.id} className="rounded-xl overflow-hidden border border-slate-800/50 bg-slate-900/50 flex flex-col">
                <img 
                  src={`http://localhost:8000/evidence/images/${getFileName(card.image_path)}`} 
                  alt="Evidence Card" 
                  className="w-full h-auto object-contain bg-black/50"
                  onError={(e) => {
                    (e.target as HTMLImageElement).src = 'data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSIxMDAlIiBoZWlnaHQ9IjEwMCUiIHZpZXdCb3g9IjAgMCAxMDAgMTAwIiBwcmVzZXJ2ZUFzcGVjdFJhdGlvPSJub25lIj48cmVjdCB3aWR0aD0iMTAwJSIgaGVpZ2h0PSIxMDAlIiBmaWxsPSIjMWUxZTFlIi8+PHRleHQgeD0iNTAlIiB5PSI1MCUiIGRvbWluYW50LWJhc2VsaW5lPSJtaWRkbGUiIHRleHQtYW5jaG9yPSJtaWRkbGUiIGZpbGw9IiM1NTUiIGZvbnQtZmFtaWx5PSJzYW5zLXNlcmlmIiBmb250LXNpemU9IjE0Ij5JbWFnZSBOb3QgRm91bmQ8L3RleHQ+PC9zdmc+';
                  }}
                />
              </div>
            ))}
          </div>
        ) : (
          <div className="text-center py-16">
            <FileSearch className="w-16 h-16 text-slate-700 mx-auto mb-4" />
            <h3 className="text-lg font-medium text-slate-400 mb-2">
              {searchId ? 'No evidence found matching your search' : 'No evidence cards generated yet'}
            </h3>
            <p className="text-sm text-slate-500 max-w-md mx-auto">
              Upload and analyze traffic images to generate evidence cards. Each violation produces
              an annotated evidence card with bounding boxes, violation labels, timestamps, and
              license plate numbers.
            </p>
          </div>
        )}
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
