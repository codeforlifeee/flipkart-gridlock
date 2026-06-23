import { useEffect, useState } from 'react';
import {
  Server, Database, HardDrive, Clock, Wifi, CheckCircle2,
  XCircle, RefreshCw
} from 'lucide-react';
import { getSystemStatus } from '../lib/api';
import type { SystemStatus } from '../types';

export default function SystemStatusPage() {
  const [status, setStatus] = useState<SystemStatus | null>(null);
  const [loading, setLoading] = useState(true);
  const [lastRefresh, setLastRefresh] = useState(new Date());

  const fetchStatus = () => {
    setLoading(true);
    getSystemStatus()
      .then(setStatus)
      .catch(console.error)
      .finally(() => {
        setLoading(false);
        setLastRefresh(new Date());
      });
  };

  useEffect(() => {
    fetchStatus();
    const interval = setInterval(fetchStatus, 10000);
    return () => clearInterval(interval);
  }, []);

  const formatUptime = (seconds: number) => {
    const h = Math.floor(seconds / 3600);
    const m = Math.floor((seconds % 3600) / 60);
    const s = Math.floor(seconds % 60);
    return `${h}h ${m}m ${s}s`;
  };

  const services = [
    {
      name: 'FastAPI Backend',
      status: status ? 'operational' : 'unknown',
      icon: Server,
      detail: status ? `Uptime: ${formatUptime(status.uptime_seconds)}` : '—',
    },
    {
      name: 'Detection Models',
      status: status?.models_loaded ? 'operational' : 'degraded',
      icon: Wifi,
      detail: status?.models_loaded ? '4/4 models loaded' : 'Models not loaded',
    },
    {
      name: 'SQLite Database',
      status: status?.database_connected ? 'operational' : 'error',
      icon: Database,
      detail: `${status?.total_violations ?? 0} violations stored`,
    },
    {
      name: 'Evidence Storage',
      status: 'operational',
      icon: HardDrive,
      detail: `${status?.disk_usage_mb?.toFixed(1) ?? 0} MB used`,
    },
  ];

  return (
    <div>
      <div className="mb-8 flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-white tracking-tight">System Status</h1>
          <p className="text-sm text-slate-400 mt-1">Backend infrastructure health monitoring</p>
        </div>
        <button
          onClick={fetchStatus}
          className="px-4 py-2 rounded-lg bg-slate-800 text-slate-300 hover:bg-slate-700 text-sm flex items-center gap-2 transition-colors"
        >
          <RefreshCw className={`w-4 h-4 ${loading ? 'animate-spin' : ''}`} />
          Refresh
        </button>
      </div>

      {/* Overall Status Banner */}
      <div className={`glass-card p-6 mb-6 border-l-4 ${
        status?.status === 'operational' ? 'border-l-emerald-500' : 'border-l-amber-500'
      }`}>
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3">
            {status?.status === 'operational' ? (
              <CheckCircle2 className="w-6 h-6 text-emerald-400" />
            ) : (
              <XCircle className="w-6 h-6 text-amber-400" />
            )}
            <div>
              <h2 className="text-lg font-semibold text-white">
                {status?.status === 'operational' ? 'All Systems Operational' : 'Connecting...'}
              </h2>
              <p className="text-xs text-slate-400">
                Last checked: {lastRefresh.toLocaleTimeString()}
              </p>
            </div>
          </div>
          <div className="text-right">
            <p className="text-sm text-slate-400">Uptime</p>
            <p className="text-lg font-bold text-white">
              {status ? formatUptime(status.uptime_seconds) : '—'}
            </p>
          </div>
        </div>
      </div>

      {/* Service Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-8">
        {services.map((service) => (
          <div key={service.name} className="glass-card p-5">
            <div className="flex items-center justify-between mb-3">
              <div className="flex items-center gap-3">
                <div className="w-10 h-10 rounded-lg bg-slate-800/80 flex items-center justify-center">
                  <service.icon className="w-5 h-5 text-slate-400" />
                </div>
                <span className="text-sm font-medium text-white">{service.name}</span>
              </div>
              <span className={`badge ${
                service.status === 'operational' ? 'badge-low' :
                service.status === 'degraded' ? 'badge-high' : 'badge-critical'
              }`}>
                {service.status}
              </span>
            </div>
            <p className="text-xs text-slate-400 ml-13">{service.detail}</p>
          </div>
        ))}
      </div>

      {/* Metrics */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        {[
          { label: 'Total Violations', value: status?.total_violations ?? 0, icon: Clock },
          { label: 'Evidence Files', value: status?.total_evidence ?? 0, icon: HardDrive },
          { label: 'Disk Usage', value: `${status?.disk_usage_mb?.toFixed(1) ?? 0} MB`, icon: Database },
          { label: 'API Status', value: status ? 'Online' : 'Offline', icon: Wifi },
        ].map((metric) => (
          <div key={metric.label} className="stat-card">
            <metric.icon className="w-4 h-4 text-slate-500 mb-2" />
            <p className="text-xl font-bold text-white">{metric.value}</p>
            <p className="text-xs text-slate-400">{metric.label}</p>
          </div>
        ))}
      </div>
    </div>
  );
}
