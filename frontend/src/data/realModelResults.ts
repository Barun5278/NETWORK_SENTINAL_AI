// REAL MODEL RESULTS from Milestone 3 Training on held-out 22,584 test flows
import { ModelMetricData } from '../types';

export const REAL_MODEL_RESULTS: Record<string, ModelMetricData> = {
  LogisticRegression: {
    modelName: 'Logistic Regression',
    accuracy: 0.7545,
    precision: 0.4315,
    recall: 0.5275,
    f1Score: 0.4747,
    f1Macro: 0.6573,
    f1Weighted: 0.7631,
    fpr: 0.1850,
    rocAuc: 0.7426,
    sampleCount: 22584,
    confusionMatrix: [
      [14535, 3300],
      [2244, 2505]
    ]
  },
  RandomForest: {
    modelName: 'Random Forest',
    accuracy: 0.9967,
    precision: 0.9958,
    recall: 0.9884,
    f1Score: 0.9921,
    f1Macro: 0.9950,
    f1Weighted: 0.9967,
    fpr: 0.0011,
    rocAuc: 0.9998,
    sampleCount: 22584,
    confusionMatrix: [
      [17815, 20],
      [55, 4694]
    ]
  },
  XGBoost: {
    modelName: 'XGBoost (Production Champion)',
    accuracy: 0.9980,
    precision: 0.9945,
    recall: 0.9960,
    f1Score: 0.9953,
    f1Macro: 0.9970,
    f1Weighted: 0.9980,
    fpr: 0.0015,
    rocAuc: 0.9999,
    sampleCount: 22584,
    confusionMatrix: [
      [17809, 26],
      [19, 4730]
    ]
  }
};

export const FEATURE_METADATA = {
  activeFeaturesCount: 69,
  droppedFeaturesCount: 9,
  totalDatasetRows: 2830743,
  evaluatedSplitSize: 22584,
  prunedFeatures: [
    'Bwd PSH Flags (zero variance)',
    'Fwd URG Flags (zero variance)',
    'Bwd URG Flags (zero variance)',
    'CWE Flag Count (zero variance)',
    'ECE Flag Count (zero variance)',
    'Fwd Avg Bytes/Bulk (zero variance)',
    'Fwd Avg Packets/Bulk (zero variance)',
    'Fwd Avg Bulk Rate (zero variance)',
    'Fwd Header Length.1 (identical duplicate)'
  ]
};
