import { NavLink } from 'react-router-dom';
import {
  LayoutDashboard, Upload, MonitorPlay, AlertTriangle,
  FileSearch, BarChart3, Server, Cpu, Eye
} from 'lucide-react';

const navItems = [
  { to: '/', icon: LayoutDashboard, label: 'Dashboard' },
  { to: '/upload', icon: Upload, label: 'Upload & Analyze' },
  { to: '/live', icon: MonitorPlay, label: 'Live Monitoring' },
  { to: '/violations', icon: AlertTriangle, label: 'Violations' },
  { to: '/evidence', icon: FileSearch, label: 'Evidence Viewer' },
  { to: '/analytics', icon: BarChart3, label: 'Analytics' },
  { to: '/system', icon: Server, label: 'System Status' },
  { to: '/models', icon: Cpu, label: 'Model Health' },
];

export default function Sidebar() {
  return (
    <aside className="w-64 min-h-screen flex flex-col border-r border-slate-800/50 bg-slate-950/80 backdrop-blur-xl">
      {/* Logo */}
      <div className="px-5 py-6 flex items-center gap-3 border-b border-slate-800/50">
        <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-blue-500 to-violet-600 flex items-center justify-center shadow-lg shadow-blue-500/20">
          <Eye className="w-5 h-5 text-white" />
        </div>
        <div>
          <h1 className="text-sm font-bold tracking-tight text-white">TrafficVision</h1>
          <p className="text-[10px] font-medium text-blue-400 tracking-wider uppercase">AI Platform</p>
        </div>
      </div>

      {/* Navigation */}
      <nav className="flex-1 px-3 py-4 space-y-1">
        {navItems.map((item) => (
          <NavLink
            key={item.to}
            to={item.to}
            end={item.to === '/'}
            className={({ isActive }) =>
              `sidebar-link ${isActive ? 'active' : ''}`
            }
          >
            <item.icon className="w-4 h-4" />
            <span>{item.label}</span>
          </NavLink>
        ))}
      </nav>

      {/* Footer */}
      <div className="px-5 py-4 border-t border-slate-800/50">
        <div className="flex items-center gap-2">
          <div className="w-2 h-2 rounded-full bg-emerald-400 animate-pulse" />
          <span className="text-xs text-slate-500">System Online</span>
        </div>
        <p className="text-[10px] text-slate-600 mt-1">v1.0.0 • Hackathon Build</p>
      </div>
    </aside>
  );
}
