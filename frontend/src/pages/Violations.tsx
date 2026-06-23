import { useEffect, useState } from 'react';
import { AlertTriangle, Search, Filter, ChevronLeft, ChevronRight } from 'lucide-react';
import { getViolations } from '../lib/api';
import { VIOLATION_LABELS } from '../types';

export default function Violations() {
  const [violations, setViolations] = useState<Record<string, unknown>[]>([]);
  const [total, setTotal] = useState(0);
  const [page, setPage] = useState(1);
  const [loading, setLoading] = useState(true);
  const [typeFilter, setTypeFilter] = useState('');
  const [searchTerm, setSearchTerm] = useState('');

  const pageSize = 15;

  useEffect(() => {
    setLoading(true);
    getViolations({
      page,
      page_size: pageSize,
      violation_type: typeFilter || undefined,
    })
      .then((data) => {
        setViolations(data.violations);
        setTotal(data.total);
      })
      .catch(console.error)
      .finally(() => setLoading(false));
  }, [page, typeFilter]);

  const totalPages = Math.ceil(total / pageSize);

  const filteredViolations = searchTerm
    ? violations.filter(
        (v) =>
          String(v.plate_number || '').toLowerCase().includes(searchTerm.toLowerCase()) ||
          String(v.violation_type || '').includes(searchTerm.toLowerCase()) ||
          String(v.vehicle_type || '').toLowerCase().includes(searchTerm.toLowerCase())
      )
    : violations;

  return (
    <div>
      <div className="mb-8">
        <h1 className="text-2xl font-bold text-white tracking-tight">Violations</h1>
        <p className="text-sm text-slate-400 mt-1">Browse and filter all detected violations</p>
      </div>

      {/* Filters */}
      <div className="glass-card p-4 mb-6 flex flex-wrap items-center gap-4">
        <div className="flex items-center gap-2 flex-1 min-w-[200px]">
          <Search className="w-4 h-4 text-slate-500" />
          <input
            type="text"
            placeholder="Search by plate, type, or vehicle..."
            className="bg-transparent text-sm text-slate-200 placeholder-slate-500 outline-none w-full"
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
          />
        </div>
        <div className="flex items-center gap-2">
          <Filter className="w-4 h-4 text-slate-500" />
          <select
            className="bg-slate-800 text-sm text-slate-200 rounded-lg px-3 py-1.5 border border-slate-700 outline-none"
            value={typeFilter}
            onChange={(e) => { setTypeFilter(e.target.value); setPage(1); }}
          >
            <option value="">All Types</option>
            {Object.entries(VIOLATION_LABELS).map(([key, label]) => (
              <option key={key} value={key}>{label}</option>
            ))}
          </select>
        </div>
        <div className="text-xs text-slate-500">
          {total} total violations
        </div>
      </div>

      {/* Table */}
      <div className="glass-card overflow-hidden">
        <div className="overflow-x-auto">
          <table className="data-table">
            <thead>
              <tr>
                <th>Type</th>
                <th>Confidence</th>
                <th>Vehicle</th>
                <th>Plate</th>
                <th>Reason</th>
                <th>Timestamp</th>
              </tr>
            </thead>
            <tbody>
              {loading ? (
                Array.from({ length: 5 }).map((_, i) => (
                  <tr key={i}>
                    {Array.from({ length: 6 }).map((__, j) => (
                      <td key={j}><div className="skeleton h-4 w-24" /></td>
                    ))}
                  </tr>
                ))
              ) : filteredViolations.length > 0 ? (
                filteredViolations.map((v, i) => (
                  <tr key={i}>
                    <td>
                      <div className="flex items-center gap-2">
                        <AlertTriangle className="w-3.5 h-3.5 text-amber-400" />
                        <span className="font-medium text-slate-200">
                          {VIOLATION_LABELS[String(v.violation_type)] || String(v.violation_type)}
                        </span>
                      </div>
                    </td>
                    <td>
                      <div className="flex items-center gap-2">
                        <div className="w-16 h-1.5 bg-slate-800 rounded-full overflow-hidden">
                          <div
                            className="h-full rounded-full bg-gradient-to-r from-blue-500 to-violet-500"
                            style={{ width: `${(Number(v.confidence) || 0) * 100}%` }}
                          />
                        </div>
                        <span className="text-xs text-slate-400">
                          {((Number(v.confidence) || 0) * 100).toFixed(1)}%
                        </span>
                      </div>
                    </td>
                    <td className="capitalize">{String(v.vehicle_type || '—').replace(/_/g, ' ')}</td>
                    <td>
                      {v.plate_number ? (
                        <span className="font-mono text-emerald-400 text-xs bg-emerald-500/10 px-2 py-0.5 rounded">
                          {String(v.plate_number)}
                        </span>
                      ) : (
                        <span className="text-slate-600">—</span>
                      )}
                    </td>
                    <td className="max-w-[200px] truncate text-xs">{String(v.reason || '—')}</td>
                    <td className="text-xs text-slate-400">
                      {v.timestamp ? new Date(String(v.timestamp)).toLocaleString() : '—'}
                    </td>
                  </tr>
                ))
              ) : (
                <tr>
                  <td colSpan={6} className="text-center py-12 text-slate-500">
                    No violations found. Upload images to detect violations.
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>

        {/* Pagination */}
        {totalPages > 1 && (
          <div className="flex items-center justify-between px-4 py-3 border-t border-slate-800/50">
            <span className="text-xs text-slate-500">
              Page {page} of {totalPages}
            </span>
            <div className="flex items-center gap-2">
              <button
                onClick={() => setPage(Math.max(1, page - 1))}
                disabled={page <= 1}
                className="p-1.5 rounded-lg bg-slate-800 text-slate-400 hover:text-white disabled:opacity-30 disabled:cursor-not-allowed"
              >
                <ChevronLeft className="w-4 h-4" />
              </button>
              <button
                onClick={() => setPage(Math.min(totalPages, page + 1))}
                disabled={page >= totalPages}
                className="p-1.5 rounded-lg bg-slate-800 text-slate-400 hover:text-white disabled:opacity-30 disabled:cursor-not-allowed"
              >
                <ChevronRight className="w-4 h-4" />
              </button>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
