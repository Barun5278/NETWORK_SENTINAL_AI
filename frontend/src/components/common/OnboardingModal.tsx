import React, { useState } from 'react';
import { 
  ShieldCheck, 
  X, 
  ArrowRight, 
  ArrowLeft, 
  Activity, 
  BrainCircuit, 
  ShieldAlert, 
  LineChart, 
  CheckCircle2, 
  HelpCircle,
  Sparkles,
  Layers,
  BookOpen
} from 'lucide-react';
import { PageId } from '../../types';

interface OnboardingModalProps {
  isOpen: boolean;
  onClose: () => void;
  onNavigate?: (page: PageId) => void;
}

export const OnboardingModal: React.FC<OnboardingModalProps> = ({ isOpen, onClose, onNavigate }) => {
  const [currentStep, setCurrentStep] = useState(0);

  if (!isOpen) return null;

  const steps = [
    {
      title: "Welcome to SentinelAI",
      badge: "PLATFORM INTRODUCTION",
      icon: ShieldCheck,
      content: (
        <div className="space-y-4">
          <p className="text-sm text-slate-300 leading-relaxed font-sans">
            <strong>SentinelAI</strong> is an academic, offline-first AI cybersecurity platform designed for <strong>SIH Problem Statement SIH26153</strong>:
          </p>
          <div className="p-4 rounded-xl bg-[#0D111D] border border-primary/30 text-xs text-[#a59bfb] font-medium leading-relaxed italic">
            "SentinelAI analyzes network traffic, detects malicious activity, learns how network behavior changes over time, and forecasts potential upcoming threats to support proactive cyber defense."
          </div>
          <p className="text-xs text-slate-400 leading-relaxed">
            Unlike conventional intrusion detection systems that only react after an attack has landed, SentinelAI combines <strong>Point-in-Time Flow Classification</strong> with a <strong>Recurrent World Model</strong> to forecast malicious surges <strong>30 seconds before they saturate network resources</strong>.
          </p>
        </div>
      )
    },
    {
      title: "Demystifying Network Flows",
      badge: "CORE NETWORKING CONCEPTS",
      icon: Activity,
      content: (
        <div className="space-y-3 text-xs text-slate-300">
          <div className="p-3.5 rounded-xl bg-[#0D111D] border border-[#1F263D] space-y-1">
            <span className="font-bold text-[#a59bfb] block">1. What is Network Traffic?</span>
            <p className="text-slate-400 leading-relaxed">
              Every request transmitted online is serialized across the wire as small binary packets of data between IP hosts.
            </p>
          </div>
          <div className="p-3.5 rounded-xl bg-[#0D111D] border border-[#1F263D] space-y-1">
            <span className="font-bold text-[#a59bfb] block">2. What is a Network Flow?</span>
            <p className="text-slate-400 leading-relaxed">
              A flow aggregates packets sharing the same 5-tuple socket: <em>Source IP/Port, Destination IP/Port, and Protocol</em>. A flow contains statistical metrics: duration, packet counts, inter-arrival times, and TCP flags.
            </p>
          </div>
          <div className="p-3.5 rounded-xl bg-[#0D111D] border border-[#1F263D] space-y-1">
            <span className="font-bold text-[#a59bfb] block">3. Benign vs. Malicious Traffic</span>
            <p className="text-slate-400 leading-relaxed">
              <strong>Benign traffic</strong> represents normal, authorized user requests. <strong>Malicious traffic</strong> represents unauthorized cyber attacks—such as password brute force, port scans, or volumetric denial-of-service floods.
            </p>
          </div>
        </div>
      )
    },
    {
      title: "Detection vs. Temporal Forecasting",
      badge: "THE SENTINELAI INNOVATION",
      icon: BrainCircuit,
      content: (
        <div className="space-y-3 text-xs text-slate-300">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
            <div className="p-3.5 rounded-xl bg-[#0D111D] border border-cyan/30 space-y-1.5">
              <span className="font-bold text-cyan block text-xs">Tier 1: Flow Classification</span>
              <p className="text-slate-400 text-[11px] leading-relaxed">
                <strong>What it does:</strong> Evaluates individual completed flows using supervised ML (XGBoost, 99.80% Acc).
              </p>
              <div className="text-[10px] text-amber-400 font-mono">
                Limitation: Reactive. Only flags an attack after the malicious flow has already arrived.
              </div>
            </div>

            <div className="p-3.5 rounded-xl bg-[#0D111D] border border-primary/30 space-y-1.5">
              <span className="font-bold text-[#a59bfb] block text-xs">Tier 2: Temporal Forecasting</span>
              <p className="text-slate-400 text-[11px] leading-relaxed">
                <strong>What it does:</strong> Observes chronological macro network states over time (PyTorch LSTM).
              </p>
              <div className="text-[10px] text-emerald-400 font-mono">
                Advantage: Prospective. Predicts attack volume and threat likelihood 30 seconds into the future (+16.1% lead).
              </div>
            </div>
          </div>

          <div className="p-3 rounded-xl bg-[#0D111D] border border-amber-600/40 text-[11px] text-amber-300">
            <strong>Provenance Disclosure:</strong> Our temporal testbed is designated <strong>RECONSTRUCTED TEMPORAL TESTBED</strong>: genuine CIC-IDS2017 flow vectors arranged in chronological attack schedules without fabricating synthetic packets.
          </div>
        </div>
      )
    },
    {
      title: "Tour the 8 SOC Modules",
      badge: "FEATURE WALKTHROUGH",
      icon: Layers,
      content: (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-2.5 text-xs">
          {[
            { id: 'overview' as PageId, name: 'Overview', desc: 'Executive situational awareness, posture cards, and live pipeline.' },
            { id: 'network-monitor' as PageId, name: 'Network Intelligence', desc: 'Inspect flow telemetry table with 5-tuple socket details and filters.' },
            { id: 'threat-detection' as PageId, name: 'Threat Detection', desc: 'Incident triage queue, MITRE tactics, confidence scores, and host quarantine.' },
            { id: 'attack-analysis' as PageId, name: 'Attack Analysis', desc: 'Attack taxonomy breakdown, behavioral signatures, and mitigation playbooks.' },
            { id: 'forecast-center' as PageId, name: 'Forecast Center', desc: 'Signature World Model: historical vs predicted trajectory with T=NOW marker.' },
            { id: 'alert-center' as PageId, name: 'Alert Management', desc: 'Predictive lead alerts vs point-in-time detections and advisory actions.' },
            { id: 'model-performance' as PageId, name: 'Model Intelligence', desc: 'Compare XGBoost vs Random Forest vs LSTM and view metric definitions.' },
            { id: 'prediction-lab' as PageId, name: 'Prediction Lab', desc: 'Test single flow vectors with preset buttons or upload batch CSV files.' }
          ].map((item) => (
            <div
              key={item.id}
              onClick={() => onNavigate && onNavigate(item.id)}
              className="p-3 rounded-xl bg-[#0D111D] border border-[#1F263D] hover:border-primary/50 hover:bg-[#161D31] transition-all cursor-pointer group"
            >
              <div className="font-semibold text-white group-hover:text-primary flex items-center justify-between">
                <span>{item.name}</span>
                <ArrowRight className="w-3.5 h-3.5 opacity-0 group-hover:opacity-100 transition-opacity text-primary" />
              </div>
              <div className="text-[11px] text-slate-400 mt-0.5 leading-snug">
                {item.desc}
              </div>
            </div>
          ))}
        </div>
      )
    }
  ];

  const current = steps[currentStep];
  const StepIcon = current.icon;

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/85 backdrop-blur-md animate-in fade-in">
      <div className="w-full max-w-2xl overflow-hidden shadow-2xl animate-in zoom-in-95 bg-[#111625] border border-[#1F263D] rounded-xl">
        {/* Modal Header */}
        <div className="p-5 border-b border-[#1F263D] flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 rounded-xl bg-primary/20 text-[#a59bfb] flex items-center justify-center shadow-sm">
              <StepIcon className="w-5 h-5" />
            </div>
            <div>
              <div className="flex items-center gap-2">
                <span className="text-[10px] font-mono font-bold text-[#a59bfb] bg-primary/20 border border-primary/30 px-2 py-0.5 rounded">
                  {current.badge}
                </span>
                <span className="text-[11px] font-mono text-slate-400">
                  Step {currentStep + 1} of {steps.length}
                </span>
              </div>
              <h2 className="text-base font-bold text-white mt-0.5">{current.title}</h2>
            </div>
          </div>
          <button
            onClick={onClose}
            className="p-1.5 rounded-lg text-slate-400 hover:text-white hover:bg-[#161D31] transition-colors"
            title="Close platform guide"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        {/* Modal Body */}
        <div className="p-6 overflow-y-auto max-h-[60vh]">
          {current.content}
        </div>

        {/* Modal Footer Stepper */}
        <div className="p-4 border-t border-[#1F263D] bg-[#0D111D] flex items-center justify-between">
          <button
            onClick={() => setCurrentStep(prev => Math.max(0, prev - 1))}
            disabled={currentStep === 0}
            className={`px-3 py-1.5 rounded-lg text-xs font-medium flex items-center gap-1.5 transition-colors ${
              currentStep === 0 ? 'text-slate-600 cursor-not-allowed' : 'text-slate-300 hover:bg-[#161D31] hover:text-white'
            }`}
          >
            <ArrowLeft className="w-3.5 h-3.5" />
            Previous
          </button>

          {/* Stepper Dots */}
          <div className="flex items-center gap-1.5">
            {steps.map((_, idx) => (
              <span
                key={idx}
                onClick={() => setCurrentStep(idx)}
                className={`h-2 rounded-full cursor-pointer transition-all ${
                  idx === currentStep ? 'bg-primary w-6' : 'bg-slate-700 w-2 hover:bg-slate-600'
                }`}
              />
            ))}
          </div>

          {currentStep < steps.length - 1 ? (
            <button
              onClick={() => setCurrentStep(prev => Math.min(steps.length - 1, prev + 1))}
              className="px-4 py-2 rounded-lg bg-primary hover:bg-primary-hover text-white text-xs font-semibold flex items-center gap-1.5 transition-colors shadow-lg"
            >
              Next Step
              <ArrowRight className="w-3.5 h-3.5" />
            </button>
          ) : (
            <button
              onClick={onClose}
              className="px-4 py-2 rounded-lg bg-success hover:bg-emerald-600 text-white text-xs font-semibold flex items-center gap-1.5 transition-colors shadow-lg"
            >
              Get Started with SentinelAI
              <CheckCircle2 className="w-3.5 h-3.5" />
            </button>
          )}
        </div>
      </div>
    </div>
  );
};
