import React, { useState } from 'react';
import { 
  BellRing, 
  ShieldAlert, 
  CheckCircle, 
  Clock, 
  Search, 
  Filter, 
  Sparkles, 
  ShieldCheck, 
  AlertTriangle,
  ArrowRight,
  X,
  Shield,
  Layers
} from 'lucide-react';
import { MOCK_ALERTS } from '../data/mockData';
import { AlertItem, SeverityLevel } from '../types';
import { Badge } from '../components/common/Badge';
import { useToast } from '../components/common/Toast';

interface ExtendedAlertItem extends AlertItem {
  isPredictive?: boolean;
  leadTimeSeconds?: number;
  advisory?: string;
}

export const AlertCenterPage: React.FC = () => {
  const { showToast } = useToast();
  
  const initialAlerts: ExtendedAlertItem[] = [
    {
      id: 'PRED-891',
      timestamp: '2026-11-20 20:44:30',
      sourceIp: '192.168.10.50',
      destinationIp: '192.168.10.1',
      destinationPort: 80,
      threatType: 'Prospective Volumetric Flooding (DoS LOIC)',
      severity: 'CRITICAL',
      confidence: 0.985,
      riskScore: 98,
      status: 'NEW',
      mitreTactic: 'T1498.001 (Direct Network Flood)',
      isPredictive: true,
      leadTimeSeconds: 30,
      advisory: 'Preemptively engage edge BGP rate-limiting; configure TCP SYN cookies on web ingress.'
    },
    ...MOCK_ALERTS.map(a => ({
      ...a,
      isPredictive: false,
      advisory: a.threatType.includes('Patator')
        ? 'Blackhole source IP in host firewall and check authentication logs for failed login bursts.'
        : a.threatType.includes('PortScan')
        ? 'Deploy iptables temporary DROP rule on scanning source host.'
        : 'Inspect flow payload and enforce ingress rate limit.'
    }))
  ];

  const [alerts, setAlerts] = useState<ExtendedAlertItem[]>(initialAlerts);
  const [selectedSeverity, setSelectedSeverity] = useState<string>('ALL');
  const [categoryFilter, setCategoryFilter] = useState<'ALL' | 'PREDICTIVE' | 'DETECTION'>('ALL');
  const [searchQuery, setSearchQuery] = useState('');
  const [activeAlertDetail, setActiveAlertDetail] = useState<ExtendedAlertItem | null>(null);

  const handleStatusChange = (id: string, newStatus: AlertItem['status']) => {
    setAlerts(prev => prev.map(a => a.id === id ? { ...a, status: newStatus } : a));
    showToast(
      `Incident ${newStatus}`,
      `Incident ${id} updated to ${newStatus}.`,
      newStatus === 'MITIGATED' ? 'success' : 'info'
    );
  };

  const filtered = alerts.filter(a => {
    const matchSev = selectedSeverity === 'ALL' || a.severity === selectedSeverity;
    const matchCat = categoryFilter === 'ALL' || 
                     (categoryFilter === 'PREDICTIVE' && a.isPredictive) ||
                     (categoryFilter === 'DETECTION' && !a.isPredictive);
    const matchQuery = a.threatType.toLowerCase().includes(searchQuery.toLowerCase()) ||
                       a.id.toLowerCase().includes(searchQuery.toLowerCase()) ||
                       a.sourceIp.includes(searchQuery);
    return matchSev && matchCat && matchQuery;
  });

  return (
    <div className="space-y-6 animate-in fade-in duration-200">
      {/* Header & Controls Toolbar */}
      <div className="p-5 flex flex-col md:flex-row md:items-center justify-between gap-4 bg-[#111625] border border-[#1F263D] rounded-xl shadow-lg">
        <div>
          <div className="flex items-center gap-2.5">
            <h1 className="text-xl font-bold tracking-tight text-white">
              SOC incident & alert management
            </h1>
            <Badge 
              label={`${alerts.filter(a => a.status === 'NEW').length} ACTIVE`} 
              variant="CRITICAL" 
              size="sm" 
            />
          </div>
          <p className="text-xs text-slate-400 mt-1">
            Prioritized alert triage queue separating static classification alerts from prospective predictive early warnings.
          </p>
        </div>

        {/* Toolbar */}
        <div className="flex items-center gap-3 flex-wrap">
          <div className="relative">
            <Search className="w-3.5 h-3.5 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2" />
            <input
              type="text"
              placeholder="Search alert ID, threat, or IP..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              className="bg-[#0D111D] border border-[#1F263D] rounded-lg pl-8 pr-3 py-1.5 text-xs text-white focus:outline-none focus:border-primary transition-colors w-48"
            />
          </div>

          {/* Category Toggle */}
          <div className="flex items-center gap-1 bg-[#0D111D] p-1 rounded-lg border border-[#1F263D] text-xs">
            {(['ALL', 'PREDICTIVE', 'DETECTION'] as const).map(cat => (
              <button
                key={cat}
                onClick={() => setCategoryFilter(cat)}
                className={`px-3 py-1 rounded-md text-xs font-semibold transition-all ${
                  categoryFilter === cat
                    ? 'bg-primary text-white shadow-sm'
                    : 'text-slate-400 hover:text-white'
                }`}
              >
                {cat}
              </button>
            ))}
          </div>

          {/* Severity Filter */}
          <div className="flex items-center gap-1 bg-[#0D111D] p-1 rounded-lg border border-[#1F263D] text-xs">
            {['ALL', 'CRITICAL', 'HIGH', 'MEDIUM'].map(s => (
              <button
                key={s}
                onClick={() => setSelectedSeverity(s)}
                className={`px-2.5 py-1 rounded-md text-xs font-semibold transition-all ${
                  selectedSeverity === s
                    ? 'bg-critical text-white shadow-sm'
                    : 'text-slate-400 hover:text-white'
                }`}
              >
                {s}
              </button>
            ))}
          </div>
        </div>
      </div>

      {/* Alerts Table */}
      <div className="overflow-hidden bg-[#111625] border border-[#1F263D] rounded-xl shadow-lg">
        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs font-mono">
            <thead className="bg-[#0D111D] text-slate-400 uppercase text-[11px] border-b border-[#1F263D]">
              <tr>
                <th className="py-3 px-4">Alert ID</th>
                <th className="py-3 px-4">Tier Type</th>
                <th className="py-3 px-4">Timestamp</th>
                <th className="py-3 px-4 font-sans">Threat Description</th>
                <th className="py-3 px-4">Severity</th>
                <th className="py-3 px-4">Source → Target</th>
                <th className="py-3 px-4">Risk</th>
                <th className="py-3 px-4">Status</th>
                <th className="py-3 px-4 text-right font-sans">Action</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-[#1F263D]">
              {filtered.map(alert => (
                <tr 
                  key={alert.id} 
                  onClick={() => setActiveAlertDetail(alert)}
                  className={`hover:bg-[#161D31] transition-colors cursor-pointer ${
                    alert.isPredictive ? 'bg-primary/10' : ''
                  }`}
                >
                  <td className="py-3 px-4 text-[#a59bfb] font-bold">{alert.id}</td>
                  <td className="py-3 px-4">
                    {alert.isPredictive ? (
                      <span className="inline-flex items-center gap-1 text-[10px] font-bold text-cyan bg-cyan/20 border border-cyan/40 px-2 py-0.5 rounded-md">
                        <Sparkles className="w-3 h-3 text-cyan" />
                        PREDICTIVE (+{alert.leadTimeSeconds}s)
                      </span>
                    ) : (
                      <span className="text-[10px] font-medium text-slate-300 bg-[#0D111D] px-2 py-0.5 rounded-md border border-[#1F263D]">
                        CLASSIFIED
                      </span>
                    )}
                  </td>
                  <td className="py-3 px-4 text-slate-400">{alert.timestamp}</td>
                  <td className="py-3 px-4 font-sans font-medium text-white">{alert.threatType}</td>
                  <td className="py-3 px-4"><Badge label={alert.severity} variant={alert.severity} size="sm" /></td>
                  <td className="py-3 px-4 text-slate-300">{alert.sourceIp} → :{alert.destinationPort}</td>
                  <td className="py-3 px-4 font-bold text-critical">{alert.riskScore}%</td>
                  <td className="py-3 px-4">
                    <Badge 
                      label={alert.status} 
                      variant={alert.status === 'MITIGATED' ? 'success' : alert.status === 'INVESTIGATING' ? 'warning' : 'neutral'} 
                      size="sm"
                    />
                  </td>
                  <td className="py-3 px-4 text-right" onClick={(e) => e.stopPropagation()}>
                    {alert.status === 'NEW' && (
                      <button
                        onClick={() => handleStatusChange(alert.id, 'INVESTIGATING')}
                        className="px-2.5 py-1 rounded-md bg-warning/20 text-amber-400 border border-warning/40 hover:bg-warning/30 text-xs font-sans font-semibold transition-colors mr-1.5"
                      >
                        Investigate
                      </button>
                    )}
                    {alert.status !== 'MITIGATED' ? (
                      <button
                        onClick={() => handleStatusChange(alert.id, 'MITIGATED')}
                        className="px-2.5 py-1 rounded-md bg-success/20 text-emerald-400 border border-success/40 hover:bg-success/30 text-xs font-sans font-semibold transition-colors"
                      >
                        Mitigate
                      </button>
                    ) : (
                      <span className="text-emerald-400 text-xs font-sans font-medium">Resolved</span>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Advisory Detail Drawer */}
      {activeAlertDetail && (
        <div className="p-5 space-y-4 bg-[#111625] border border-primary/40 rounded-xl shadow-xl animate-in fade-in slide-in-from-bottom-2">
          <div className="flex items-center justify-between border-b border-[#1F263D] pb-3">
            <div className="flex items-center gap-3">
              <span className="text-sm font-bold text-white flex items-center gap-2">
                Advisory Playbook for <code className="text-[#a59bfb] font-mono">{activeAlertDetail.id}</code>
              </span>
              <Badge label={activeAlertDetail.severity} variant={activeAlertDetail.severity} size="sm" />
            </div>
            <button 
              onClick={() => setActiveAlertDetail(null)}
              className="text-slate-400 hover:text-white transition-colors p-1"
            >
              <X className="w-4 h-4" />
            </button>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-xs font-sans">
            <div className="p-3.5 rounded-xl bg-[#0D111D] border border-[#1F263D] space-y-1">
              <div className="text-slate-400 uppercase text-[10px] font-mono font-bold">MITRE ATT&CK Classification</div>
              <div className="text-[#a59bfb] font-bold text-sm">{activeAlertDetail.mitreTactic}</div>
              <div className="text-slate-400 text-xs font-mono pt-1">
                Source IP: {activeAlertDetail.sourceIp} | Target Port: {activeAlertDetail.destinationPort}
              </div>
            </div>

            <div className="p-3.5 rounded-xl bg-[#0D111D] border border-[#1F263D] space-y-1">
              <div className="text-slate-400 uppercase text-[10px] font-mono font-bold">Automated Defensive Recommendation</div>
              <p className="text-emerald-400 font-medium leading-relaxed text-xs">
                {activeAlertDetail.advisory}
              </p>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
