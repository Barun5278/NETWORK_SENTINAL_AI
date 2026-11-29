import React from 'react';
import { LucideIcon } from 'lucide-react';

interface MetricCardProps {
  title: string;
  value: string | number;
  subtitle?: string;
  icon: LucideIcon;
  trend?: {
    value: string;
    isPositive: boolean;
  };
  accentColor?: 'violet' | 'cyan' | 'red' | 'emerald' | 'amber' | 'purple';
  isRealData?: boolean;
}

export const MetricCard: React.FC<MetricCardProps> = ({
  title,
  value,
  subtitle,
  icon: Icon,
  trend,
  accentColor = 'violet',
  isRealData = true
}) => {
  const getAvatarStyles = () => {
    switch (accentColor) {
      case 'red':
        return 'bg-critical/15 text-critical border border-critical/30';
      case 'emerald':
        return 'bg-success/15 text-success border border-success/30';
      case 'amber':
        return 'bg-warning/15 text-warning border border-warning/30';
      case 'cyan':
        return 'bg-cyan/15 text-cyan border border-cyan/30';
      case 'purple':
      case 'violet':
      default:
        return 'bg-primary/20 text-[#a59bfb] border border-primary/30';
    }
  };

  return (
    <div className="materio-card p-5 group hover:-translate-y-0.5 hover:shadow-card-hover transition-all duration-200 relative overflow-hidden bg-[#111625] border border-[#1F263D] rounded-card">
      <div className="flex items-start justify-between">
        <div className="space-y-1">
          <div className="flex items-center gap-2">
            <span className="text-xs font-semibold text-slate-400 tracking-normal">
              {title}
            </span>
            {isRealData ? (
              <span className="text-[10px] bg-[#161D31] text-slate-300 border border-[#1F263D] px-1.5 py-0.2 rounded font-mono font-medium">
                BENCHMARK
              </span>
            ) : (
              <span className="text-[10px] bg-amber-950/50 text-amber-400 border border-amber-700/50 px-1.5 py-0.2 rounded font-mono font-medium">
                SIMULATION
              </span>
            )}
          </div>
          <div className="text-2xl font-bold tracking-tight text-white font-sans mt-1 tabular-nums">
            {value}
          </div>
          {subtitle && (
            <p className="text-xs text-slate-400 pt-0.5">
              {subtitle}
            </p>
          )}
        </div>
        
        {/* Soft-tinted avatar container */}
        <div className={`w-11 h-11 rounded-xl flex items-center justify-center shrink-0 ${getAvatarStyles()} transition-transform duration-200 group-hover:scale-105 shadow-sm`}>
          <Icon className="w-5 h-5" />
        </div>
      </div>

      {trend && (
        <div className="mt-4 pt-3 border-t border-[#1F263D] flex items-center text-xs">
          <span className={`font-semibold mr-1.5 ${trend.isPositive ? 'text-success' : 'text-danger'}`}>
            {trend.value}
          </span>
          <span className="text-slate-400">vs historical baseline</span>
        </div>
      )}
    </div>
  );
};
