import React, { useState, useEffect } from 'react';
import { 
  Activity, 
  ShieldAlert, 
  Percent, 
  Flame, 
  Clock, 
  ArrowUpRight,
  TrendingUp,
  Server,
  Cpu,
  LineChart,
  Wifi,
  WifiOff,
  AlertTriangle,
  ArrowRight,
  ShieldCheck,
  CheckCircle2,
  Sparkles,
  Layers,
  HelpCircle,
  Eye,
  Info,
  Radio,
  FileText
} from 'lucide-react';
import { 
  AreaChart, 
  Area, 
  XAxis, 
  YAxis, 
  CartesianGrid, 
  Tooltip, 
  ResponsiveContainer,
  PieChart,
  Pie,
  Cell
} from 'recharts';
import { MetricCard } from '../components/common/MetricCard';
import { Badge } from '../components/common/Badge';
import { InfoTooltip } from '../components/common/InfoTooltip';
import { VisualPipeline } from '../components/common/VisualPipeline';
import { 
  MOCK_TRAFFIC_TIMELINE, 
  MOCK_ATTACK_DISTRIBUTION, 
  MOCK_ALERTS 
} from '../data/mockData';
import { REAL_MODEL_RESULTS } from '../data/realModelResults';
import { api, HealthStatus, ForecastHealthData } from '../services/api';
import { PageId } from '../types';

interface OverviewPageProps {
  onNavigate?: (page: PageId) => void;
}

