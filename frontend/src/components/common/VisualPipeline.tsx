import React, { useState } from 'react';
import { 
  Radio, 
  Binary, 
  ShieldAlert, 
  BrainCircuit, 
  LineChart, 
  ShieldCheck, 
  ChevronRight, 
  Info,
  CheckCircle2
} from 'lucide-react';

interface PipelineStage {
  id: string;
  name: string;
  subtitle: string;
  icon: React.ElementType;
  tech: string;
  description: string;
  output: string;
  analystValue: string;
}

export const VisualPipeline: React.FC = () => {
  const [selectedStageId, setSelectedStageId] = useState<string>('temporal');

  const stages: PipelineStage[] = [
    {
      id: 'traffic',
      name: 'Network Traffic',
      subtitle: 'Raw Flow Telemetry',
      icon: Radio,
      tech: 'PCAP / CICFlowMeter Stream',
      description: 'Raw network packets passing through switches/routers are captured and aggregated into bidirectional network flows defined by 5-tuple sockets (Source IP/Port, Destination IP/Port, Protocol).',
      output: 'Raw flow records with durations, byte tallies, and timestamps.',
      analystValue: 'Establishes continuous visibility across all network perimeter and host traffic.'
    },
    {
      id: 'features',
      name: 'Feature Extraction',
      subtitle: 'Leak-Free Sanitation',
      icon: Binary,
      tech: 'Scikit-Learn Preprocessing Pipeline',
      description: 'Cleans whitespace, replaces infinite values, eliminates uninformative zero-variance columns, and scales numeric metrics strictly with train-only parameters to prevent data leakage.',
      output: '69 sanitized statistical features (inter-arrival times, packet distributions, flag counts).',
      analystValue: 'Converts noisy wire data into mathematically robust representations without lookahead bias.'
    },
    {
      id: 'detection',
      name: 'Threat Detection',
      subtitle: 'Point-in-Time Classifier',
      icon: ShieldAlert,
      tech: 'XGBoost Champion (99.80% Acc)',
      description: 'Per-flow supervised classifier identifying known malicious attack signatures (DoS, PortScan, Patator, Web Attacks) within 0.08 milliseconds of flow termination.',
      output: 'Binary attack probability [0, 1] and multi-class attack category label.',
      analystValue: 'Instantly identifies attacks that have already crossed into network buffers.'
    },
    {
      id: 'temporal',
      name: 'Temporal World Model',
      subtitle: 'Macro-State Sequence',
      icon: BrainCircuit,
      tech: 'PyTorch LSTM (62 Test Windows)',
      description: 'Aggregates chronological flows into 30-second macro-state vectors S_t (volume, packet rates, Shannon port entropy, TCP flag ratios). Observes a lookback window of H=10 states (5 minutes of history) to model network state transition dynamics.',
      output: 'Latent hidden state capturing behavioral velocity and reconnaissance phase changes.',
      analystValue: 'Transitions cybersecurity from reactive packet inspection to predictive dynamic state modeling.'
    },
    {
      id: 'forecast',
      name: 'Future Threat Forecast',
      subtitle: 'Prospective Warning',
      icon: LineChart,
      tech: 'Lead Time K=1 (30 Seconds Ahead)',
      description: 'Forecasts upcoming malicious flow volume and active threat probability 30 seconds into the future (16.13% error reduction over baseline, 100% transition recall).',
      output: 'Prospective attack volume prediction and threat escalation probability.',
      analystValue: 'Gives security teams a 30-second window to deploy countermeasures before volumetric congestion occurs.'
    },
    {
      id: 'response',
      name: 'Security Response',
      subtitle: 'Automated Playbooks',
      icon: ShieldCheck,
      tech: 'SOC Advisory Engine & Host Quarantine',
      description: 'Translates model predictions into actionable defensive recommendations: applying BGP rate limits, deploying SYN cookies, isolating compromised hosts, or updating firewall rules.',
      output: 'Mitigation advisory and quarantined host status.',
      analystValue: 'Automates early-stage incident containment and reduces mean-time-to-respond (MTTR).'
    }
  ];

  const selectedStage = stages.find(s => s.id === selectedStageId) || stages[3];

  return (
    <div className="p-6 space-y-5 bg-[#111625] border border-[#1F263D] rounded-xl shadow-lg">
      {/* Title & Explanation */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 border-b border-[#1F263D] pb-4">
        <div>
          <h2 className="text-base font-bold text-white flex items-center gap-2">
            The SentinelAI end-to-end cyber defense pipeline
          </h2>
          <p className="text-xs text-slate-400 mt-0.5">
            Click any pipeline stage below to see how raw wire traffic is transformed into 30-second prospective early-warning defense.
          </p>
        </div>
        <span className="text-[11px] font-mono text-[#a59bfb] bg-primary/20 border border-primary/30 px-2.5 py-1 rounded font-semibold self-start sm:self-auto">
          6-STAGE ARCHITECTURE
        </span>
      </div>

      {/* Interactive Horizontal Pipeline Stepper */}
      <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-6 gap-2.5">
        {stages.map((stage, idx) => {
          const Icon = stage.icon;
          const isSelected = stage.id === selectedStageId;
          return (
            <button
              key={stage.id}
              onClick={() => setSelectedStageId(stage.id)}
              className={`p-3.5 rounded-xl border text-left transition-all duration-200 relative flex flex-col justify-between ${
                isSelected
                  ? 'bg-primary text-white border-primary shadow-lg'
                  : 'bg-[#0D111D] border-[#1F263D] hover:border-primary/50 hover:bg-[#161D31] text-slate-300'
              }`}
            >
              <div className="flex items-center justify-between mb-3">
                <span className={`text-[10px] font-mono font-bold px-1.5 py-0.5 rounded ${
                  isSelected ? 'bg-white/20 text-white' : 'bg-[#161D31] text-slate-300'
                }`}>
                  0{idx + 1}
                </span>
                <Icon className={`w-4 h-4 ${isSelected ? 'text-white' : 'text-slate-400'}`} />
              </div>
              <div>
                <div className={`text-xs font-bold leading-tight ${isSelected ? 'text-white' : 'text-slate-200'}`}>
                  {stage.name}
                </div>
                <div className={`text-[10px] truncate mt-0.5 ${isSelected ? 'text-white/80' : 'text-slate-400'}`}>
                  {stage.subtitle}
                </div>
              </div>
            </button>
          );
        })}
      </div>

      {/* Selected Stage Explanation Drawer */}
      <div className="p-4 rounded-xl bg-[#0D111D] border border-[#1F263D] space-y-3 animate-in fade-in">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 border-b border-[#1F263D] pb-2.5">
          <div className="flex items-center gap-2">
            <span className="text-xs font-bold text-white">Active Stage Inspection:</span>
            <span className="text-xs font-semibold text-[#a59bfb]">{selectedStage.name} ({selectedStage.subtitle})</span>
          </div>
          <div className="text-[11px] font-mono text-slate-400">
            Engine: <strong className="text-slate-200 font-medium">{selectedStage.tech}</strong>
          </div>
        </div>

        <p className="text-xs text-slate-300 leading-relaxed font-sans">
          {selectedStage.description}
        </p>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-3 text-xs pt-1">
          <div className="p-3 rounded-lg bg-[#111625] border border-[#1F263D]">
            <span className="text-slate-400 uppercase tracking-wider block text-[10px] font-semibold mb-1">
              Observable Pipeline Output
            </span>
            <span className="text-slate-200 font-mono text-xs">{selectedStage.output}</span>
          </div>
          <div className="p-3 rounded-lg bg-[#111625] border border-[#1F263D]">
            <span className="text-slate-400 uppercase tracking-wider block text-[10px] font-semibold mb-1">
              Why This Matters to the Security Analyst
            </span>
            <span className="text-emerald-400 font-sans text-xs">{selectedStage.analystValue}</span>
          </div>
        </div>
      </div>
    </div>
  );
};
