// Centralized Mock Data for SOC Visualizations and Real-time Demonstration
import { AlertItem, NetworkFlowItem } from '../types';

export const MOCK_TRAFFIC_TIMELINE = [
  { time: '14:00', totalFlows: 1420, benignFlows: 1390, attackFlows: 30, byteRateKb: 540 },
  { time: '14:05', totalFlows: 1580, benignFlows: 1510, attackFlows: 70, byteRateKb: 610 },
  { time: '14:10', totalFlows: 1820, benignFlows: 1620, attackFlows: 200, byteRateKb: 890 },
  { time: '14:15', totalFlows: 2940, benignFlows: 1710, attackFlows: 1230, byteRateKb: 1840 },
  { time: '14:20', totalFlows: 4120, benignFlows: 1800, attackFlows: 2320, byteRateKb: 3450 },
  { time: '14:25', totalFlows: 3680, benignFlows: 1750, attackFlows: 1930, byteRateKb: 2890 },
  { time: '14:30', totalFlows: 2100, benignFlows: 1680, attackFlows: 420, byteRateKb: 1120 },
  { time: '14:35', totalFlows: 1750, benignFlows: 1650, attackFlows: 100, byteRateKb: 720 },
  { time: '14:40', totalFlows: 1590, benignFlows: 1540, attackFlows: 50, byteRateKb: 630 },
  { time: '14:45', totalFlows: 1620, benignFlows: 1580, attackFlows: 40, byteRateKb: 590 },
  { time: '14:50', totalFlows: 1490, benignFlows: 1460, attackFlows: 30, byteRateKb: 560 },
  { time: '14:55', totalFlows: 1520, benignFlows: 1480, attackFlows: 40, byteRateKb: 580 },
];

export const MOCK_ATTACK_DISTRIBUTION = [
  { name: 'DoS Hulk', count: 14250, share: 44.5, color: '#ef4444' },
  { name: 'PortScan', count: 8920, share: 27.8, color: '#f97316' },
  { name: 'DDoS LOIC', count: 6410, share: 20.0, color: '#eab308' },
  { name: 'FTP/SSH Patator', count: 1820, share: 5.7, color: '#06b6d4' },
  { name: 'Web Attacks', count: 580, share: 1.8, color: '#a855f7' },
  { name: 'Botnet / Others', count: 70, share: 0.2, color: '#ec4899' },
];

export const MOCK_ALERTS: AlertItem[] = [
  {
    id: 'ALT-9821',
    timestamp: '2026-11-18 14:54:12',
    sourceIp: '192.168.10.50',
    destinationIp: '172.16.0.1',
    destinationPort: 80,
    threatType: 'DoS Hulk Volumetric Flood',
    severity: 'CRITICAL',
    confidence: 0.998,
    riskScore: 98.4,
    status: 'NEW',
    mitreTactic: 'Impact (T1498.001)'
  },
  {
    id: 'ALT-9820',
    timestamp: '2026-11-18 14:53:45',
    sourceIp: '172.16.0.12',
    destinationIp: '192.168.10.8',
    destinationPort: 22,
    threatType: 'SSH-Patator Brute Force',
    severity: 'HIGH',
    confidence: 0.985,
    riskScore: 84.2,
    status: 'INVESTIGATING',
    mitreTactic: 'Credential Access (T1110.001)'
  },
  {
    id: 'ALT-9819',
    timestamp: '2026-11-18 14:51:10',
    sourceIp: '192.168.10.15',
    destinationIp: '172.16.0.5',
    destinationPort: 445,
    threatType: 'PortScan Reconnaissance Sweep',
    severity: 'MEDIUM',
    confidence: 0.962,
    riskScore: 62.5,
    status: 'INVESTIGATING',
    mitreTactic: 'Reconnaissance (T1595.001)'
  },
  {
    id: 'ALT-9818',
    timestamp: '2026-11-18 14:48:02',
    sourceIp: '192.168.10.99',
    destinationIp: '192.168.10.1',
    destinationPort: 8080,
    threatType: 'Web Attack - SQL Injection',
    severity: 'CRITICAL',
    confidence: 0.991,
    riskScore: 96.0,
    status: 'MITIGATED',
    mitreTactic: 'Initial Access (T1190)'
  },
  {
    id: 'ALT-9817',
    timestamp: '2026-11-18 14:42:31',
    sourceIp: '172.16.0.88',
    destinationIp: '192.168.10.25',
    destinationPort: 21,
    threatType: 'FTP-Patator Password Spray',
    severity: 'MEDIUM',
    confidence: 0.944,
    riskScore: 58.0,
    status: 'DISMISSED',
    mitreTactic: 'Credential Access (T1110.003)'
  },
  {
    id: 'ALT-9816',
    timestamp: '2026-11-18 14:39:19',
    sourceIp: '192.168.10.14',
    destinationIp: '172.16.0.2',
    destinationPort: 443,
    threatType: 'Heartbleed Memory Disclosure',
    severity: 'HIGH',
    confidence: 0.978,
    riskScore: 89.0,
    status: 'MITIGATED',
    mitreTactic: 'Exploitation (T1068)'
  }
];

