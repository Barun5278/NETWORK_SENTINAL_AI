// Core Types for SentinelAI SOC Frontend

export type PageId = 
  | 'overview' 
  | 'network-monitor' 
  | 'threat-detection' 
  | 'attack-analysis' 
  | 'forecast-center' 
  | 'alert-center' 
  | 'model-performance' 
  | 'prediction-lab';

export type SeverityLevel = 'LOW' | 'MEDIUM' | 'HIGH' | 'CRITICAL';

export interface AlertItem {
  id: string;
  timestamp: string;
  sourceIp: string;
  destinationIp: string;
  destinationPort: number;
  threatType: string;
  severity: SeverityLevel;
  confidence: number;
  riskScore: number;
  status: 'NEW' | 'INVESTIGATING' | 'MITIGATED' | 'DISMISSED';
  mitreTactic: string;
}

export interface NetworkFlowItem {
  id: string;
  timestamp: string;
  srcIp: string;
  dstIp: string;
  port: number;
  protocol: 'TCP' | 'UDP' | 'ICMP';
  packetCount: number;
  byteCount: number;
  durationMs: number;
  status: 'BENIGN' | 'ATTACK';
  attackType?: string;
  riskScore: number;
}

export interface ModelMetricData {
  modelName: string;
  accuracy: number;
  precision: number;
  recall: number;
  f1Score: number;
  f1Macro: number;
  f1Weighted: number;
  fpr: number;
  rocAuc: number;
  confusionMatrix: number[][];
  sampleCount: number;
}
