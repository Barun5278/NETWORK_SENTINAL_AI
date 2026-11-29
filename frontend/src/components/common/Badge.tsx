import React from 'react';
import { SeverityLevel } from '../../types';

interface BadgeProps {
  label: string;
  variant?: SeverityLevel | 'info' | 'success' | 'demo' | 'neutral' | 'primary' | 'warning';
  size?: 'sm' | 'md';
  dot?: boolean;
}

export const Badge: React.FC<BadgeProps> = ({ label, variant = 'neutral', size = 'sm', dot }) => {
  const getStyles = () => {
    switch (variant) {
      case 'CRITICAL':
        return 'bg-critical/20 text-critical border-critical/40';
      case 'HIGH':
        return 'bg-warning/20 text-amber-400 border-warning/40';
      case 'MEDIUM':
      case 'warning':
        return 'bg-warning/15 text-amber-300 border-warning/30';
      case 'LOW':
        return 'bg-cyan/15 text-cyan border-cyan/30';
      case 'success':
        return 'bg-success/15 text-emerald-400 border-success/30';
      case 'demo':
      case 'primary':
        return 'bg-primary/20 text-[#a59bfb] border-primary/40';
      case 'info':
        return 'bg-cyan/15 text-cyan border-cyan/30';
      default:
        return 'bg-[#161D31] text-slate-300 border-[#1F263D]';
    }
  };

  const sizeClass = size === 'sm' ? 'px-2 py-0.5 text-[11px]' : 'px-2.5 py-1 text-xs';

  return (
    <span className={`inline-flex items-center font-medium rounded-md border ${sizeClass} ${getStyles()} transition-colors`}>
      {dot && <span className="w-1.5 h-1.5 rounded-full bg-current mr-1.5 opacity-80" />}
      {variant === 'demo' && !dot && <span className="w-1.5 h-1.5 rounded-full bg-primary animate-pulse mr-1.5" />}
      {label}
    </span>
  );
};
