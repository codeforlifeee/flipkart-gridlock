import { useEffect, useState } from 'react';
import {
  Car, Users, AlertTriangle, Shield, TrendingUp,
  Clock, Camera, Activity
} from 'lucide-react';
import {
  BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip,
  ResponsiveContainer, PieChart, Pie, Cell, AreaChart, Area
} from 'recharts';
import { getAnalytics } from '../lib/api';
import type { AnalyticsData } from '../types';
import { VIOLATION_LABELS } from '../types';

const CHART_COLORS = ['#3b82f6', '#8b5cf6', '#ef4444', '#f59e0b', '#10b981', '#06b6d4', '#ec4899'];

export default function Dashboard() {
  const [data, setData] = useState<AnalyticsData | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    getAnalytics()
      .then(setData)
      .catch(console.error)
      .finally(() => setLoading(false));
  }, []);

  const stats = [
    {
      label: 'Total Violations',
      value: data?.total_violations ?? 0,
      icon: AlertTriangle,
      color: 'danger',
      change: '+12%',
    },
    {
      label: 'Today\'s Violations',
      value: data?.today_violations ?? 0,
      icon: Clock,
      color: 'warning',
      change: '+3',
    },
    {
      label: 'Avg Confidence',
      value: data ? `${(data.confidence_stats.avg * 100).toFixed(1)}%` : '—',
      icon: TrendingUp,
      color: '',
      change: 'stable',
    },
    {
      label: 'Active Models',
      value: 4,
      icon: Shield,
      color: 'success',
      change: 'All loaded',
    },
  ];

  const violationPieData = data
    ? Object.entries(data.violation_distribution).map(([key, value]) => ({
        name: VIOLATION_LABELS[key] || key,
        value,
      }))
    : [];

  const vehiclePieData = data
    ? Object.entries(data.vehicle_distribution).map(([key, value]) => ({
        name: key.replace(/_/g, ' '),
        value,
      }))
    : [];

  return (
    <div>
      {/* Header */}
      <div className="mb-8">
        <h1 className="text-2xl font-bold text-white tracking-tight">Dashboard</h1>
        <p className="text-sm text-slate-400 mt-1">
          Real-time traffic violation monitoring and analytics
        </p>
      </div>

      {/* Stat Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4 mb-8">
        {stats.map((stat, i) => (
          <div
            key={stat.label}
            className={`stat-card ${stat.color} animate-fade-in-up stagger-${i + 1}`}
            style={{ opacity: 0 }}
          >
            <div className="flex items-center justify-between mb-3">
              <div className="w-10 h-10 rounded-lg bg-slate-800/80 flex items-center justify-center">
                <stat.icon className="w-5 h-5 text-slate-400" />
              </div>
              <span className="text-[11px] font-medium text-emerald-400">{stat.change}</span>
            </div>
            <p className="text-2xl font-bold text-white">{stat.value}</p>
            <p className="text-xs text-slate-400 mt-1">{stat.label}</p>
          </div>
        ))}
      </div>

      {/* Charts Row */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6 mb-8">
        {/* Hourly Trend */}
        <div className="lg:col-span-2 glass-card p-6">
          <h3 className="text-sm font-semibold text-white mb-4 flex items-center gap-2">
            <Activity className="w-4 h-4 text-blue-400" />
            Hourly Violation Trend
          </h3>
          <ResponsiveContainer width="100%" height={260}>
            <AreaChart data={data?.hourly_trend || []}>
              <defs>
                <linearGradient id="violationGrad" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="5%" stopColor="#3b82f6" stopOpacity={0.3} />
                  <stop offset="95%" stopColor="#3b82f6" stopOpacity={0} />
                </linearGradient>
              </defs>
              <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
              <XAxis dataKey="hour" stroke="#475569" fontSize={11} tickFormatter={(h) => `${h}:00`} />
              <YAxis stroke="#475569" fontSize={11} />
              <Tooltip
                contentStyle={{
                  background: 'rgba(15,23,42,0.95)',
                  border: '1px solid rgba(148,163,184,0.15)',
                  borderRadius: '8px',
                }}
              />
              <Area
                type="monotone" dataKey="count" stroke="#3b82f6" strokeWidth={2}
                fillOpacity={1} fill="url(#violationGrad)"
              />
            </AreaChart>
          </ResponsiveContainer>
        </div>

        {/* Violation Distribution Pie */}
        <div className="glass-card p-6">
          <h3 className="text-sm font-semibold text-white mb-4 flex items-center gap-2">
            <AlertTriangle className="w-4 h-4 text-amber-400" />
            Violation Types
          </h3>
          {violationPieData.length > 0 ? (
            <ResponsiveContainer width="100%" height={260}>
              <PieChart>
                <Pie
                  data={violationPieData}
                  cx="50%" cy="50%"
                  innerRadius={55} outerRadius={90}
                  paddingAngle={3}
                  dataKey="value"
                >
                  {violationPieData.map((_, i) => (
                    <Cell key={i} fill={CHART_COLORS[i % CHART_COLORS.length]} />
                  ))}
                </Pie>
                <Tooltip
                  contentStyle={{
                    background: 'rgba(15,23,42,0.95)',
                    border: '1px solid rgba(148,163,184,0.15)',
                    borderRadius: '8px',
                  }}
                />
              </PieChart>
            </ResponsiveContainer>
          ) : (
            <div className="flex items-center justify-center h-[260px] text-slate-500 text-sm">
              No violations recorded yet
            </div>
          )}
          {/* Legend */}
          <div className="mt-2 space-y-1">
            {violationPieData.slice(0, 4).map((item, i) => (
              <div key={item.name} className="flex items-center justify-between text-xs">
                <div className="flex items-center gap-2">
                  <div className="w-2 h-2 rounded-full" style={{ background: CHART_COLORS[i] }} />
                  <span className="text-slate-400">{item.name}</span>
                </div>
                <span className="text-slate-300 font-medium">{item.value}</span>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Bottom Row */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Daily Trend */}
        <div className="glass-card p-6">
          <h3 className="text-sm font-semibold text-white mb-4 flex items-center gap-2">
            <Camera className="w-4 h-4 text-violet-400" />
            Daily Violations (Last 7 Days)
          </h3>
          <ResponsiveContainer width="100%" height={220}>
            <BarChart data={data?.daily_trend || []}>
              <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
              <XAxis dataKey="date" stroke="#475569" fontSize={10} />
              <YAxis stroke="#475569" fontSize={11} />
              <Tooltip
                contentStyle={{
                  background: 'rgba(15,23,42,0.95)',
                  border: '1px solid rgba(148,163,184,0.15)',
                  borderRadius: '8px',
                }}
              />
              <Bar dataKey="count" fill="#8b5cf6" radius={[4, 4, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>

        {/* Recent Violations */}
        <div className="glass-card p-6">
          <h3 className="text-sm font-semibold text-white mb-4 flex items-center gap-2">
            <Clock className="w-4 h-4 text-cyan-400" />
            Recent Violations
          </h3>
          <div className="space-y-3 max-h-[240px] overflow-y-auto">
            {(data?.recent_violations || []).length > 0 ? (
              data!.recent_violations.map((v) => (
                <div
                  key={v.id}
                  className="flex items-center justify-between p-3 rounded-lg bg-slate-900/50 border border-slate-800/50"
                >
                  <div>
                    <p className="text-sm font-medium text-slate-200">
                      {VIOLATION_LABELS[v.type || v.violation_type] || v.type || v.violation_type}
                    </p>
                    <p className="text-xs text-slate-500 mt-0.5">
                      {v.vehicle_type} • {v.plate_number || 'Unknown Plate'}
                    </p>
                  </div>
                  <div className="text-right">
                    <p className="text-sm font-semibold text-blue-400">
                      {((v.confidence || 0) * 100).toFixed(0)}%
                    </p>
                    <p className="text-[10px] text-slate-500">
                      {v.timestamp ? new Date(v.timestamp).toLocaleTimeString() : '—'}
                    </p>
                  </div>
                </div>
              ))
            ) : (
              <div className="text-center text-slate-500 text-sm py-8">
                No violations yet. Upload an image to get started.
              </div>
            )}
          </div>
        </div>

        {/* Vehicle Distribution */}
        <div className="glass-card p-6">
          <h3 className="text-sm font-semibold text-white mb-4 flex items-center gap-2">
            <Car className="w-4 h-4 text-emerald-400" />
            Vehicle Distribution
          </h3>
          <ResponsiveContainer width="100%" height={220}>
            <BarChart data={vehiclePieData} layout="vertical">
              <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
              <XAxis type="number" stroke="#475569" fontSize={11} />
              <YAxis type="category" dataKey="name" stroke="#475569" fontSize={11} width={80} />
              <Tooltip
                contentStyle={{
                  background: 'rgba(15,23,42,0.95)',
                  border: '1px solid rgba(148,163,184,0.15)',
                  borderRadius: '8px',
                }}
              />
              <Bar dataKey="value" fill="#10b981" radius={[0, 4, 4, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>

        {/* Quick Stats */}
        <div className="glass-card p-6">
          <h3 className="text-sm font-semibold text-white mb-4 flex items-center gap-2">
            <Users className="w-4 h-4 text-pink-400" />
            Detection Pipeline
          </h3>
          <div className="grid grid-cols-2 gap-3">
            {[
              { label: 'Vehicle Model', desc: 'YOLO11n • 8 classes', color: '#3b82f6' },
              { label: 'People Model', desc: 'YOLO11n • 53→15 classes', color: '#8b5cf6' },
              { label: 'Helmet Model', desc: 'YOLO • 2 classes', color: '#ef4444' },
              { label: 'Seatbelt Model', desc: 'YOLO • 2 classes', color: '#f59e0b' },
              { label: 'OCR Pipeline', desc: 'EasyOCR + Validator', color: '#10b981' },
              { label: 'Violation Engine', desc: '7 violation types', color: '#06b6d4' },
            ].map((item) => (
              <div
                key={item.label}
                className="p-3 rounded-lg bg-slate-900/50 border border-slate-800/30"
              >
                <div className="flex items-center gap-2 mb-1">
                  <div className="w-1.5 h-1.5 rounded-full" style={{ background: item.color }} />
                  <span className="text-xs font-medium text-slate-300">{item.label}</span>
                </div>
                <p className="text-[10px] text-slate-500">{item.desc}</p>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}
