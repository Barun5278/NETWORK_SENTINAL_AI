// Centralized SentinelAI API Client Service

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000';

export interface HealthStatus {
  status: 'healthy' | 'degraded' | 'offline';
  version: string;
  active_champion: string;
  models_loaded: Record<string, boolean>;
  features_count: number;
  dataset_available: boolean;
}

export interface ModelDetail {
  id: string;
  name: string;
  type: string;
  loaded: boolean;
  is_champion: boolean;
  features_required: number;
  description: string;
  accuracy?: number;
  f1_score?: number;
  fpr?: number;
  roc_auc?: number;
}

export interface ModelsData {
  models: ModelDetail[];
  champion: string;
  total_features: number;
}

export interface MetricsData {
  models: Record<string, any>;
  summary_table: Array<Record<string, any>>;
  features_metadata: {
    num_features: number;
    dropped_features: Record<string, string>;
    feature_names: string[];
  };
}

export interface PredictionOutput {
  prediction: string;
  is_attack: boolean;
  confidence: number;
  attack_probability: number;
  risk_score: number;
  severity: 'LOW' | 'MEDIUM' | 'HIGH' | 'CRITICAL';
  model_name: string;
  timestamp: string;
}

export interface CsvPredictionResult {
  filename: string;
  model_name: string;
  total_flows: number;
  attack_count: number;
  benign_count: number;
  attack_ratio: number;
  severity_breakdown: Record<string, number>;
  predictions: Array<{
    id: number;
    prediction: string;
    is_attack: boolean;
    attack_probability: number;
    risk_score: number;
    severity: 'LOW' | 'MEDIUM' | 'HIGH' | 'CRITICAL';
    port?: number | null;
    duration?: number | null;
  }>;
  timestamp: string;
}

export interface ForecastHealthData {
  status: string;
  model_version: string;
  champion_model: string;
  available_models: string[];
  is_simulation_testbed: boolean;
  provenance_mode?: string;
  dataset_name: string;
  lookback_window_steps: number;
  window_duration_seconds: number;
  forecast_horizon_seconds: number;
}

export interface TemporalBenchmarkMetric {
  model_name: string;
  volume_mae: number;
  volume_rmse: number;
  threat_precision: number;
  threat_recall: number;
  threat_f1: number;
  threat_pr_auc: number;
  threat_roc_auc: number;
  onset_transitions_detected: string;
  lead_time_seconds: number;
  mae_improvement_pct?: number;
  confusion_matrix: number[][];
}

export interface TemporalBenchmarkData {
  provenance: string;
  is_synthetic_testbed: boolean;
  provenance_mode?: string;
  total_test_windows: number;
  window_duration_seconds: number;
  models: TemporalBenchmarkMetric[];
  champion_architecture: string;
  lead_time_summary: string;
}

export interface ForecastPredictionData {
  model_name: string;
  horizon_steps: number;
  lead_time_seconds: number;
  predicted_attack_volume: number;
  predicted_threat_probability: number;
  is_threat_alert: boolean;
  risk_level: 'LOW' | 'MEDIUM' | 'HIGH' | 'CRITICAL';
  timestamp: string;
  is_simulation: boolean;
  provenance_mode?: string;
}

export const api = {
  async getHealth(): Promise<HealthStatus> {
    const res = await fetch(`${API_BASE_URL}/api/health`);
    if (!res.ok) throw new Error(`Health check failed: HTTP ${res.status}`);
    return res.json();
  },

  async getModels(): Promise<ModelsData> {
    const res = await fetch(`${API_BASE_URL}/api/models`);
    if (!res.ok) throw new Error(`Models query failed: HTTP ${res.status}`);
    return res.json();
  },

  async getMetrics(): Promise<MetricsData> {
    const res = await fetch(`${API_BASE_URL}/api/metrics`);
    if (!res.ok) throw new Error(`Metrics query failed: HTTP ${res.status}`);
    return res.json();
  },

  async predictSingle(features: Record<string, any>, modelName: string = 'xgboost'): Promise<PredictionOutput> {
    const res = await fetch(`${API_BASE_URL}/api/predict?model_name=${encodeURIComponent(modelName)}`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ features, model_name: modelName })
    });
    if (!res.ok) {
      const errorData = await res.json().catch(() => ({ detail: 'Prediction error' }));
      throw new Error(errorData.detail || `Prediction failed: HTTP ${res.status}`);
    }
    return res.json();
  },

  async predictCsv(file: File, modelName: string = 'xgboost'): Promise<CsvPredictionResult> {
    const formData = new FormData();
    formData.append('file', file);
    formData.append('model_name', modelName);

    const res = await fetch(`${API_BASE_URL}/api/predict/csv`, {
      method: 'POST',
      body: formData
    });
    if (!res.ok) {
      const errorData = await res.json().catch(() => ({ detail: 'CSV inference failed' }));
      throw new Error(errorData.detail || `CSV inference failed: HTTP ${res.status}`);
    }
    return res.json();
  },

  async getForecastHealth(): Promise<ForecastHealthData> {
    const res = await fetch(`${API_BASE_URL}/api/forecast/health`);
    if (!res.ok) throw new Error(`Forecast health check failed: HTTP ${res.status}`);
    return res.json();
  },

  async getForecastBenchmark(): Promise<TemporalBenchmarkData> {
    const res = await fetch(`${API_BASE_URL}/api/forecast/benchmark`);
    if (!res.ok) throw new Error(`Forecast benchmark query failed: HTTP ${res.status}`);
    return res.json();
  },

  async predictForecast(history: any[], horizonSteps: number = 1): Promise<ForecastPredictionData> {
    const res = await fetch(`${API_BASE_URL}/api/forecast/predict`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ history, horizon_steps: horizonSteps })
    });
    if (!res.ok) {
      const errorData = await res.json().catch(() => ({ detail: 'Forecast prediction failed' }));
      throw new Error(errorData.detail || `Forecast prediction failed: HTTP ${res.status}`);
    }
    return res.json();
  }
};
