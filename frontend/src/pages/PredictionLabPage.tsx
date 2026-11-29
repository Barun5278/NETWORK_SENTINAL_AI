import React, { useState } from 'react';
import { 
  Upload, 
  FileCheck, 
  ArrowRight, 
  Download, 
  RefreshCw, 
  AlertTriangle, 
  ShieldCheck, 
  ShieldAlert, 
  Cpu, 
  Database, 
  Info,
  Sliders,
  CheckCircle2
} from 'lucide-react';
import { Badge } from '../components/common/Badge';
import { api, CsvPredictionResult, PredictionOutput } from '../services/api';
import { SAMPLE_ATTACK_CSV_TEXT } from '../data/sampleCsvData';
import { useToast } from '../components/common/Toast';

export const PredictionLabPage: React.FC = () => {
  const { showToast } = useToast();
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [fileName, setFileName] = useState<string | null>(null);
  const [selectedModel, setSelectedModel] = useState<string>('xgboost');
  const [analyzing, setAnalyzing] = useState(false);
  const [predictions, setPredictions] = useState<any[] | null>(null);
  const [apiError, setApiError] = useState<string | null>(null);
  const [isRealInference, setIsRealInference] = useState<boolean>(false);

  // Single flow testing state
  const [activeTab, setActiveTab] = useState<'csv' | 'single'>('csv');
  const [singlePort, setSinglePort] = useState<number>(80);
  const [singleDuration, setSingleDuration] = useState<number>(120);
  const [singleFwdPackets, setSingleFwdPackets] = useState<number>(1420);
  const [singleBwdPackets, setSingleBwdPackets] = useState<number>(0);
  const [singleFwdBytes, setSingleFwdBytes] = useState<number>(980400);
  const [singleFlowBytesPerSec, setSingleFlowBytesPerSec] = useState<number>(8170000.0);
  const [singleSYN, setSingleSYN] = useState<number>(1);
  const [singleResult, setSingleResult] = useState<PredictionOutput | null>(null);
  const [singleLoading, setSingleLoading] = useState<boolean>(false);

  const fallbackSampleAttacks = [
    { id: 1, port: 80, duration: 14200, bytes: 948200, packets: 1420, prediction: 'ATTACK', probability: 0.999, threat: 'DoS Hulk Volumetric', risk: 99.9, severity: 'CRITICAL' },
    { id: 2, port: 443, duration: 450000, bytes: 14200, packets: 18, prediction: 'BENIGN', probability: 0.001, threat: 'Normal HTTPS Flow', risk: 0.1, severity: 'LOW' },
    { id: 3, port: 22, duration: 8500, bytes: 2400, packets: 12, prediction: 'ATTACK', probability: 0.985, threat: 'SSH-Patator Brute Force', risk: 98.5, severity: 'CRITICAL' },
    { id: 4, port: 53, duration: 12000, bytes: 148, packets: 2, prediction: 'BENIGN', probability: 0.002, threat: 'DNS Query Response', risk: 0.2, severity: 'LOW' },
    { id: 5, port: 445, duration: 4200, bytes: 320, packets: 4, prediction: 'ATTACK', probability: 0.962, threat: 'PortScan Probe', risk: 96.2, severity: 'HIGH' }
  ];

  const handleFileUpload = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (file) {
      setSelectedFile(file);
      setFileName(file.name);
      setPredictions(null);
      setApiError(null);
      showToast('File Loaded', `${file.name} ready for model inference.`, 'info');
    }
  };

  const handleRunAnalysis = async () => {
    setAnalyzing(true);
    setApiError(null);

    if (selectedFile) {
      try {
        const result: CsvPredictionResult = await api.predictCsv(selectedFile, selectedModel);
        setPredictions(result.predictions);
        setIsRealInference(true);
        showToast('Inference Complete', `Processed ${result.total_flows} flows with ${selectedModel.toUpperCase()}.`, 'success');
      } catch (err: any) {
        setApiError(`Live API inference unavailable: ${err.message}. Displaying local demo simulation.`);
        setPredictions(fallbackSampleAttacks);
        setIsRealInference(false);
        showToast('Fallback Demo', 'API offline, displaying verified sample predictions.', 'warning');
      } finally {
        setAnalyzing(false);
      }
    } else {
      setTimeout(() => {
        setPredictions(fallbackSampleAttacks);
        setIsRealInference(false);
        setAnalyzing(false);
        showToast('Demo Loaded', 'Loaded 5 sample attack classifications.', 'info');
      }, 600);
    }
  };

  const loadSampleData = () => {
    try {
      const sampleBlob = new Blob([SAMPLE_ATTACK_CSV_TEXT], { type: 'text/csv' });
      const sampleFile = new File([sampleBlob], 'sample_attack_flows.csv', { type: 'text/csv' });
      setSelectedFile(sampleFile);
      setFileName('sample_attack_flows.csv');
      setPredictions(null);
      setApiError(null);
      showToast('Sample Attack CSV Loaded', 'Preloaded 10 genuine attack flows from CIC-IDS2017.', 'info');
    } catch {
      setFileName('sample_attack_flows.csv');
      setSelectedFile(null);
      setPredictions(fallbackSampleAttacks);
      setIsRealInference(false);
      showToast('Sample Attacks Ready', 'Loaded demo attack records.', 'info');
    }
  };

  const applyPreset = (preset: 'ddos' | 'benign' | 'portscan') => {
    if (preset === 'ddos') {
      setSinglePort(80);
      setSingleDuration(1293792);
      setSingleFwdPackets(3);
      setSingleBwdPackets(7);
      setSingleFwdBytes(26);
      setSingleFlowBytesPerSec(8991.4);
      setSingleSYN(0);
    } else if (preset === 'benign') {
      setSinglePort(443);
      setSingleDuration(450000);
      setSingleFwdPackets(18);
      setSingleBwdPackets(14);
      setSingleFwdBytes(14200);
      setSingleFlowBytesPerSec(31555.0);
      setSingleSYN(0);
    } else if (preset === 'portscan') {
      setSinglePort(22);
      setSingleDuration(120);
      setSingleFwdPackets(1);
      setSingleBwdPackets(0);
      setSingleFwdBytes(0);
      setSingleFlowBytesPerSec(0.0);
      setSingleSYN(1);
    }
    setSingleResult(null);
    setApiError(null);
  };

  const handleSinglePredict = async () => {
    setSingleLoading(true);
    setApiError(null);
    try {
      const features: Record<string, any> = {
        'Destination Port': Number(singlePort),
        'Flow Duration': Number(singleDuration),
        'Total Fwd Packets': Number(singleFwdPackets),
        'Total Backward Packets': Number(singleBwdPackets),
        'Total Length of Fwd Packets': Number(singleFwdBytes),
        'Flow Bytes/s': Number(singleFlowBytesPerSec),
        'SYN Flag Count': Number(singleSYN)
      };

      const res = await api.predictSingle(features, selectedModel);
      setSingleResult(res);
      showToast('Flow Classified', `Classified as ${res.prediction} (${res.confidence ? (res.confidence * 100).toFixed(1) : 0}% conf).`, res.is_attack ? 'error' : 'success');
    } catch (err: any) {
      setApiError(`API inference error: ${err.message}`);
      showToast('Inference Error', err.message, 'error');
    } finally {
      setSingleLoading(false);
    }
  };

  const exportJson = () => {
    if (!predictions) return;
    const blob = new Blob([JSON.stringify(predictions, null, 2)], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `sentinel_predictions_${selectedModel}.json`;
    a.click();
    URL.revokeObjectURL(url);
    showToast('Export Complete', `Saved ${predictions.length} predictions to JSON.`, 'info');
  };

  return (
    <div className="space-y-6 animate-in fade-in duration-200">
      {/* Header */}
      <div className="p-5 flex flex-col sm:flex-row sm:items-center justify-between gap-4 bg-[#111625] border border-[#1F263D] rounded-xl shadow-lg">
        <div>
          <div className="flex items-center gap-2.5">
            <h1 className="text-xl font-bold tracking-tight text-white">
              Predictive inference lab
            </h1>
            <Badge label="INFERENCE CONSOLE" variant="info" size="sm" />
          </div>
          <p className="text-xs text-slate-400 mt-1">
            Execute real-time model inference via FastAPI backend using trained ML artifacts (XGBoost, Random Forest, Logistic Regression).
          </p>
        </div>

        {/* Tab Selector */}
        <div className="flex items-center gap-1.5 bg-[#0D111D] p-1 rounded-lg border border-[#1F263D] text-xs">
          <button
            onClick={() => setActiveTab('csv')}
            className={`px-3 py-1.5 rounded-md font-semibold transition-all ${
              activeTab === 'csv'
                ? 'bg-primary text-white shadow-sm'
                : 'text-slate-400 hover:text-white'
            }`}
          >
            CSV Batch Scoring
          </button>
          <button
            onClick={() => setActiveTab('single')}
            className={`px-3 py-1.5 rounded-md font-semibold transition-all ${
              activeTab === 'single'
                ? 'bg-primary text-white shadow-sm'
                : 'text-slate-400 hover:text-white'
            }`}
          >
            Single Flow Tester
          </button>
        </div>
      </div>

      {apiError && (
        <div className="p-4 rounded-xl bg-amber-950/40 border border-amber-600/60 flex items-start gap-3">
          <AlertTriangle className="w-5 h-5 text-amber-400 shrink-0 mt-0.5" />
          <div className="text-xs text-amber-300 leading-relaxed">
            {apiError}
          </div>
        </div>
      )}

      {activeTab === 'csv' ? (
        /* CSV Upload Mode */
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          <div className="md:col-span-2 p-8 rounded-xl bg-[#111625] border-2 border-dashed border-[#1F263D] hover:border-primary transition-colors flex flex-col items-center justify-center text-center space-y-4 shadow-lg">
            <div className="w-12 h-12 rounded-xl bg-primary/20 text-[#a59bfb] flex items-center justify-center shadow-sm">
              <Upload className="w-6 h-6" />
            </div>
            <div>
              <div className="text-sm font-bold text-white">
                Select or drag & drop network traffic CSV
              </div>
              <p className="text-xs text-slate-400 mt-1">
                Supports CICFlowMeter standard 79-column flow outputs
              </p>
            </div>

            <div className="flex items-center gap-3">
              <label className="cursor-pointer px-4 py-2 rounded-lg bg-primary hover:bg-primary-hover text-white font-semibold text-xs transition-colors shadow-lg">
                Browse CSV Files
                <input type="file" accept=".csv" onChange={handleFileUpload} className="hidden" />
              </label>
              <button
                onClick={loadSampleData}
                className="px-4 py-2 rounded-lg border border-[#1F263D] text-slate-300 hover:bg-[#161D31] font-semibold text-xs transition-colors"
              >
                Load Sample Attack CSV
              </button>
            </div>

            {fileName && (
              <div className="flex items-center gap-2 text-xs font-mono text-[#a59bfb] bg-primary/20 border border-primary/30 px-3 py-1.5 rounded-md font-semibold">
                <FileCheck className="w-4 h-4" />
                <span>Loaded: {fileName}</span>
              </div>
            )}
          </div>

          {/* Model Config & Action Card */}
          <div className="p-5 flex flex-col justify-between space-y-4 bg-[#111625] border border-[#1F263D] rounded-xl shadow-lg">
            <div className="space-y-3">
              <h2 className="text-sm font-bold text-white">Classifier engine selection</h2>
              <div className="space-y-2">
                <label className="text-xs text-slate-400 block font-medium">Model Architecture:</label>
                <select
                  value={selectedModel}
                  onChange={(e) => setSelectedModel(e.target.value)}
                  className="w-full bg-[#0D111D] border border-[#1F263D] rounded-lg px-3 py-2 text-xs text-white font-mono focus:outline-none focus:border-primary"
                >
                  <option value="xgboost">XGBoost (Champion - 99.8% F1)</option>
                  <option value="randomforest">Random Forest (99.6% F1)</option>
                  <option value="logisticregression">Logistic Regression (75.4% Acc)</option>
                </select>
              </div>

              <div className="space-y-2 pt-2 text-xs text-slate-300">
                <div className="flex justify-between">
                  <span className="text-slate-400">Backend Endpoint:</span>
                  <span className="font-mono text-[#a59bfb] font-semibold">POST /api/predict/csv</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-slate-400">Input Features:</span>
                  <span className="font-mono text-emerald-400 font-semibold">69 Sanitized Features</span>
                </div>
              </div>
            </div>

            <button
              onClick={handleRunAnalysis}
              disabled={!fileName || analyzing}
              className={`w-full py-2.5 rounded-lg text-xs font-semibold flex items-center justify-center gap-2 transition-all ${
                fileName && !analyzing
                  ? 'bg-primary hover:bg-primary-hover text-white shadow-lg'
                  : 'bg-[#0D111D] text-slate-500 border border-[#1F263D] cursor-not-allowed'
              }`}
            >
              {analyzing ? (
                <>
                  <RefreshCw className="w-4 h-4 animate-spin text-white" />
                  <span>Executing Model Inference...</span>
                </>
              ) : (
                <>
                  <span>Run Flow Classification</span>
                  <ArrowRight className="w-4 h-4" />
                </>
              )}
            </button>
          </div>
        </div>
      ) : (
        /* Single Flow Parameter Tester */
        <div className="p-6 space-y-6 bg-[#111625] border border-[#1F263D] rounded-xl shadow-lg">
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 border-b border-[#1F263D] pb-4">
            <div>
              <h2 className="text-sm font-bold text-white">Interactive single-flow tester</h2>
              <p className="text-xs text-slate-400">Tweak raw flow parameters and evaluate against the active model.</p>
            </div>
            <div className="flex items-center gap-2">
              <span className="text-xs text-slate-400 font-mono">Model:</span>
              <select
                value={selectedModel}
                onChange={(e) => setSelectedModel(e.target.value)}
                className="bg-[#0D111D] border border-[#1F263D] rounded-lg px-2.5 py-1 text-xs text-white font-mono"
              >
                <option value="xgboost">XGBoost</option>
                <option value="randomforest">Random Forest</option>
                <option value="logisticregression">Logistic Regression</option>
              </select>
            </div>
          </div>

          {/* Quick Flow Presets */}
          <div className="flex items-center gap-2 text-xs flex-wrap">
            <span className="text-slate-400 font-medium">Load Presets:</span>
            <button
              onClick={() => applyPreset('ddos')}
              className="px-3 py-1 rounded-md bg-critical/20 text-critical border border-critical/40 font-semibold transition-colors"
            >
              DoS Hulk Attack Flow
            </button>
            <button
              onClick={() => applyPreset('benign')}
              className="px-3 py-1 rounded-md bg-success/20 text-emerald-400 border border-success/40 font-semibold transition-colors"
            >
              Benign HTTPS Flow
            </button>
            <button
              onClick={() => applyPreset('portscan')}
              className="px-3 py-1 rounded-md bg-warning/20 text-amber-400 border border-warning/40 font-semibold transition-colors"
            >
              PortScan SYN Probe
            </button>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4 text-xs font-mono">
            <div className="space-y-1">
              <label className="text-slate-400 font-sans">Destination Port:</label>
              <input
                type="number"
                value={singlePort}
                onChange={(e) => setSinglePort(Number(e.target.value))}
                className="w-full bg-[#0D111D] border border-[#1F263D] rounded-lg px-3 py-2 text-white"
              />
            </div>
            <div className="space-y-1">
              <label className="text-slate-400 font-sans">Flow Duration (μs):</label>
              <input
                type="number"
                value={singleDuration}
                onChange={(e) => setSingleDuration(Number(e.target.value))}
                className="w-full bg-[#0D111D] border border-[#1F263D] rounded-lg px-3 py-2 text-white"
              />
            </div>
            <div className="space-y-1">
              <label className="text-slate-400 font-sans">Total Fwd Packets:</label>
              <input
                type="number"
                value={singleFwdPackets}
                onChange={(e) => setSingleFwdPackets(Number(e.target.value))}
                className="w-full bg-[#0D111D] border border-[#1F263D] rounded-lg px-3 py-2 text-white"
              />
            </div>
            <div className="space-y-1">
              <label className="text-slate-400 font-sans">Total Backward Packets:</label>
              <input
                type="number"
                value={singleBwdPackets}
                onChange={(e) => setSingleBwdPackets(Number(e.target.value))}
                className="w-full bg-[#0D111D] border border-[#1F263D] rounded-lg px-3 py-2 text-white"
              />
            </div>
            <div className="space-y-1">
              <label className="text-slate-400 font-sans">Fwd Packet Bytes Total:</label>
              <input
                type="number"
                value={singleFwdBytes}
                onChange={(e) => setSingleFwdBytes(Number(e.target.value))}
                className="w-full bg-[#0D111D] border border-[#1F263D] rounded-lg px-3 py-2 text-white"
              />
            </div>
            <div className="space-y-1">
              <label className="text-slate-400 font-sans">Flow Bytes / Sec:</label>
              <input
                type="number"
                value={singleFlowBytesPerSec}
                onChange={(e) => setSingleFlowBytesPerSec(Number(e.target.value))}
                className="w-full bg-[#0D111D] border border-[#1F263D] rounded-lg px-3 py-2 text-white"
              />
            </div>
            <div className="space-y-1">
              <label className="text-slate-400 font-sans">SYN Flag Count (0 or 1):</label>
              <input
                type="number"
                value={singleSYN}
                onChange={(e) => setSingleSYN(Number(e.target.value))}
                className="w-full bg-[#0D111D] border border-[#1F263D] rounded-lg px-3 py-2 text-white"
              />
            </div>
            <div className="flex items-end">
              <button
                onClick={handleSinglePredict}
                disabled={singleLoading}
                className="w-full py-2 bg-primary hover:bg-primary-hover text-white rounded-lg font-sans font-semibold text-xs transition-all shadow-lg flex items-center justify-center gap-1.5"
              >
                {singleLoading ? <RefreshCw className="w-3.5 h-3.5 animate-spin" /> : <Cpu className="w-3.5 h-3.5" />}
                <span>Predict Flow</span>
              </button>
            </div>
          </div>

          {singleResult && (
            <div className="p-4 rounded-xl bg-[#0D111D] border border-[#1F263D] space-y-3">
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-2">
                  <span className="text-xs text-slate-400 font-mono">Prediction Output:</span>
                  <span className={`text-base font-bold ${singleResult.is_attack ? 'text-critical' : 'text-emerald-400'}`}>
                    {singleResult.prediction}
                  </span>
                  <Badge label={singleResult.severity} variant={singleResult.severity} size="sm" />
                </div>
                <span className="text-xs text-slate-400 font-mono">{singleResult.timestamp}</span>
              </div>

              <div className="grid grid-cols-3 gap-4 text-xs font-mono pt-2 border-t border-[#1F263D]">
                <div>
                  <span className="text-slate-400 block text-[10px] font-sans">Classification Confidence:</span>
                  <span className="text-[#a59bfb] font-bold text-sm">{(singleResult.confidence * 100).toFixed(2)}%</span>
                </div>
                <div>
                  <span className="text-slate-400 block text-[10px] font-sans">Attack Probability:</span>
                  <span className="text-critical font-bold text-sm">{(singleResult.attack_probability * 100).toFixed(2)}%</span>
                </div>
                <div>
                  <span className="text-slate-400 block text-[10px] font-sans">Risk Score:</span>
                  <span className="text-amber-400 font-bold text-sm">{singleResult.risk_score} / 100</span>
                </div>
              </div>
            </div>
          )}
        </div>
      )}

      {/* Predictions Results Table */}
      {predictions && (
        <div className="overflow-hidden space-y-4 p-5 bg-[#111625] border border-[#1F263D] rounded-xl shadow-lg">
          <div className="flex items-center justify-between">
            <div>
              <div className="flex items-center gap-2">
                <h2 className="text-sm font-bold text-white">
                  Model inference results ({predictions.length} flows)
                </h2>
                {isRealInference ? (
                  <Badge label="REAL INFERENCE" variant="info" size="sm" />
                ) : (
                  <Badge label="DEMO SIMULATION" variant="neutral" size="sm" />
                )}
              </div>
              <p className="text-xs text-slate-400">Classified using {selectedModel.toUpperCase()} via FastAPI inference engine</p>
            </div>
            <button
              onClick={exportJson}
              className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg border border-[#1F263D] text-slate-300 hover:bg-[#161D31] text-xs font-semibold transition-colors"
            >
              <Download className="w-3.5 h-3.5 text-primary" />
              <span>Export JSON</span>
            </button>
          </div>

          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs font-mono">
              <thead className="bg-[#0D111D] text-slate-400 uppercase text-[11px] border-b border-[#1F263D]">
                <tr>
                  <th className="py-2.5 px-3">Flow #</th>
                  <th className="py-2.5 px-3">Port</th>
                  <th className="py-2.5 px-3">Duration</th>
                  <th className="py-2.5 px-3">Classification</th>
                  <th className="py-2.5 px-3">Probability</th>
                  <th className="py-2.5 px-3">Risk Score</th>
                  <th className="py-2.5 px-3">Severity</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-[#1F263D]">
                {predictions.map((p, idx) => (
                  <tr key={p.id || idx} className="hover:bg-[#161D31] transition-colors">
                    <td className="py-2.5 px-3 text-slate-400">#{p.id || idx + 1}</td>
                    <td className="py-2.5 px-3 text-[#a59bfb] font-bold">:{p.port ?? 80}</td>
                    <td className="py-2.5 px-3 text-slate-400">{p.duration ? `${p.duration.toLocaleString()} μs` : '—'}</td>
                    <td className="py-2.5 px-3">
                      <span className={`font-bold flex items-center gap-1.5 ${p.is_attack || p.prediction === 'ATTACK' ? 'text-critical' : 'text-emerald-400'}`}>
                        {p.is_attack || p.prediction === 'ATTACK' ? <ShieldAlert className="w-3 h-3" /> : <ShieldCheck className="w-3 h-3" />}
                        {p.prediction}
                      </span>
                    </td>
                    <td className="py-2.5 px-3 font-mono text-white">
                      {((p.attack_probability ?? p.probability ?? 0) * 100).toFixed(1)}%
                    </td>
                    <td className="py-2.5 px-3 font-bold text-critical">{p.risk_score ?? p.risk}%</td>
                    <td className="py-2.5 px-3"><Badge label={p.severity} variant={p.severity} size="sm" /></td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  );
};
