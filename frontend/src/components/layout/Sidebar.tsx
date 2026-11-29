import React, { useState } from 'react';
import { 
  LayoutDashboard, 
  Activity, 
  ShieldAlert, 
  Flame, 
  LineChart, 
  BellRing, 
  Gauge, 
  FlaskConical,
  ShieldCheck,
  BookOpen,
  ChevronLeft,
  ChevronRight,
  Radio,
  Server
} from 'lucide-react';
import { PageId } from '../../types';

interface SidebarProps {
  activePage: PageId;
  onSelectPage: (page: PageId) => void;
  threatCount: number;
  onOpenGuide?: () => void;
  collapsed?: boolean;
  onToggleCollapse?: () => void;
}

export const Sidebar: React.FC<SidebarProps> = ({ 
  activePage, 
  onSelectPage, 
  threatCount, 
  onOpenGuide,
  collapsed = false,
  onToggleCollapse
}) => {
  const navSections = [
    {
      title: 'INTELLIGENCE OPERATIONS',
      items: [
        { id: 'overview' as PageId, label: 'Overview', icon: LayoutDashboard },
        { id: 'network-monitor' as PageId, label: 'Network Intelligence', icon: Activity },
        { id: 'threat-detection' as PageId, label: 'Threat Detection', icon: ShieldAlert, badge: threatCount > 0 ? `${threatCount}` : undefined, badgeColor: 'bg-danger text-white' },
        { id: 'attack-analysis' as PageId, label: 'Attack Analysis', icon: Flame },
      ]
    },
    {
      title: 'PREDICTIVE DEFENSE',
      items: [
        { id: 'forecast-center' as PageId, label: 'Forecast Center', icon: LineChart, badge: 'TESTBED', badgeColor: 'bg-primary/20 text-[#a59bfb] border border-primary/30' },
        { id: 'alert-center' as PageId, label: 'Alert Management', icon: BellRing, badge: '6', badgeColor: 'bg-warning text-white' },
      ]
    },
    {
      title: 'ML LAB & ARTIFACTS',
      items: [
        { id: 'model-performance' as PageId, label: 'Model Intelligence', icon: Gauge, badge: 'REAL', badgeColor: 'bg-info/20 text-info border border-info/30' },
        { id: 'prediction-lab' as PageId, label: 'Prediction Lab', icon: FlaskConical },
      ]
    }
  ];

  return (
    <aside 
      className={`h-screen bg-[#0D111D] text-slate-200 border-r border-[#1F263D] flex flex-col shrink-0 select-none transition-all duration-300 z-30 ${
        collapsed ? 'w-20' : 'w-64'
      }`}
    >
      {/* Brand Header */}
      <div className="h-16 flex items-center justify-between px-4 border-b border-[#1F263D]">
        <div className="flex items-center gap-3 overflow-hidden cursor-pointer" onClick={() => onSelectPage('overview')}>
          <div className="w-9 h-9 rounded-xl bg-gradient-to-tr from-primary to-[#9e95f5] flex items-center justify-center shadow-primary-glow shrink-0">
            <ShieldCheck className="w-5 h-5 text-white" />
          </div>
          {!collapsed && (
            <div className="animate-in fade-in duration-200">
              <div className="font-bold tracking-tight text-base text-white flex items-center gap-1.5">
                SENTINEL<span className="text-primary font-black">AI</span>
              </div>
              <div className="text-[10px] text-slate-400 font-mono tracking-wider uppercase">Enterprise SOC</div>
            </div>
          )}
        </div>

        {onToggleCollapse && (
          <button 
            onClick={onToggleCollapse}
            className="p-1 rounded-lg text-slate-400 hover:text-white hover:bg-white/10 transition-colors"
            title={collapsed ? "Expand Sidebar" : "Collapse Sidebar"}
          >
            {collapsed ? <ChevronRight className="w-4 h-4" /> : <ChevronLeft className="w-4 h-4" />}
          </button>
        )}
      </div>

      {/* Navigation Groups */}
      <nav className="p-3 space-y-6 flex-1 overflow-y-auto overflow-x-hidden">
        {navSections.map((section, sIdx) => (
          <div key={sIdx} className="space-y-1">
            {!collapsed ? (
              <div className="px-3 py-1 text-[10px] font-bold tracking-wider text-slate-400/80 uppercase font-sans">
                {section.title}
              </div>
            ) : (
              <div className="h-2 border-b border-[#3a3f5c]/50 my-1" />
            )}

            {section.items.map((item) => {
              const Icon = item.icon;
              const isActive = activePage === item.id;
              return (
                <button
                  key={item.id}
                  onClick={() => onSelectPage(item.id)}
                  title={collapsed ? item.label : undefined}
                  className={`w-full flex items-center ${collapsed ? 'justify-center px-2 py-2.5' : 'justify-between px-3.5 py-2.5'} rounded-lg text-xs font-medium transition-all duration-150 ${
                    isActive
                      ? 'bg-primary text-white shadow-primary-glow font-semibold'
                      : 'text-slate-300 hover:text-white hover:bg-white/5'
                  }`}
                >
                  <div className="flex items-center gap-3">
                    <Icon className={`w-4 h-4 shrink-0 ${isActive ? 'text-white' : 'text-slate-400'}`} />
                    {!collapsed && <span className="truncate">{item.label}</span>}
                  </div>
                  {!collapsed && item.badge && (
                    <span className={`text-[10px] font-mono px-2 py-0.5 rounded-md font-semibold ${item.badgeColor || 'bg-slate-700 text-white'}`}>
                      {item.badge}
                    </span>
                  )}
                </button>
              );
            })}
          </div>
        ))}
      </nav>

      {/* Sidebar Footer */}
      <div className="p-3 border-t border-[#1F263D] space-y-2">
        {/* Platform Guide Link */}
        {onOpenGuide && !collapsed && (
          <button
            onClick={onOpenGuide}
            className="w-full flex items-center gap-2 px-3 py-2 rounded-lg bg-white/5 hover:bg-white/10 text-slate-300 hover:text-white text-xs font-medium transition-all group"
          >
            <BookOpen className="w-4 h-4 text-primary group-hover:scale-110 transition-transform" />
            <div className="text-left flex-1">
              <div className="font-semibold leading-tight">Platform Guide</div>
              <div className="text-[10px] text-slate-400">Architecture & Flows</div>
            </div>
          </button>
        )}

        {/* Engine Status */}
        {!collapsed ? (
          <div className="p-3 rounded-lg bg-[#111625] border border-[#1F263D] text-[11px] text-slate-400 space-y-1">
            <div className="flex items-center justify-between">
              <span className="text-[10px] uppercase font-bold tracking-wider text-slate-400">Engine Status</span>
              <span className="text-emerald-400 font-mono flex items-center gap-1 text-[10px]">
                <span className="w-1.5 h-1.5 rounded-full bg-emerald-400 animate-pulse" />
                ONLINE
              </span>
            </div>
            <div className="font-mono text-slate-300 text-[10px] truncate">
              XGBoost + LSTM World Model
            </div>
          </div>
        ) : (
          <div className="flex justify-center p-2" title="Engine Status: Online">
            <span className="w-2.5 h-2.5 rounded-full bg-emerald-400 animate-pulse" />
          </div>
        )}
      </div>
    </aside>
  );
};
