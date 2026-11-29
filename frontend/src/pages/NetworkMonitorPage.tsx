import React, { useState } from 'react';
import { 
  Activity, 
  Filter, 
  Search, 
  ShieldAlert, 
  ShieldCheck, 
  RefreshCw, 
  X, 
  Info, 
  ExternalLink,
  SlidersHorizontal,
  Download
} from 'lucide-react';
import { MOCK_RECENT_FLOWS } from '../data/mockData';
import { NetworkFlowItem } from '../types';
import { Badge } from '../components/common/Badge';
import { useToast } from '../components/common/Toast';

export const NetworkMonitorPage: React.FC = () => {
  const { showToast } = useToast();
  const [flows, setFlows] = useState<NetworkFlowItem[]>(MOCK_RECENT_FLOWS);
  const [filterStatus, setFilterStatus] = useState<'ALL' | 'BENIGN' | 'ATTACK'>('ALL');
  const [filterProto, setFilterProto] = useState<'ALL' | 'TCP' | 'UDP'>('ALL');
  const [searchIp, setSearchIp] = useState('');
  const [selectedFlow, setSelectedFlow] = useState<NetworkFlowItem | null>(null);
  const [isRefreshing, setIsRefreshing] = useState(false);

  const handleRefresh = () => {
    setIsRefreshing(true);
    setTimeout(() => {
      setIsRefreshing(false);
      showToast('Telemetry Polled', 'Successfully polled recent flow telemetry records.', 'success');
    }, 600);
  };

  const handleExportCsv = () => {
    const headers = ['FlowID', 'Timestamp', 'SrcIP', 'DstIP', 'Port', 'Protocol', 'Packets', 'Bytes', 'Status', 'RiskScore'];
    const rows = filteredFlows.map(f => [
      f.id, f.timestamp, f.srcIp, f.dstIp, f.port, f.protocol, f.packetCount, f.byteCount, f.status, f.riskScore
    ]);
    const csvContent = 'data:text/csv;charset=utf-8,' + [headers.join(','), ...rows.map(r => r.join(','))].join('\n');
    const encodedUri = encodeURI(csvContent);
    const link = document.createElement('a');
    link.setAttribute('href', encodedUri);
    link.setAttribute('download', `network_flows_${Date.now()}.csv`);
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    showToast('Export Complete', 'Exported inspected network flows as CSV.', 'info');
  };

  const filteredFlows = flows.filter(flow => {
    const matchesStatus = filterStatus === 'ALL' || flow.status === filterStatus;
    const matchesProto = filterProto === 'ALL' || flow.protocol === filterProto;
    const matchesSearch = flow.srcIp.includes(searchIp) || flow.dstIp.includes(searchIp) || flow.port.toString().includes(searchIp);
    return matchesStatus && matchesProto && matchesSearch;
  });

  return (
    <div className="space-y-6 animate-in fade-in duration-200">
      {/* Header & Controls Toolbar */}
      <div className="p-5 flex flex-col md:flex-row md:items-center justify-between gap-4 bg-[#111625] border border-[#1F263D] rounded-xl shadow-lg">
        <div>
          <div className="flex items-center gap-2.5">
            <h1 className="text-xl font-bold tracking-tight text-white">
              Network flow intelligence
            </h1>
            <Badge label="ACTIVE TELEMETRY STREAM" variant="demo" size="sm" />
          </div>
          <p className="text-xs text-slate-400 mt-1">
            Real-time flow socket inspection, protocol distributions, packet byte velocities, and point-in-time classifications.
          </p>
        </div>

        {/* Filter Controls Toolbar */}
        <div className="flex items-center gap-3 flex-wrap">
          <div className="relative">
            <Search className="w-3.5 h-3.5 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2" />
            <input
              type="text"
              placeholder="Search IP, port, or ID..."
              value={searchIp}
              onChange={(e) => setSearchIp(e.target.value)}
              className="bg-[#0D111D] border border-[#1F263D] rounded-lg pl-8 pr-3 py-1.5 text-xs text-white focus:outline-none focus:border-primary transition-colors w-44"
            />
          </div>

          {/* Status Filter */}
          <div className="flex items-center gap-1 bg-[#0D111D] p-1 rounded-lg border border-[#1F263D] text-xs">
            {(['ALL', 'BENIGN', 'ATTACK'] as const).map(tab => (
              <button
                key={tab}
                onClick={() => setFilterStatus(tab)}
                className={`px-3 py-1 rounded-md text-xs font-semibold transition-all ${
                  filterStatus === tab
                    ? 'bg-primary text-white shadow-sm'
                    : 'text-slate-400 hover:text-white'
                }`}
              >
                {tab}
              </button>
            ))}
          </div>

          {/* Action Buttons */}
          <div className="flex items-center gap-2">
            <button
              onClick={handleRefresh}
              disabled={isRefreshing}
              className="p-2 rounded-lg border border-[#1F263D] text-slate-400 hover:text-white hover:border-primary/40 transition-colors"
              title="Refresh flow telemetry"
            >
              <RefreshCw className={`w-3.5 h-3.5 ${isRefreshing ? 'animate-spin text-primary' : ''}`} />
            </button>
            <button
              onClick={handleExportCsv}
              className="px-3 py-1.5 rounded-lg border border-[#1F263D] text-slate-300 hover:text-white hover:border-primary/40 transition-colors text-xs font-semibold flex items-center gap-1.5 shadow-sm"
            >
              <Download className="w-3.5 h-3.5 text-primary" />
              <span>Export CSV</span>
            </button>
          </div>
        </div>
      </div>

      {/* Protocol Summary Stats Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
        <div className="p-5 flex items-center justify-between bg-[#111625] border border-[#1F263D] rounded-xl hover:-translate-y-0.5 hover:shadow-lg transition-all duration-200">
          <div>
            <div className="text-xs text-slate-400 font-semibold">TCP Traffic Share</div>
            <div className="text-2xl font-bold text-white font-mono mt-1">84.2%</div>
            <div className="text-[11px] text-slate-500">HTTP, SSH, HTTPS, Patator tools</div>
          </div>
          <div className="w-11 h-11 rounded-xl bg-primary/20 text-[#a59bfb] flex items-center justify-center">
            <Activity className="w-5 h-5" />
          </div>
        </div>

        <div className="p-5 flex items-center justify-between bg-[#111625] border border-[#1F263D] rounded-xl hover:-translate-y-0.5 hover:shadow-lg transition-all duration-200">
          <div>
            <div className="text-xs text-slate-400 font-semibold">UDP Traffic Share</div>
            <div className="text-2xl font-bold text-white font-mono mt-1">15.6%</div>
            <div className="text-[11px] text-slate-500">DNS, NTP, Volumetric flood vectors</div>
          </div>
          <div className="w-11 h-11 rounded-xl bg-cyan/20 text-cyan flex items-center justify-center">
            <Activity className="w-5 h-5" />
          </div>
        </div>

        <div className="p-5 flex items-center justify-between bg-[#111625] border border-[#1F263D] rounded-xl hover:-translate-y-0.5 hover:shadow-lg transition-all duration-200">
          <div>
            <div className="text-xs text-slate-400 font-semibold">Observed Byte Rate</div>
            <div className="text-2xl font-bold text-emerald-400 font-mono mt-1">4.2 MB/s</div>
            <div className="text-[11px] text-slate-500">Normal operational baseline</div>
          </div>
          <div className="w-11 h-11 rounded-xl bg-success/20 text-emerald-400 flex items-center justify-center">
            <Activity className="w-5 h-5" />
          </div>
        </div>
      </div>

      {/* Flows Table */}
      <div className="overflow-hidden bg-[#111625] border border-[#1F263D] rounded-xl shadow-lg">
        <div className="p-4 border-b border-[#1F263D] flex items-center justify-between">
          <div className="flex items-center gap-2">
            <span className="text-sm font-bold text-white">Inspected flow telemetry records</span>
            <span className="text-xs text-slate-400 font-mono">({filteredFlows.length} active rows)</span>
          </div>
          <span className="text-[11px] text-slate-400 font-sans">
            Click any row to open packet inspection drawer
          </span>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead className="bg-[#0D111D] text-slate-400 font-mono uppercase text-[11px] border-b border-[#1F263D]">
              <tr>
                <th className="py-3 px-4">Flow ID</th>
                <th className="py-3 px-4">Timestamp</th>
                <th className="py-3 px-4">Source Socket</th>
                <th className="py-3 px-4">Destination Socket</th>
                <th className="py-3 px-4">Protocol</th>
                <th className="py-3 px-4">Packets / Bytes</th>
                <th className="py-3 px-4">Classification</th>
                <th className="py-3 px-4">Risk</th>
                <th className="py-3 px-4 text-right">Action</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-[#1F263D] font-mono">
              {filteredFlows.map(flow => (
                <tr 
                  key={flow.id} 
                  onClick={() => setSelectedFlow(flow)}
                  className={`hover:bg-[#161D31] transition-colors cursor-pointer ${selectedFlow?.id === flow.id ? 'bg-primary/20' : ''}`}
                >
                  <td className="py-3 px-4 font-semibold text-[#a59bfb]">{flow.id}</td>
                  <td className="py-3 px-4 text-slate-400">{flow.timestamp}</td>
                  <td className="py-3 px-4 text-white font-medium">{flow.srcIp}</td>
                  <td className="py-3 px-4 text-white">{flow.dstIp}:{flow.port}</td>
                  <td className="py-3 px-4"><Badge label={flow.protocol} variant="neutral" size="sm" /></td>
                  <td className="py-3 px-4 text-slate-400">{flow.packetCount} pkts ({flow.byteCount.toLocaleString()} B)</td>
                  <td className="py-3 px-4 font-sans">
                    {flow.status === 'ATTACK' ? (
                      <span className="inline-flex items-center gap-1.5 text-critical font-semibold">
                        <ShieldAlert className="w-3.5 h-3.5 text-critical" />
                        {flow.attackType || 'ATTACK'}
                      </span>
                    ) : (
                      <span className="inline-flex items-center gap-1.5 text-emerald-400 font-medium">
                        <ShieldCheck className="w-3.5 h-3.5 text-emerald-400" />
                        BENIGN
                      </span>
                    )}
                  </td>
                  <td className="py-3 px-4 font-mono font-bold">
                    <span className={flow.riskScore > 60 ? 'text-critical' : 'text-emerald-400'}>
                      {flow.riskScore}%
                    </span>
                  </td>
                  <td className="py-3 px-4 text-right">
                    <button 
                      onClick={(e) => { e.stopPropagation(); setSelectedFlow(flow); }}
                      className="text-xs px-2.5 py-1 rounded-md bg-[#0D111D] hover:bg-primary text-slate-300 hover:text-white border border-[#1F263D] font-semibold transition-colors font-sans"
                    >
                      Inspect
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Interactive Flow Inspector Drawer */}
      {selectedFlow && (
        <div className="p-5 space-y-4 animate-in fade-in slide-in-from-bottom-2 bg-[#111625] border border-primary/40 rounded-xl shadow-xl">
          <div className="flex items-center justify-between border-b border-[#1F263D] pb-3">
            <div className="flex items-center gap-3">
              <span className="text-sm font-bold text-white flex items-center gap-2">
                Flow socket telemetry: <code className="text-[#a59bfb] font-mono">{selectedFlow.id}</code>
              </span>
              <Badge 
                label={selectedFlow.status} 
                variant={selectedFlow.status === 'ATTACK' ? 'CRITICAL' : 'success'} 
              />
            </div>
            <button 
              onClick={() => setSelectedFlow(null)}
              className="text-slate-400 hover:text-white transition-colors p-1"
            >
              <X className="w-4 h-4" />
            </button>
          </div>

          <div className="grid grid-cols-2 sm:grid-cols-4 gap-4 text-xs font-mono">
            <div className="p-3.5 rounded-xl bg-[#0D111D] border border-[#1F263D]">
              <span className="text-slate-400 uppercase tracking-wider block text-[10px] font-sans font-semibold">Source Socket</span>
              <span className="text-[#a59bfb] font-semibold text-sm">{selectedFlow.srcIp}</span>
            </div>
            <div className="p-3.5 rounded-xl bg-[#0D111D] border border-[#1F263D]">
              <span className="text-slate-400 uppercase tracking-wider block text-[10px] font-sans font-semibold">Destination Socket</span>
              <span className="text-white font-semibold text-sm">{selectedFlow.dstIp}:{selectedFlow.port}</span>
            </div>
            <div className="p-3.5 rounded-xl bg-[#0D111D] border border-[#1F263D]">
              <span className="text-slate-400 uppercase tracking-wider block text-[10px] font-sans font-semibold">Duration</span>
              <span className="text-white font-semibold text-sm">{selectedFlow.durationMs} ms</span>
            </div>
            <div className="p-3.5 rounded-xl bg-[#0D111D] border border-[#1F263D]">
              <span className="text-slate-400 uppercase tracking-wider block text-[10px] font-sans font-semibold">Risk Score</span>
              <span className={`font-bold text-sm ${selectedFlow.riskScore > 60 ? 'text-critical' : 'text-emerald-400'}`}>
                {selectedFlow.riskScore}%
              </span>
            </div>
          </div>

          <div className="p-3.5 rounded-xl bg-[#0D111D] border border-[#1F263D] text-xs space-y-1">
            <div className="font-semibold text-white">Behavioral Fingerprint:</div>
            <p className="text-[11px] text-slate-400 leading-relaxed font-sans">
              {selectedFlow.status === 'ATTACK'
                ? `High volume burst with ${selectedFlow.packetCount} packets (${selectedFlow.byteCount.toLocaleString()} bytes) targeting port ${selectedFlow.port}. Machine learning model flagged signature as ${selectedFlow.attackType || 'malicious traffic'}.`
                : `Conforms to benign state profile. Packet ratio consistent with standard ${selectedFlow.protocol} communication.`}
            </p>
          </div>
        </div>
      )}
    </div>
  );
};
