import React, { useState } from 'react';
import { 
  ShieldAlert, 
  AlertTriangle, 
  Filter, 
  CheckCircle2, 
  Search, 
  ShieldCheck, 
  Lock, 
  Radio, 
  ExternalLink,
  Shield,
  Crosshair
} from 'lucide-react';
import { MOCK_ALERTS } from '../data/mockData';
import { AlertItem } from '../types';
import { Badge } from '../components/common/Badge';
import { useToast } from '../components/common/Toast';

export const ThreatDetectionPage: React.FC = () => {
  const { showToast } = useToast();
  const [alerts, setAlerts] = useState<AlertItem[]>(MOCK_ALERTS);
  const [severityFilter, setSeverityFilter] = useState<string>('ALL');
  const [searchQuery, setSearchQuery] = useState('');
  const [isolatedHosts, setIsIsolatedHosts] = useState<Set<string>>(new Set());

  const handleIsolateHost = (ip: string) => {
    setIsIsolatedHosts(prev => {
      const next = new Set(prev);
      if (next.has(ip)) {
        next.delete(ip);
        showToast('Host Released', `Host ${ip} removed from quarantine isolation.`, 'info');
      } else {
        next.add(ip);
        showToast('Host Quarantined', `Quarantine firewall rule applied to ${ip}.`, 'warning');
      }
      return next;
    });
  };

  const handleDismiss = (id: string) => {
    setAlerts(prev => prev.map(a => a.id === id ? { ...a, status: 'DISMISSED' } : a));
    showToast('Incident Dismissed', `Incident ${id} marked as dismissed.`, 'info');
  };

  const filteredAlerts = alerts.filter(alert => {
    const matchSev = severityFilter === 'ALL' || alert.severity === severityFilter;
    const matchQuery = alert.threatType.toLowerCase().includes(searchQuery.toLowerCase()) ||
                       alert.sourceIp.includes(searchQuery) ||
                       alert.id.toLowerCase().includes(searchQuery.toLowerCase()) ||
                       alert.mitreTactic.toLowerCase().includes(searchQuery.toLowerCase());
    return matchSev && matchQuery;
  });

  return (
    <div className="space-y-6 animate-in fade-in duration-200">
      {/* Header & Controls Toolbar */}
      <div className="p-5 flex flex-col md:flex-row md:items-center justify-between gap-4 bg-[#111625] border border-[#1F263D] rounded-xl shadow-lg">
        <div>
          <div className="flex items-center gap-2.5">
            <h1 className="text-xl font-bold tracking-tight text-white">
              Threat detection triage
            </h1>
            <span className="w-2 h-2 rounded-full bg-critical animate-ping" />
            <Badge label="IN-LINE SUPERVISED CLASSIFIER" variant="info" size="sm" />
          </div>
          <p className="text-xs text-slate-400 mt-1">
            Real-time flow-level attack classifications, confidence estimations, and MITRE ATT&CK tactic mappings.
          </p>
        </div>

        {/* Filter Toolbar */}
        <div className="flex items-center gap-3 flex-wrap">
          <div className="relative">
            <Search className="w-3.5 h-3.5 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2" />
            <input
              type="text"
              placeholder="Search threat, IP, or tactic..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              className="bg-[#0D111D] border border-[#1F263D] rounded-lg pl-8 pr-3 py-1.5 text-xs text-white focus:outline-none focus:border-primary transition-colors w-48"
            />
          </div>

          <div className="flex items-center gap-1 bg-[#0D111D] p-1 rounded-lg border border-[#1F263D] text-xs">
            {['ALL', 'CRITICAL', 'HIGH', 'MEDIUM', 'LOW'].map(sev => (
              <button
                key={sev}
                onClick={() => setSeverityFilter(sev)}
                className={`px-2.5 py-1 rounded-md font-semibold text-xs transition-all ${
                  severityFilter === sev
                    ? 'bg-primary text-white shadow-sm'
                    : 'text-slate-400 hover:text-white'
                }`}
              >
                {sev}
              </button>
            ))}
          </div>
        </div>
      </div>

      {/* Severity Summary Stat Chips */}
      <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
        <div className="p-4 flex items-center justify-between bg-[#111625] border border-critical/40 rounded-xl hover:-translate-y-0.5 hover:shadow-lg transition-all duration-200">
          <div>
            <div className="text-xs uppercase font-semibold text-critical">Critical Incidents</div>
            <div className="text-2xl font-bold font-mono text-critical mt-1">2</div>
            <div className="text-[11px] text-slate-400">Immediate action required</div>
          </div>
          <div className="w-10 h-10 rounded-xl bg-critical/20 text-critical flex items-center justify-center">
            <ShieldAlert className="w-5 h-5" />
          </div>
        </div>

        <div className="p-4 flex items-center justify-between bg-[#111625] border border-amber-500/30 rounded-xl hover:-translate-y-0.5 hover:shadow-lg transition-all duration-200">
          <div>
            <div className="text-xs uppercase font-semibold text-amber-400">High Risk</div>
            <div className="text-2xl font-bold font-mono text-amber-400 mt-1">2</div>
            <div className="text-[11px] text-slate-400">Active brute-force probes</div>
          </div>
          <div className="w-10 h-10 rounded-xl bg-amber-500/20 text-amber-400 flex items-center justify-center">
            <AlertTriangle className="w-5 h-5" />
          </div>
        </div>

        <div className="p-4 flex items-center justify-between bg-[#111625] border border-[#1F263D] rounded-xl hover:-translate-y-0.5 hover:shadow-lg transition-all duration-200">
          <div>
            <div className="text-xs uppercase font-semibold text-slate-300">Medium Risk</div>
            <div className="text-2xl font-bold font-mono text-white mt-1">1</div>
            <div className="text-[11px] text-slate-400">Port scanning sweeps</div>
          </div>
          <div className="w-10 h-10 rounded-xl bg-[#0D111D] text-slate-300 flex items-center justify-center">
            <Crosshair className="w-5 h-5" />
          </div>
        </div>

        <div className="p-4 flex items-center justify-between bg-[#111625] border border-[#1F263D] rounded-xl hover:-translate-y-0.5 hover:shadow-lg transition-all duration-200">
          <div>
            <div className="text-xs uppercase font-semibold text-emerald-400">Quarantined Hosts</div>
            <div className="text-2xl font-bold font-mono text-[#a59bfb] mt-1">{isolatedHosts.size}</div>
            <div className="text-[11px] text-slate-400">Network containment active</div>
          </div>
          <div className="w-10 h-10 rounded-xl bg-primary/20 text-[#a59bfb] flex items-center justify-center">
            <Lock className="w-5 h-5" />
          </div>
        </div>
      </div>

      {/* Alert Incident Feed List */}
      <div className="grid grid-cols-1 gap-4">
        {filteredAlerts.length === 0 ? (
          <div className="p-12 text-center space-y-2 bg-[#111625] border border-[#1F263D] rounded-xl">
            <ShieldCheck className="w-8 h-8 text-emerald-400 mx-auto" />
            <div className="text-sm font-semibold text-white">No matching incidents found</div>
            <p className="text-xs text-slate-400">All alerts match filtering criteria or have been triaged.</p>
          </div>
        ) : (
          filteredAlerts.map(alert => {
            const isIsolated = isolatedHosts.has(alert.sourceIp);

            return (
              <div
                key={alert.id}
                className={`p-5 space-y-4 transition-all duration-200 bg-[#111625] border border-[#1F263D] rounded-xl shadow-lg ${
                  isIsolated ? 'border-amber-400 bg-amber-950/20' : ''
                }`}
              >
                {/* Alert Top Line */}
                <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 border-b border-[#1F263D] pb-3">
                  <div className="flex items-center gap-3 flex-wrap">
                    <Badge label={alert.severity} variant={alert.severity} size="md" />
                    <span className="font-mono text-xs text-[#a59bfb] font-bold">{alert.id}</span>
                    <span className="font-bold text-white text-sm">{alert.threatType}</span>
                    {isIsolated && (
                      <span className="inline-flex items-center gap-1 text-[11px] font-mono font-bold text-amber-300 bg-amber-950/80 border border-amber-600 px-2 py-0.5 rounded">
                        <Lock className="w-3 h-3 text-amber-400" />
                        HOST ISOLATED
                      </span>
                    )}
                  </div>
                  <div className="text-xs text-slate-400 font-mono">{alert.timestamp}</div>
                </div>

                {/* Key Vector Parameters */}
                <div className="grid grid-cols-2 sm:grid-cols-4 gap-3.5 text-xs font-mono">
                  <div className="p-3 rounded-xl bg-[#0D111D] border border-[#1F263D]">
                    <span className="text-slate-400 uppercase tracking-wider block text-[10px] font-sans font-semibold">Source Vector</span>
                    <span className="text-critical font-semibold text-sm">{alert.sourceIp}</span>
                  </div>
                  <div className="p-3 rounded-xl bg-[#0D111D] border border-[#1F263D]">
                    <span className="text-slate-400 uppercase tracking-wider block text-[10px] font-sans font-semibold">Target Socket</span>
                    <span className="text-white font-semibold text-sm">{alert.destinationIp}:{alert.destinationPort}</span>
                  </div>
                  <div className="p-3 rounded-xl bg-[#0D111D] border border-[#1F263D]">
                    <span className="text-slate-400 uppercase tracking-wider block text-[10px] font-sans font-semibold">Classification Confidence</span>
                    <span className="text-emerald-400 font-bold text-sm">{(alert.confidence * 100).toFixed(1)}%</span>
                  </div>
                  <div className="p-3 rounded-xl bg-[#0D111D] border border-[#1F263D]">
                    <span className="text-slate-400 uppercase tracking-wider block text-[10px] font-sans font-semibold">MITRE ATT&CK Tactic</span>
                    <span className="text-[#a59bfb] font-semibold text-xs truncate block">{alert.mitreTactic}</span>
                  </div>
                </div>

                {/* Bottom Actions Bar */}
                <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 pt-2 border-t border-[#1F263D] text-xs">
                  <div className="flex items-center gap-2">
                    <span className="text-slate-400">Risk Severity Score:</span>
                    <span className="font-mono font-bold text-critical text-sm">{alert.riskScore} / 100</span>
                  </div>

                  <div className="flex items-center gap-2">
                    <button
                      onClick={() => handleIsolateHost(alert.sourceIp)}
                      className={`px-3 py-1.5 rounded-lg text-xs font-semibold transition-all ${
                        isIsolated
                          ? 'bg-amber-950/60 text-amber-300 border border-amber-600 hover:bg-amber-900/60'
                          : 'bg-critical/20 text-critical border border-critical/40 hover:bg-critical hover:text-white'
                      }`}
                    >
                      {isIsolated ? 'Release Quarantine' : 'Quarantine Host'}
                    </button>
                    {alert.status !== 'DISMISSED' && (
                      <button
                        onClick={() => handleDismiss(alert.id)}
                        className="px-3 py-1.5 rounded-lg border border-[#1F263D] text-slate-300 hover:bg-[#161D31] text-xs font-semibold transition-colors"
                      >
                        Dismiss
                      </button>
                    )}
                  </div>
                </div>
              </div>
            );
          })
        )}
      </div>
    </div>
  );
};
