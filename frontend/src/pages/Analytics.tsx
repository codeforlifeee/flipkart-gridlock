import { useEffect, useState } from 'react';
import {
  BarChart3, TrendingUp, PieChart as PieIcon, Activity
} from 'lucide-react';
import {
  BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip,
  ResponsiveContainer, PieChart, Pie, Cell, AreaChart, Area,
  RadarChart, PolarGrid, PolarAngleAxis, Radar
} from 'recharts';
import { getAnalytics } from '../lib/api';
import type { AnalyticsData } from '../types';
import { VIOLATION_LABELS } from '../types';

const COLORS = ['#3b82f6', '#8b5cf6', '#ef4444', '#f59e0b', '#10b981', '#06b6d4', '#ec4899'];

export default function Analytics() {
  const [data, setData] = useState<AnalyticsData | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    getAnalytics()
      .then(setData)
      .catch(console.error)
      .finally(() => setLoading(false));
  }, []);

  const violationChartData = data
    ? Object.entries(data.violation_distribution).map(([key, value]) => ({
        name: VIOLATION_LABELS[key] || key,
        value,
        shortName: (VIOLATION_LABELS[key] || key).split(' ')[0],
      }))
    : [];

  const vehicleChartData = data
    ? Object.entries(data.vehicle_distribution).map(([key, value]) => ({
        name: key.replace(/_/g, ' '),
        count: value,
      }))
    : [];

  const radarData = violationChartData.map((d) => ({
    subject: d.shortName,
    value: d.value,
    fullMark: Math.max(...violationChartData.map((v) => v.value), 1),
  }));

  return (
    <div>
      <div className="mb-8">
        <h1 className="text-2xl font-bold text-white tracking-tight">Analytics</h1>
        <p className="text-sm text-slate-400 mt-1">Comprehensive traffic violation analytics and trends</p>
      </div>

      {/* Summary Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 mb-8">
        <div className="stat-card">
          <div className="flex items-center gap-2 mb-2">
            <BarChart3 className="w-4 h-4 text-blue-400" />
            <span className="text-xs text-slate-400">Total Violations</span>
          </div>
          <p className="text-3xl font-bold text-white">{data?.total_violations ?? 0}</p>
        </div>
        <div className="stat-card warning">
          <div className="flex items-center gap-2 mb-2">
            <Activity className="w-4 h-4 text-amber-400" />
            <span className="text-xs text-slate-400">Today</span>
          </div>
          <p className="text-3xl font-bold text-white">{data?.today_violations ?? 0}</p>
        </div>
        <div className="stat-card success">
          <div className="flex items-center gap-2 mb-2">
            <TrendingUp className="w-4 h-4 text-emerald-400" />
            <span className="text-xs text-slate-400">Avg Confidence</span>
          </div>
          <p className="text-3xl font-bold text-white">
            {data ? `${(data.confidence_stats.avg * 100).toFixed(1)}%` : '—'}
          </p>
        </div>
      </div>

      {/* Charts Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-8">
        {/* Violation Type Distribution */}
        <div className="glass-card p-6">
          <h3 className="text-sm font-semibold text-white mb-4 flex items-center gap-2">
            <PieIcon className="w-4 h-4 text-violet-400" />
            Violation Type Distribution
          </h3>
          {violationChartData.length > 0 ? (
            <>
              <ResponsiveContainer width="100%" height={300}>
                <PieChart>
                  <Pie
                    data={violationChartData}
                    cx="50%" cy="50%"
                    innerRadius={60} outerRadius={110}
                    paddingAngle={3} dataKey="value"
                    label={({ name, percent }) => `${name} (${(percent * 100).toFixed(0)}%)`}
                    labelLine={{ stroke: '#475569' }}
                  >
                    {violationChartData.map((_, i) => (
                      <Cell key={i} fill={COLORS[i % COLORS.length]} />
                    ))}
                  </Pie>
                  <Tooltip />
                </PieChart>
              </ResponsiveContainer>
            </>
          ) : (
            <div className="flex items-center justify-center h-[300px] text-slate-500 text-sm">
              No data available
            </div>
          )}
        </div>

        {/* Radar Chart */}
        <div className="glass-card p-6">
          <h3 className="text-sm font-semibold text-white mb-4 flex items-center gap-2">
            <Activity className="w-4 h-4 text-cyan-400" />
            Violation Radar
          </h3>
          {radarData.length > 0 ? (
            <ResponsiveContainer width="100%" height={300}>
              <RadarChart data={radarData}>
                <PolarGrid stroke="#1e293b" />
                <PolarAngleAxis dataKey="subject" tick={{ fill: '#94a3b8', fontSize: 11 }} />
                <Radar
                  dataKey="value"
                  stroke="#8b5cf6"
                  fill="#8b5cf6"
                  fillOpacity={0.2}
                  strokeWidth={2}
                />
              </RadarChart>
            </ResponsiveContainer>
          ) : (
            <div className="flex items-center justify-center h-[300px] text-slate-500 text-sm">
              No data available
            </div>
          )}
        </div>

        {/* Vehicle Distribution */}
        <div className="glass-card p-6">
          <h3 className="text-sm font-semibold text-white mb-4">Vehicle Type Distribution</h3>
          <ResponsiveContainer width="100%" height={300}>
            <BarChart data={vehicleChartData}>
              <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
              <XAxis dataKey="name" stroke="#475569" fontSize={10} angle={-30} textAnchor="end" height={60} />
              <YAxis stroke="#475569" fontSize={11} />
              <Tooltip />
              <Bar dataKey="count" radius={[4, 4, 0, 0]}>
                {vehicleChartData.map((_, i) => (
                  <Cell key={i} fill={COLORS[i % COLORS.length]} />
                ))}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        </div>

        {/* Hourly Trend */}
        <div className="glass-card p-6">
          <h3 className="text-sm font-semibold text-white mb-4">Hourly Trend</h3>
          <ResponsiveContainer width="100%" height={300}>
            <AreaChart data={data?.hourly_trend || []}>
              <defs>
                <linearGradient id="areaGrad" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="5%" stopColor="#3b82f6" stopOpacity={0.3} />
                  <stop offset="95%" stopColor="#3b82f6" stopOpacity={0} />
                </linearGradient>
              </defs>
              <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
              <XAxis dataKey="hour" stroke="#475569" fontSize={11} tickFormatter={(h) => `${h}:00`} />
              <YAxis stroke="#475569" fontSize={11} />
              <Tooltip />
              <Area type="monotone" dataKey="count" stroke="#3b82f6" fill="url(#areaGrad)" strokeWidth={2} />
            </AreaChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Confidence Stats */}
      <div className="glass-card p-6">
        <h3 className="text-sm font-semibold text-white mb-4">Confidence Statistics</h3>
        <div className="grid grid-cols-3 gap-6">
          {[
            { label: 'Average', value: data?.confidence_stats.avg, color: '#3b82f6' },
            { label: 'Minimum', value: data?.confidence_stats.min, color: '#f59e0b' },
            { label: 'Maximum', value: data?.confidence_stats.max, color: '#10b981' },
          ].map((stat) => (
            <div key={stat.label} className="text-center">
              <p className="text-3xl font-bold" style={{ color: stat.color }}>
                {stat.value != null ? `${(stat.value * 100).toFixed(1)}%` : '—'}
              </p>
              <p className="text-xs text-slate-400 mt-1">{stat.label}</p>
              <div className="mt-2 h-1 bg-slate-800 rounded-full overflow-hidden">
                <div
                  className="h-full rounded-full"
                  style={{
                    width: `${(stat.value || 0) * 100}%`,
                    background: stat.color,
                  }}
                />
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
