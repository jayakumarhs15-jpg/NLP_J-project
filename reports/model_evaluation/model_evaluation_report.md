# SmartFarm 360 - ML Model Evaluation Report

> **Disclaimer**: All evaluation metrics reported below were computed on partitioned synthetic datasets. Synthetic metrics serve for pipeline verification and baseline demonstration, and do not represent field validation on physical crop environments.

## Summary of Trained Models

| Module | Target Feature | Model Architecture | Metric | Value |
|---|---|---|---|---|
| Crop Loss | `risk_level` | Random Forest Classifier | Accuracy | 99.84% |
| Storage | `spoilage_risk` | Random Forest Classifier | Accuracy | 95.00% |
| Storage | `remaining_days` | Random Forest Regressor | RMSE (Days) | 0.36 |
| Equipment | `failure_probability` | Random Forest Classifier | Accuracy | 99.84% |
| Water Quality | `water_quality_category` | Random Forest Classifier | Accuracy | 99.84% |
| Water Quality | `crop_specific_risk` | Random Forest Classifier | Accuracy | 99.84% |
| Labour | `allocation_status` | Random Forest Classifier | Accuracy | 99.22% |
| Waste-to-Value | `recommended_utilization` | Random Forest Classifier | Accuracy | 100.00% |

## Module Details

### Crop Loss
```json
{
  "model_type": "RandomForestClassifier",
  "target": "risk_level",
  "accuracy": 0.9984,
  "test_samples": 640,
  "classes": [
    "Critical",
    "High",
    "Low",
    "Medium"
  ],
  "note": "Trained on synthetic dataset with realistic damage and farm area distributions."
}
```

### Storage
```json
{
  "classification": {
    "model": "RandomForestClassifier",
    "target": "spoilage_risk",
    "accuracy": 0.95
  },
  "regression": {
    "model": "RandomForestRegressor",
    "target": "estimated_remaining_storage_days",
    "rmse": 0.3567,
    "r2_score": 1.0
  },
  "note": "Evaluates cumulative temperature-humidity exposure against crop thresholds."
}
```

### Equipment
```json
{
  "anomaly_detector": "IsolationForest (contamination=0.08)",
  "classifier": {
    "model": "RandomForestClassifier",
    "target": "failure_probability_label",
    "accuracy": 0.9984
  },
  "note": "Predicts operational breakdown risk based on operating hours and sensor deviations."
}
```

### Water Quality
```json
{
  "water_quality_category": {
    "model": "RandomForestClassifier",
    "accuracy": 0.9984
  },
  "crop_specific_risk": {
    "model": "RandomForestClassifier",
    "accuracy": 0.9984
  },
  "note": "Evaluates pH, EC, TDS and sodium against agronomic water standards."
}
```

### Labour
```json
{
  "model": "RandomForestClassifier",
  "target": "allocation_status",
  "accuracy": 0.9922,
  "note": "Feasibility classifier before running greedy or linear optimization assignment."
}
```

### Waste
```json
{
  "model": "RandomForestClassifier",
  "target": "recommended_utilization",
  "accuracy": 1.0,
  "note": "Recommends initial valorization path before multi-objective criteria ranking."
}
```