export const OverviewPage: React.FC<OverviewPageProps> = ({ onNavigate }) => {
  const bestModel = REAL_MODEL_RESULTS.XGBoost;
  const [health, setHealth] = useState<HealthStatus | null>(null);
  const [forecastHealth, setForecastHealth] = useState<ForecastHealthData | null>(null);
  const [isBackendOnline, setIsBackendOnline] = useState<boolean>(false);

  useEffect(() => {
    let mounted = true;
    const fetchHealth = async () => {
      try {
        const [h, fh] = await Promise.all([
          api.getHealth().catch(() => null),
          api.getForecastHealth().catch(() => null)
        ]);
        if (mounted) {
          if (h) {
            setHealth(h);
            setIsBackendOnline(h.status === 'healthy');
          }
          if (fh) {
            setForecastHealth(fh);
          }
        }
      } catch {
        if (mounted) setIsBackendOnline(false);
      }
    };

    fetchHealth();
    return () => { mounted = false; };
  }, []);

  return (
    <div className="space-y-6 animate-in fade-in duration-200">
      {/* 1. Distinctive Executive Intelligence Hero Banner */}
      <div className="materio-card p-6 relative overflow-hidden bg-[#111625] border border-[#1F263D] shadow-card rounded-card">
        <div className="flex flex-col lg:flex-row lg:items-center justify-between gap-6">
          <div className="space-y-2 max-w-3xl">
            <div className="flex items-center gap-2.5 flex-wrap">
              <span className="text-xs font-mono font-bold uppercase tracking-wider text-primary bg-primary/20 border border-primary/30 px-2.5 py-0.5 rounded-md">
                SIH Problem Statement SIH26153
              </span>
              <span className="text-xs font-mono font-medium text-slate-300 bg-[#161D31] border border-[#1F263D] px-2.5 py-0.5 rounded-md">
                Dataset: CIC-IDS2017 (2.83M Flows)
              </span>
              {isBackendOnline ? (
                <span className="inline-flex items-center gap-1.5 text-xs font-mono font-semibold text-emerald-400 bg-success/20 border border-success/30 px-2.5 py-0.5 rounded-md">
                  <span className="w-2 h-2 rounded-full bg-emerald-400 animate-pulse" />
                  API SYNCED: {health?.active_champion.toUpperCase()}
                </span>
              ) : (
                <span className="inline-flex items-center gap-1.5 text-xs font-mono text-amber-400 bg-warning/20 border border-warning/30 px-2.5 py-0.5 rounded-md">
                  <span className="w-2 h-2 rounded-full bg-amber-400" />
                  STANDALONE VERIFIED ARTIFACTS
                </span>
              )}
            </div>

            <h1 className="text-2xl font-bold tracking-tight text-white">
              Network intelligence & predictive cyber defense
            </h1>

            <p className="text-xs sm:text-sm text-slate-300 leading-relaxed font-sans">
              <strong className="text-white font-semibold">SentinelAI</strong> analyzes network traffic, detects malicious activity, learns how network behavior changes over time, and forecasts potential upcoming threats to support proactive cyber defense.
            </p>
          </div>

          {/* Quick Engine Badges */}
          <div className="flex items-center gap-4 shrink-0 p-4 rounded-xl bg-[#0D111D] border border-[#1F263D] shadow-sm">
            <div className="text-right">
              <div className="text-[10px] uppercase font-bold tracking-wider text-slate-400 font-mono">
                Tier 1 Classifier
              </div>
              <div className="text-sm font-bold text-white font-mono">
                {health?.active_champion ? health.active_champion.toUpperCase() : 'XGBOOST'}
              </div>
              <div className="text-[11px] text-emerald-400 font-medium">
                99.80% Acc • 98.98% Recall
              </div>
            </div>

            <div className="h-10 w-px bg-[#1F263D]" />

            <div className="text-right">
              <div className="text-[10px] uppercase font-bold tracking-wider text-slate-400 font-mono">
                Tier 2 Forecaster
              </div>
              <div className="text-sm font-bold text-primary font-mono">
                {forecastHealth?.champion_model || 'PyTorch LSTM'}
              </div>
              <div className="text-[11px] text-[#a59bfb] font-medium">
                16.1% Error Reduction (H=10, K=1)
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* 2. Security Posture Cards (Materio composition) */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <MetricCard
          title="Analyzed Benchmark Traffic"
          value="2,830,743"
          subtitle="Full verified CIC-IDS2017 flow corpus"
          icon={Activity}
          accentColor="violet"
          isRealData={true}
        />
        <MetricCard
          title="Identified Malicious Flows"
          value="557,646"
          subtitle="19.7% threat instances across 6 classes"
          icon={ShieldAlert}
          accentColor="red"
          isRealData={true}
        />
        <MetricCard
          title="Detection Rate (Recall)"
          value={`${(bestModel.recall * 100).toFixed(2)}%`}
          subtitle="Held-out validation recall (Zero Leakage)"
          icon={Percent}
          accentColor="emerald"
          isRealData={true}
        />
        <MetricCard
          title="False Alarm Rate (FPR)"
          value={`${(bestModel.fpr * 100).toFixed(2)}%`}
          subtitle="Fewer than 5 false alerts per 10,000 flows"
          icon={Flame}
          accentColor="amber"
          isRealData={true}
        />
      </div>

      {/* 3. "What is Happening in Your Network?" - Situational Assessment & Response Playbook */}
      <div className="materio-card p-6 space-y-5 bg-[#111625] border border-[#1F263D] rounded-card shadow-card">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 border-b border-[#1F263D] pb-4">
          <div>
            <div className="flex items-center gap-2">
              <Eye className="w-5 h-5 text-primary" />
              <h2 className="text-base font-bold text-white">
                Situational network intelligence
              </h2>
              <Badge label="ACTIVE DEMO SCENARIO" variant="warning" size="sm" />
            </div>
            <p className="text-xs text-slate-400 mt-0.5">
              Synthesis of live point-in-time classification and prospective world model state forecasting.
            </p>
          </div>

          <div className="flex items-center gap-2">
            <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-md text-xs font-semibold bg-critical/20 text-critical border border-critical/30">
              <span className="w-2 h-2 rounded-full bg-critical animate-ping" />
              THREAT LEVEL: ELEVATED PERIMETER RISK
            </span>
          </div>
        </div>

        {/* 4 Situational Pillars */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
          <div className="p-4 rounded-xl bg-[#0D111D] border border-[#1F263D] space-y-1.5">
            <div className="flex items-center justify-between text-[11px] font-mono text-slate-400">
              <span className="uppercase font-bold">1. Network Health</span>
              <span className="text-amber-400 font-bold">STRESSED</span>
            </div>
            <div className="text-sm font-bold text-white">
              High Ingestion Velocity
            </div>
            <p className="text-xs text-slate-400 leading-relaxed">
              Telemetry load shows ~2,840 flows/sec with high connection concurrency across edge load balancers.
            </p>
          </div>

          <div className="p-4 rounded-xl bg-[#0D111D] border border-[#1F263D] space-y-1.5">
            <div className="flex items-center justify-between text-[11px] font-mono text-slate-400">
              <span className="uppercase font-bold">2. Threat Vector</span>
              <span className="text-critical font-bold">DOS / PROBE</span>
            </div>
            <div className="text-sm font-bold text-white">
              DoS Hulk + PortScan
            </div>
            <p className="text-xs text-slate-400 leading-relaxed">
              Volumetric HTTP floods targeting Port 80 preceded by sequential port sweeps.
            </p>
          </div>

          <div className="p-4 rounded-xl bg-[#0D111D] border border-[#1F263D] space-y-1.5">
            <div className="flex items-center justify-between text-[11px] font-mono text-slate-400">
              <span className="uppercase font-bold">3. Critical Alert</span>
              <span className="text-critical font-bold">CRITICAL</span>
            </div>
            <div className="text-sm font-bold text-white truncate">
              Target 192.168.10.50:80
            </div>
            <p className="text-xs text-slate-400 leading-relaxed">
              Alert ALT-8921: 99.8% classification confidence with 500+ flows/s sustained.
            </p>
          </div>

          <div className="p-4 rounded-xl bg-primary/10 border border-primary/30 space-y-1.5">
            <div className="flex items-center justify-between text-[11px] font-mono text-[#a59bfb]">
              <span className="uppercase font-bold">4. Predictive Lead</span>
              <span className="font-bold text-amber-400">+30s WARNING</span>
            </div>
            <div className="text-sm font-bold text-white">
              Surge Projected (69%)
            </div>
            <p className="text-xs text-slate-300 leading-relaxed">
              PyTorch LSTM forecasts secondary volumetric saturation wave arriving in 30 seconds.
            </p>
          </div>
        </div>

        {/* Recommended Playbook Callout */}
        <div className="p-4 rounded-xl bg-[#0D111D] border border-primary/30 flex flex-col md:flex-row md:items-center justify-between gap-4 shadow-sm">
          <div className="space-y-1">
            <div className="text-xs font-bold text-white flex items-center gap-1.5">
              <CheckCircle2 className="w-4 h-4 text-emerald-400" />
              Recommended Security Response Playbook:
            </div>
            <p className="text-xs text-slate-300 leading-relaxed">
              1. Deploy upstream BGP Flowspec rate limits on Port 80 • 2. Trigger automated host quarantine on <span className="font-mono text-primary font-semibold">192.168.10.50</span> • 3. Prepare reverse-proxy SYN cookies before the projected 30s surge window.
            </p>
          </div>
          {onNavigate && (
            <button
              onClick={() => onNavigate('threat-detection')}
              className="px-4 py-2 rounded-lg bg-primary hover:bg-primary-hover text-white text-xs font-semibold transition-colors shrink-0 flex items-center gap-1.5 shadow-primary-glow"
            >
              Open Threat Triage <ArrowRight className="w-3.5 h-3.5" />
            </button>
          )}
        </div>
      </div>

      {/* 4. Intelligence Workflow (Observe → Analyze → Detect → Model → Forecast → Respond) */}
      <VisualPipeline />

      {/* 5. Main Analytics Row: Network Activity Timeline & Threat Taxonomy */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Network Activity Timeline */}
        <div className="lg:col-span-2 p-5 space-y-4 bg-[#111625] border border-[#1F263D] rounded-xl shadow-lg">
          <div className="flex items-center justify-between">
            <div>
              <div className="flex items-center gap-2">
                <h2 className="text-sm font-bold text-white tracking-wide">
                  Network activity ingestion timeline
                </h2>
                <InfoTooltip
                  title="Traffic Dynamics"
                  content="Compares baseline benign background flows against intermittent malicious attack bursts."
                  explanation="Cyan curve indicates normal business traffic; red bursts indicate volumetric DoS or scanning campaigns."
                />
              </div>
              <p className="text-xs text-slate-400">
                Observed benign flow density vs malicious attack surges across telemetry windows
              </p>
            </div>
            <Badge label="SIMULATED TELEMETRY" variant="demo" size="sm" />
          </div>

          <div className="h-72 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={MOCK_TRAFFIC_TIMELINE} margin={{ top: 10, right: 10, left: -10, bottom: 15 }}>
                <defs>
                  <linearGradient id="benignMaterio" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="#7367F0" stopOpacity={0.45}/>
                    <stop offset="95%" stopColor="#7367F0" stopOpacity={0.0}/>
                  </linearGradient>
                  <linearGradient id="attackMaterio" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="#EA5455" stopOpacity={0.6}/>
                    <stop offset="95%" stopColor="#EA5455" stopOpacity={0.0}/>
                  </linearGradient>
                </defs>
                <CartesianGrid strokeDasharray="3 3" stroke="#1F263D" />
                <XAxis 
                  dataKey="time" 
                  stroke="#94A3B8" 
                  fontSize={11}
                  label={{ value: 'Observation Time Window (UTC)', position: 'insideBottom', offset: -10, fill: '#94A3B8', fontSize: 10 }}
                />
                <YAxis 
                  stroke="#94A3B8" 
                  fontSize={11}
                  label={{ value: 'Flows / sec', angle: -90, position: 'insideLeft', offset: 15, fill: '#94A3B8', fontSize: 10 }}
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
                  itemStyle={{ color: '#E2E8F0' }}
                />
                <Area type="monotone" dataKey="benignFlows" name="Benign Flows" stroke="#7367F0" fillOpacity={1} fill="url(#benignMaterio)" strokeWidth={2} />
                <Area type="monotone" dataKey="attackFlows" name="Attack Flows" stroke="#EA5455" fillOpacity={1} fill="url(#attackMaterio)" strokeWidth={2} />
              </AreaChart>
            </ResponsiveContainer>
          </div>

          <div className="flex items-center justify-center gap-6 pt-2 border-t border-[#1F263D] text-xs text-slate-400">
            <div className="flex items-center gap-2">
              <span className="w-3 h-3 rounded-full bg-primary" />
              <span className="text-slate-300">Normal Traffic (Benign Flows)</span>
            </div>
            <div className="flex items-center gap-2">
              <span className="w-3 h-3 rounded-full bg-critical" />
              <span className="text-slate-300">Malicious Traffic (Attack Surges)</span>
            </div>
          </div>

          {/* Chart Interpretation */}
          <div className="p-3.5 rounded-xl bg-[#0D111D] border border-[#1F263D] text-xs text-slate-300 space-y-1">
            <span className="font-semibold text-white flex items-center gap-1.5">
              <Info className="w-3.5 h-3.5 text-primary" />
              Analyst Interpretation:
            </span>
            <p className="text-[11px] text-slate-400 leading-relaxed font-sans">
              Normal background telemetry averages ~1,400 flows/sec. Red surges reveal multi-wave offensive behavior: an initial port reconnaissance probe at 14:05 followed by a volumetric DoS spike at 14:15 exceeding 1,200 attack flows/sec.
            </p>
          </div>
        </div>

        {/* Threat Category Taxonomy Distribution */}
        <div className="p-5 space-y-4 flex flex-col justify-between bg-[#111625] border border-[#1F263D] rounded-xl shadow-lg">
          <div>
            <div className="flex items-center justify-between mb-1">
              <h2 className="text-sm font-bold text-white tracking-wide">Threat category taxonomy</h2>
              <Badge label="CIC-IDS2017" variant="info" size="sm" />
            </div>
            <p className="text-xs text-slate-400">
              Proportional distribution across 557,646 identified attack flows
            </p>
          </div>

          <div className="h-52 w-full flex items-center justify-center">
            <ResponsiveContainer width="100%" height="100%">
              <PieChart>
                <Pie
                  data={MOCK_ATTACK_DISTRIBUTION}
                  cx="50%"
                  cy="50%"
                  innerRadius={50}
                  outerRadius={80}
                  paddingAngle={3}
                  dataKey="count"
                >
                  {MOCK_ATTACK_DISTRIBUTION.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={entry.color} />
                  ))}
                </Pie>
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
              </PieChart>
            </ResponsiveContainer>
          </div>

          <div className="space-y-1.5 pt-2 border-t border-[#1F263D]">
            {MOCK_ATTACK_DISTRIBUTION.slice(0, 4).map((att) => (
              <div key={att.name} className="flex items-center justify-between text-xs">
                <div className="flex items-center gap-2">
                  <span className="w-2.5 h-2.5 rounded-sm" style={{ backgroundColor: att.color }} />
                  <span className="text-slate-200 font-medium">{att.name}</span>
                </div>
                <span className="font-mono text-slate-400 font-semibold">{att.share}%</span>
              </div>
            ))}
          </div>

          <div className="p-2.5 rounded-lg bg-[#0D111D] border border-[#1F263D] text-[11px] text-slate-400">
            <strong className="text-slate-200">Taxonomy Insight:</strong> Volumetric DoS accounts for 68% of flow volume; credential attacks (Patator) and Web Attacks comprise the remaining critical surface.
          </div>
        </div>
      </div>

      {/* 6. Detection Feed Table & Predictive Lead Snapshot */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Recent Classified Flows Feed Table */}
        <div className="lg:col-span-2 p-5 space-y-4 bg-[#111625] border border-[#1F263D] rounded-xl shadow-lg">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2">
              <h2 className="text-sm font-bold text-white tracking-wide">
                Recent classified incidents feed
              </h2>
              <span className="w-2 h-2 rounded-full bg-critical animate-ping" />
            </div>
            {onNavigate && (
              <button 
                onClick={() => onNavigate('threat-detection')}
                className="text-xs text-primary hover:text-primary-hover flex items-center gap-1 font-semibold transition-colors"
              >
                View full triage queue <ArrowRight className="w-3.5 h-3.5" />
              </button>
            )}
          </div>

          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs font-sans">
              <thead className="bg-[#0D111D] text-slate-400 font-mono uppercase text-[11px] border-b border-[#1F263D]">
                <tr>
                  <th className="py-2.5 px-3">Alert ID</th>
                  <th className="py-2.5 px-3">Threat Vector</th>
                  <th className="py-2.5 px-3">Target Socket</th>
                  <th className="py-2.5 px-3">Severity</th>
                  <th className="py-2.5 px-3">Risk</th>
                  <th className="py-2.5 px-3">Status</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-[#1F263D] font-mono">
                {MOCK_ALERTS.slice(0, 4).map((alt) => (
                  <tr key={alt.id} className="hover:bg-[#161D31] transition-colors">
                    <td className="py-2.5 px-3 font-semibold text-[#a59bfb]">{alt.id}</td>
                    <td className="py-2.5 px-3 font-sans font-medium text-white">{alt.threatType}</td>
                    <td className="py-2.5 px-3 text-slate-400">{alt.destinationIp}:{alt.destinationPort}</td>
                    <td className="py-2.5 px-3"><Badge label={alt.severity} variant={alt.severity} size="sm" /></td>
                    <td className="py-2.5 px-3 font-bold text-critical">{alt.riskScore}%</td>
                    <td className="py-2.5 px-3"><Badge label={alt.status} variant="neutral" size="sm" /></td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>

        {/* Predictive Intelligence Snapshot */}
        <div className="p-5 space-y-4 flex flex-col justify-between bg-[#111625] border border-[#1F263D] rounded-xl shadow-lg">
          <div>
            <div className="flex items-center justify-between mb-2">
              <h2 className="text-sm font-bold text-white tracking-wide">Predictive intelligence snapshot</h2>
              <LineChart className="w-4 h-4 text-cyan" />
            </div>
            <p className="text-xs text-slate-400">
              Next-window threat probability & volume forecast
            </p>

            <div className="space-y-3 pt-3">
              <div className="p-3.5 rounded-xl bg-[#0D111D] border border-primary/30 space-y-1">
                <div className="flex items-center justify-between text-xs">
                  <span className="font-semibold text-[#a59bfb]">Next 30s Window Probability</span>
                  <span className="font-bold text-critical font-mono text-sm">69.0%</span>
                </div>
                <div className="w-full bg-[#1F263D] h-1.5 rounded-full overflow-hidden">
                  <div className="bg-primary h-full rounded-full" style={{ width: '69%' }} />
                </div>
                <span className="text-[10px] text-slate-400 block pt-1">
                  Model predicts sharp transition into volumetric saturation at T+30s.
                </span>
              </div>

              <div className="p-3.5 rounded-xl bg-[#0D111D] border border-[#1F263D] space-y-1">
                <div className="flex items-center justify-between text-xs">
                  <span className="text-slate-400">Projected Malicious Volume:</span>
                  <span className="font-mono font-bold text-white">1,420 flows</span>
                </div>
                <div className="flex items-center justify-between text-xs">
                  <span className="text-slate-400">Warning Lead Time:</span>
                  <span className="font-mono font-bold text-emerald-400">+30 Seconds</span>
                </div>
                <div className="flex items-center justify-between text-xs">
                  <span className="text-slate-400">Volume Error Reduction:</span>
                  <span className="font-mono font-bold text-[#a59bfb]">16.13% vs Baseline</span>
                </div>
              </div>
            </div>
          </div>

          <div className="p-2.5 rounded-lg bg-[#0D111D] border border-amber-500/30 text-[10px] text-amber-300 font-mono">
            <strong>Provenance:</strong> RECONSTRUCTED TEMPORAL TESTBED (Evaluated across 62 held-out multi-wave attack windows).
          </div>
        </div>
      </div>
    </div>
  );
};
