import React, { useState } from 'react';
import { 
  Flame, 
  Shield, 
  Layers, 
  Crosshair, 
  AlertTriangle, 
  Terminal, 
  CheckCircle2, 
  BookOpen,
  Info 
} from 'lucide-react';
import { 
  BarChart, 
  Bar, 
  XAxis, 
  YAxis, 
  CartesianGrid, 
  Tooltip, 
  ResponsiveContainer,
  Cell
} from 'recharts';
import { MOCK_ATTACK_DISTRIBUTION } from '../data/mockData';
import { Badge } from '../components/common/Badge';
import { InfoTooltip } from '../components/common/InfoTooltip';

export const AttackAnalysisPage: React.FC = () => {
  const [selectedAttack, setSelectedAttack] = useState<string>('DoS / DDoS');

  const attackDetails: Record<string, {
    mitreId: string;
    description: string;
    signatures: string[];
    mitigation: string;
    targetPorts: number[];
    severity: 'CRITICAL' | 'HIGH' | 'MEDIUM' | 'LOW';
  }> = {
    'DoS / DDoS': {
      mitreId: 'T1498.001 (Direct Network Flood)',
      description: 'Volumetric packet floods (LOIC, Slowloris, GoldenEye) exhausting socket queues or server bandwidth.',
      signatures: ['Anomalous packet velocity (>100 pkts/sec)', 'Low port entropy (single victim port)', 'High SYN/ACK flag counts with zero data payload'],
      mitigation: 'Activate upstream BGP Flowspec rate-limiting; deploy SYN proxy validation on edge load balancers.',
      targetPorts: [80, 443, 8080],
      severity: 'CRITICAL'
    },
    'PortScan': {
      mitreId: 'T1595.001 (Port Scanning)',
      description: 'Systematic network reconnaissance scanning sequential or randomized ports to map listening services.',
      signatures: ['High destination port entropy (>2.0)', 'Elevated SYN ratio with no subsequent ACK', 'Short flow duration (<50 ms)'],
      mitigation: 'Implement dynamic IP blackholing via iptables/firewalld; enable port knock detection.',
      targetPorts: [21, 22, 23, 80, 443, 445, 3389],
      severity: 'MEDIUM'
    },
    'Brute Force': {
      mitreId: 'T1110.001 (Password Guessing)',
      description: 'Automated multi-threaded credential attacks against FTP and SSH daemons (Patator tools).',
      signatures: ['High flow frequency from identical source IP', 'Fixed destination port (21/22)', 'Repeated bidirectional handshake terminations'],
      mitigation: 'Enforce fail2ban jail rules; mandate multi-factor authentication (MFA); disable password-based SSH.',
      targetPorts: [21, 22],
      severity: 'HIGH'
    },
    'Web Attack': {
      mitreId: 'T1190 (Exploit Public-Facing Application)',
      description: 'Web application layer exploitation attempts including SQL Injection, Cross-Site Scripting (XSS), and directory traversal.',
      signatures: ['Anomalous HTTP request payloads', 'Special characters in URI query parameters', 'Unexpected HTTP response sizes'],
      mitigation: 'Deploy Web Application Firewall (WAF) regex inspection; parameterize SQL queries in backend applications.',
      targetPorts: [80, 443, 8080],
      severity: 'HIGH'
    },
    'Botnet': {
      mitreId: 'T1071.001 (Standard Application Layer Protocol)',
      description: 'Compromised endpoint communicating with command-and-control (C2) servers for synchronized malicious execution.',
      signatures: ['Periodic beaconing inter-arrival times', 'Unusual DNS TXT queries', 'Encrypted TLS handshakes with unverified certificates'],
      mitigation: 'Sinkhole known C2 domains; isolate infected endpoint for offline forensic cleanup.',
      targetPorts: [443, 8050, 6667],
      severity: 'HIGH'
    },
    'Infiltration': {
      mitreId: 'T1078 (Valid Accounts / Infiltration)',
      description: 'Post-exploitation lateral movement and privilege escalation inside internal LAN subnetworks.',
      signatures: ['Internal-to-internal suspicious traffic', 'SMB/RPC pipe communications', 'Non-standard port utilization'],
      mitigation: 'Micro-segment internal networks with zero-trust network access (ZTNA); monitor domain controller logs.',
      targetPorts: [135, 139, 445, 88],
      severity: 'CRITICAL'
    }
  };

  const currentDetail = attackDetails[selectedAttack] || attackDetails['DoS / DDoS'];

  return (
    <div className="space-y-6 animate-in fade-in duration-200">
      {/* Header */}
      <div className="p-5 bg-[#111625] border border-[#1F263D] rounded-xl shadow-lg">
        <div className="flex items-center gap-2.5">
          <h1 className="text-xl font-bold tracking-tight text-white">
            Attack pattern & taxonomy analysis
          </h1>
          <Badge label="IN-DEPTH CYBER TAXONOMY" variant="info" size="sm" />
        </div>
        <p className="text-xs text-slate-400 mt-1">
          Attack frequency profiling, signature behaviors, and MITRE ATT&CK enterprise kill-chain mappings across the 2.83M benchmark.
        </p>
      </div>

      {/* Main Bar Chart */}
      <div className="p-5 space-y-4 bg-[#111625] border border-[#1F263D] rounded-xl shadow-lg">
        <div className="flex items-center justify-between">
          <div>
            <div className="flex items-center gap-1.5">
              <h2 className="text-sm font-bold text-white tracking-wide">
                Attack frequency distribution (CIC-IDS2017)
              </h2>
              <InfoTooltip
                title="Attack Frequency Breakdown"
                content="Displays the total flow frequency for each attack classification in the benchmark."
                explanation="Click any bar to inspect its exact behavioral signatures, targeted ports, and MITRE ATT&CK mitigation playbooks."
              />
            </div>
            <p className="text-xs text-slate-400">
              Click any bar to inspect specific behavioral signatures and playbooks
            </p>
          </div>
          <span className="text-xs font-mono text-[#a59bfb] font-semibold">Total: 557,646 malicious flows</span>
        </div>

        <div className="h-72 w-full">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart 
              data={MOCK_ATTACK_DISTRIBUTION} 
              margin={{ top: 10, right: 10, left: -10, bottom: 15 }}
              onClick={(state) => {
                if (state && state.activePayload && state.activePayload[0]) {
                  const clickedName = state.activePayload[0].payload.name;
                  if (attackDetails[clickedName]) setSelectedAttack(clickedName);
                }
              }}
            >
              <CartesianGrid strokeDasharray="3 3" stroke="#1F263D" />
              <XAxis 
                dataKey="name" 
                stroke="#94A3B8" 
                fontSize={11}
                label={{ value: 'Attack Classification Category', position: 'insideBottom', offset: -10, fill: '#94A3B8', fontSize: 10 }}
              />
              <YAxis 
                stroke="#94A3B8" 
                fontSize={11}
                label={{ value: 'Identified Flow Count', angle: -90, position: 'insideLeft', offset: 15, fill: '#94A3B8', fontSize: 10 }}
              />
              <Tooltip 
                contentStyle={{ 
                  backgroundColor: '#111625', 
                  borderColor: '#1F263D', 
                  borderRadius: '10px', 
                  fontSize: '12px',
                  color: '#FFFFFF',
                  boxShadow: '0 8px 24px rgba(0,0,0,0.5)'
                }}
                itemStyle={{ color: '#FFFFFF' }}
              />
              <Bar dataKey="count" radius={[6, 6, 0, 0]} cursor="pointer">
                {MOCK_ATTACK_DISTRIBUTION.map((entry, index) => (
                  <Cell 
                    key={`cell-${index}`} 
                    fill={selectedAttack === entry.name ? '#7367F0' : entry.color} 
                  />
                ))}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        </div>

        {/* Imbalance & Methodology Note */}
        <div className="p-3.5 rounded-xl bg-[#0D111D] border border-[#1F263D] text-xs text-slate-300 space-y-1">
          <span className="font-semibold text-white flex items-center gap-1.5">
            <Info className="w-3.5 h-3.5 text-primary" />
            Class Imbalance & Minority Detection Insight:
          </span>
          <p className="text-[11px] text-slate-400 leading-relaxed font-sans">
            Cybersecurity datasets exhibit severe class imbalance: volumetric attacks like DoS (380K flows) dwarf stealthy vectors such as Botnet (1,966 flows) and Infiltration (36 flows). SentinelAI uses stratified sampling and threshold tuning so that high detection sensitivity is maintained across rare but high-consequence vectors.
          </p>
        </div>
      </div>

      {/* Interactive Detail Inspector for Selected Attack */}
      <div className="p-6 space-y-4 bg-[#111625] border border-primary/40 rounded-xl shadow-xl">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 border-b border-[#1F263D] pb-3">
          <div className="flex items-center gap-3">
            <span className="text-base font-bold text-white">{selectedAttack} Attack Profile</span>
            <Badge label={currentDetail.severity} variant={currentDetail.severity} size="md" />
          </div>
          <div className="text-xs font-mono text-[#a59bfb] font-semibold bg-primary/20 border border-primary/30 px-3 py-1 rounded-md">
            {currentDetail.mitreId}
          </div>
        </div>

        <p className="text-xs sm:text-sm text-slate-300 leading-relaxed font-sans">
          {currentDetail.description}
        </p>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-4 pt-2">
          {/* Signatures */}
          <div className="p-4 rounded-xl bg-[#0D111D] border border-[#1F263D] space-y-2">
            <div className="text-xs font-bold text-white flex items-center gap-1.5">
              <Crosshair className="w-4 h-4 text-primary" />
              Observable Behavioral Signatures
            </div>
            <ul className="space-y-1.5 text-xs text-slate-400 font-mono">
              {currentDetail.signatures.map((sig, idx) => (
                <li key={idx} className="flex items-start gap-2">
                  <span className="text-[#a59bfb] shrink-0 font-bold">•</span>
                  <span>{sig}</span>
                </li>
              ))}
            </ul>
          </div>

          {/* Defense Mitigation Playbook */}
          <div className="p-4 rounded-xl bg-[#0D111D] border border-[#1F263D] space-y-2">
            <div className="text-xs font-bold text-white flex items-center gap-1.5">
              <Shield className="w-4 h-4 text-emerald-400" />
              Recommended SOC Mitigation Playbook
            </div>
            <p className="text-xs text-slate-300 leading-relaxed font-sans">
              {currentDetail.mitigation}
            </p>
            <div className="pt-2 text-[11px] font-mono text-slate-400">
              Targeted Ports: <strong className="text-white">{currentDetail.targetPorts.join(', ')}</strong>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};