export const MOCK_RECENT_FLOWS: NetworkFlowItem[] = [
  { id: 'FLW-001', timestamp: '14:55:01', srcIp: '192.168.10.50', dstIp: '172.16.0.1', port: 80, protocol: 'TCP', packetCount: 1420, byteCount: 980400, durationMs: 120, status: 'ATTACK', attackType: 'DoS Hulk', riskScore: 99.4 },
  { id: 'FLW-002', timestamp: '14:55:00', srcIp: '192.168.10.14', dstIp: '172.16.0.2', port: 443, protocol: 'TCP', packetCount: 24, byteCount: 15420, durationMs: 450, status: 'BENIGN', riskScore: 1.2 },
  { id: 'FLW-003', timestamp: '14:54:58', srcIp: '172.16.0.12', dstIp: '192.168.10.8', port: 22, protocol: 'TCP', packetCount: 18, byteCount: 2400, durationMs: 85, status: 'ATTACK', attackType: 'SSH-Patator', riskScore: 88.5 },
  { id: 'FLW-004', timestamp: '14:54:55', srcIp: '192.168.10.9', dstIp: '8.8.8.8', port: 53, protocol: 'UDP', packetCount: 2, byteCount: 148, durationMs: 12, status: 'BENIGN', riskScore: 0.4 },
  { id: 'FLW-005', timestamp: '14:54:50', srcIp: '192.168.10.15', dstIp: '172.16.0.5', port: 445, protocol: 'TCP', packetCount: 4, byteCount: 260, durationMs: 4, status: 'ATTACK', attackType: 'PortScan', riskScore: 68.0 },
  { id: 'FLW-006', timestamp: '14:54:48', srcIp: '192.168.10.101', dstIp: '172.16.0.1', port: 443, protocol: 'TCP', packetCount: 88, byteCount: 42000, durationMs: 980, status: 'BENIGN', riskScore: 2.1 },
  { id: 'FLW-007', timestamp: '14:54:40', srcIp: '192.168.10.99', dstIp: '192.168.10.1', port: 8080, protocol: 'TCP', packetCount: 12, byteCount: 1820, durationMs: 65, status: 'ATTACK', attackType: 'Web Attack - SQLi', riskScore: 97.2 },
  { id: 'FLW-008', timestamp: '14:54:35', srcIp: '192.168.10.22', dstIp: '172.16.0.2', port: 80, protocol: 'TCP', packetCount: 15, byteCount: 3100, durationMs: 210, status: 'BENIGN', riskScore: 0.8 },
];

export const MOCK_FORECAST_TRAJECTORY = [
  { step: 'T - 60s', window: 'Historical', benignProb: 98, attackProb: 2, dominantThreat: 'None', networkStress: 14 },
  { step: 'T - 40s', window: 'Historical', benignProb: 95, attackProb: 5, dominantThreat: 'Reconnaissance', networkStress: 22 },
  { step: 'T - 20s', window: 'Historical', benignProb: 88, attackProb: 12, dominantThreat: 'PortScan', networkStress: 36 },
  { step: 'T (Now)', window: 'Current State', benignProb: 72, attackProb: 28, dominantThreat: 'PortScan / Probe', networkStress: 51 },
  { step: 'T + 10s', window: 'Forecast (+10s)', benignProb: 54, attackProb: 46, dominantThreat: 'SSH Credential Brute-Force', networkStress: 68 },
  { step: 'T + 30s', window: 'Forecast (+30s)', benignProb: 31, attackProb: 69, dominantThreat: 'Volumetric Flooding / DoS', networkStress: 84 },
  { step: 'T + 60s', window: 'Forecast (+60s)', benignProb: 16, attackProb: 84, dominantThreat: 'Infiltration / Lateral Exfil', networkStress: 93 },
  { step: 'T + 120s', window: 'Forecast (+2m)', benignProb: 9, attackProb: 91, dominantThreat: 'Service Disruption / Exhaustion', networkStress: 98 }
];
