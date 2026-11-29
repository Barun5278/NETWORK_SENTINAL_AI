import React, { useState, useEffect } from 'react';
import { 
  Search, 
  Bell, 
  Radio, 
  Terminal, 
  Server, 
  BookOpen, 
  Sun, 
  Moon, 
  Menu,
  ShieldCheck,
  ChevronRight
} from 'lucide-react';
import { api, HealthStatus } from '../../services/api';
import { useTheme } from '../../context/ThemeContext';
import { PageId } from '../../types';

interface TopbarProps {
  activePage: PageId;
  onSearch?: (query: string) => void;
  unreadAlertsCount: number;
  onOpenGuide?: () => void;
  onToggleMobileSidebar?: () => void;
}

export const Topbar: React.FC<TopbarProps> = ({ 
  activePage, 
  onSearch, 
  unreadAlertsCount, 
  onOpenGuide,
  onToggleMobileSidebar 
}) => {
  const [searchVal, setSearchVal] = useState('');
  const [showNotifications, setShowNotifications] = useState(false);
  const [health, setHealth] = useState<HealthStatus | null>(null);
  const [isBackendOnline, setIsBackendOnline] = useState<boolean>(false);
  const { theme, toggleTheme } = useTheme();

  useEffect(() => {
    let mounted = true;
    const checkBackend = async () => {
      try {
        const data = await api.getHealth();
        if (mounted) {
          setHealth(data);
          setIsBackendOnline(data.status === 'healthy');
        }
      } catch (err) {
        if (mounted) {
          setIsBackendOnline(false);
          setHealth(null);
        }
      }
    };

    checkBackend();
    const interval = setInterval(checkBackend, 15000);
    return () => {
      mounted = false;
      clearInterval(interval);
    };
  }, []);

  const handleSearch = (e: React.ChangeEvent<HTMLInputElement>) => {
    setSearchVal(e.target.value);
    if (onSearch) onSearch(e.target.value);
  };

  const getBreadcrumb = () => {
    switch (activePage) {
      case 'overview': return { section: 'Operations', page: 'Overview' };
      case 'network-monitor': return { section: 'Operations', page: 'Network Intelligence' };
      case 'threat-detection': return { section: 'Operations', page: 'Threat Detection' };
      case 'attack-analysis': return { section: 'Operations', page: 'Attack Analysis' };
      case 'forecast-center': return { section: 'Predictive Defense', page: 'Forecast Center' };
      case 'alert-center': return { section: 'Predictive Defense', page: 'Alert Management' };
      case 'model-performance': return { section: 'ML Lab', page: 'Model Intelligence' };
      case 'prediction-lab': return { section: 'ML Lab', page: 'Prediction Lab' };
      default: return { section: 'Operations', page: 'Overview' };
    }
  };

  const breadcrumb = getBreadcrumb();

  return (
    <header className="h-16 px-6 bg-[#0D111D] border-b border-[#1F263D] flex items-center justify-between shrink-0 z-20">
      {/* Left: Mobile Toggle & Breadcrumbs */}
      <div className="flex items-center gap-3">
        {onToggleMobileSidebar && (
          <button 
            onClick={onToggleMobileSidebar}
            className="md:hidden p-2 rounded-lg text-slate-400 hover:text-white hover:bg-[#161D31] transition-colors"
          >
            <Menu className="w-5 h-5" />
          </button>
        )}

        <div className="flex items-center gap-1.5 text-xs font-medium text-slate-400">
          <span className="font-semibold text-white">SentinelAI</span>
          <ChevronRight className="w-3.5 h-3.5 text-slate-500" />
          <span>{breadcrumb.section}</span>
          <ChevronRight className="w-3.5 h-3.5 text-slate-500" />
          <span className="text-primary font-semibold">{breadcrumb.page}</span>
        </div>
      </div>

      {/* Center: Search Bar */}
      <div className="hidden lg:flex items-center gap-3 flex-1 max-w-sm mx-6">
        <div className="relative w-full">
          <Search className="w-4 h-4 text-slate-500 absolute left-3 top-1/2 -translate-y-1/2" />
          <input
            type="text"
            value={searchVal}
            onChange={handleSearch}
            placeholder="Search flows, IP sockets, CVEs, or threats... (Ctrl + K)"
            className="w-full bg-[#111625] border border-[#1F263D] rounded-lg pl-9 pr-12 py-1.5 text-xs text-white placeholder-slate-500 focus:outline-none focus:border-primary focus:ring-1 focus:ring-primary transition-colors"
          />
          <kbd className="absolute right-2.5 top-1/2 -translate-y-1/2 text-[10px] font-mono text-slate-400 bg-[#161D31] px-1.5 py-0.5 rounded border border-[#1F263D]">
            ⌘K
          </kbd>
        </div>
      </div>

      {/* Right Action Bar */}
      <div className="flex items-center gap-3">
        {/* Live Backend Connection Indicator */}
        <div className={`hidden sm:flex items-center gap-2 px-2.5 py-1 rounded-md text-[11px] font-mono border ${
          isBackendOnline
            ? 'bg-success-light text-emerald-700 dark:bg-success/15 dark:text-success border-success/30'
            : 'bg-warning-light text-amber-700 dark:bg-warning/15 dark:text-warning border-warning/30'
        }`}>
          <Server className={`w-3.5 h-3.5 ${isBackendOnline ? 'text-emerald-500' : 'text-amber-500'}`} />
          <span>
            {isBackendOnline
              ? `API: ONLINE (${health?.active_champion.toUpperCase()})`
              : 'API: OFFLINE (STANDALONE)'}
          </span>
          <span className={`w-2 h-2 rounded-full ${isBackendOnline ? 'bg-emerald-500 animate-pulse' : 'bg-amber-500'}`} />
        </div>

        {/* Telemetry Status Badge */}
        <div className="hidden md:flex items-center gap-2 px-2.5 py-1 rounded-md bg-info-light text-cyan-800 dark:bg-info/15 dark:text-info border border-info/30 text-[11px] font-mono">
          <Radio className="w-3.5 h-3.5 text-info animate-pulse" />
          <span>INGESTION: ACTIVE</span>
        </div>

        {/* Platform Guide Tour Trigger */}
        {onOpenGuide && (
          <button
            onClick={onOpenGuide}
            className="hidden sm:flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-primary-light dark:bg-primary/20 text-primary dark:text-[#a59bfb] border border-primary/30 text-xs font-semibold hover:bg-primary hover:text-white transition-all shadow-sm"
            title="Open SentinelAI Interactive Architecture Guide"
          >
            <BookOpen className="w-3.5 h-3.5" />
            <span>Guide</span>
          </button>
        )}

        {/* Theme Switcher Toggle */}
        <button
          onClick={toggleTheme}
          className="p-2 rounded-lg text-slate-500 hover:text-slate-800 dark:text-slate-400 dark:hover:text-white hover:bg-slate-100 dark:hover:bg-slate-800 transition-colors"
          title={`Switch to ${theme === 'light' ? 'Dark' : 'Light'} Mode`}
        >
          {theme === 'light' ? (
            <Moon className="w-4 h-4 text-slate-600 hover:text-primary transition-colors" />
          ) : (
            <Sun className="w-4 h-4 text-amber-400 transition-colors" />
          )}
        </button>

        {/* Notification Bell */}
        <div className="relative">
          <button
            onClick={() => setShowNotifications(!showNotifications)}
            className="p-2 rounded-lg text-slate-500 hover:text-slate-800 dark:text-slate-400 dark:hover:text-white hover:bg-slate-100 dark:hover:bg-slate-800 relative transition-colors"
            title="Recent Alert Notifications"
          >
            <Bell className="w-4 h-4" />
            {unreadAlertsCount > 0 && (
              <span className="absolute top-1.5 right-1.5 w-2 h-2 rounded-full bg-danger animate-ping" />
            )}
            {unreadAlertsCount > 0 && (
              <span className="absolute top-1.5 right-1.5 w-2 h-2 rounded-full bg-danger" />
            )}
          </button>

          {/* Quick Notification Dropdown */}
          {showNotifications && (
            <div className="absolute right-0 mt-2 w-80 materio-card p-3 space-y-2 z-50 bg-[#111625] border border-[#1F263D] animate-in fade-in zoom-in-95 shadow-dropdown">
              <div className="flex items-center justify-between pb-2 border-b border-[#1F263D]">
                <span className="text-xs font-semibold text-white">High-Priority Threat Alerts</span>
                <span className="text-[10px] font-mono text-primary font-medium">Live Feed</span>
              </div>
              <div className="space-y-1.5 text-xs">
                <div className="p-2.5 rounded-lg bg-critical/10 border border-critical/30 text-white">
                  <div className="font-semibold text-critical">DoS Hulk Flood Detected</div>
                  <div className="text-[10px] text-slate-400">192.168.10.50 → Port 80 (99.8% Conf)</div>
                </div>
                <div className="p-2.5 rounded-lg bg-warning/10 border border-warning/30 text-white">
                  <div className="font-semibold text-amber-400">SSH-Patator Brute Force</div>
                  <div className="text-[10px] text-slate-400">172.16.0.12 → Port 22 (84.2% Risk)</div>
                </div>
              </div>
            </div>
          )}
        </div>

        {/* Profile Avatar */}
        <div className="flex items-center gap-2 pl-2 border-l border-[#1F263D]">
          <div className="w-8 h-8 rounded-full bg-gradient-to-tr from-primary to-[#9e95f5] text-white flex items-center justify-center font-bold text-xs shadow-primary-glow">
            SA
          </div>
          <div className="hidden xl:block text-left">
            <div className="text-xs font-semibold text-white leading-tight">Lead Analyst</div>
            <div className="text-[10px] text-slate-400 font-mono">SOC Level-3</div>
          </div>
        </div>
      </div>
    </header>
  );
};
