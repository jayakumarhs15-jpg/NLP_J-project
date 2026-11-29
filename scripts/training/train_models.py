import sys, os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))

import json
import joblib
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor, IsolationForest
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import classification_report, mean_squared_error, r2_score, accuracy_score

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
DATA_DIR = os.path.join(BASE_DIR, "data", "synthetic")
MODELS_DIR = os.path.join(BASE_DIR, "models")
REPORTS_DIR = os.path.join(BASE_DIR, "reports", "model_evaluation")
os.makedirs(REPORTS_DIR, exist_ok=True)

eval_summary = {}

def train_crop_loss():
    print("Training Crop Loss models...")
    df = pd.read_csv(os.path.join(DATA_DIR, "crop_loss", "crop_loss_dataset.csv"))
    out_dir = os.path.join(MODELS_DIR, "crop_loss")
    os.makedirs(out_dir, exist_ok=True)

    features = ["crop_name", "crop_growth_stage", "affected_area_sqm", "total_farm_area_sqm", "damage_percentage"]
    cat_cols = ["crop_name", "crop_growth_stage"]
    
    encoders = {}
    X = df[features].copy()
    for col in cat_cols:
        le = LabelEncoder()
        X[col] = le.fit_transform(X[col].astype(str))
        encoders[col] = le
        
    y_risk = df["risk_level"]
    y_loss = df["estimated_loss_category"]
    
    le_risk = LabelEncoder()
    y_risk_enc = le_risk.fit_transform(y_risk)
    encoders["risk_level"] = le_risk
    
    X_train, X_test, y_train, y_test = train_test_split(X, y_risk_enc, test_size=0.2, random_state=42)
    clf = RandomForestClassifier(n_estimators=100, random_state=42)
    clf.fit(X_train, y_train)
    y_pred = clf.predict(X_test)
    
    acc = accuracy_score(y_test, y_pred)
    rep = classification_report(y_test, y_pred, target_names=le_risk.classes_, output_dict=True)
    
    # Save model and artifacts
    joblib.dump(clf, os.path.join(out_dir, "crop_loss_risk_model.joblib"))
    joblib.dump({"encoders": encoders, "features": features}, os.path.join(out_dir, "crop_loss_meta.joblib"))
    
    eval_summary["crop_loss"] = {
        "model_type": "RandomForestClassifier",
        "target": "risk_level",
        "accuracy": round(float(acc), 4),
        "test_samples": len(y_test),
        "classes": list(le_risk.classes_),
        "note": "Trained on synthetic dataset with realistic damage and farm area distributions."
    }
    print(f"Crop Loss Model Accuracy: {acc:.4f}")

def train_storage():
    print("Training Storage models...")
    df = pd.read_csv(os.path.join(DATA_DIR, "storage", "storage_dataset.csv"))
    out_dir = os.path.join(MODELS_DIR, "storage")
    os.makedirs(out_dir, exist_ok=True)
    
    features = ["crop_name", "storage_type", "quantity_kg", "temperature_c", "humidity_percentage", "storage_duration_days", "environmental_exposure"]
    cat_cols = ["crop_name", "storage_type"]
    
    encoders = {}
    X = df[features].copy()
    for col in cat_cols:
        le = LabelEncoder()
        X[col] = le.fit_transform(X[col].astype(str))
        encoders[col] = le
        
    # Classifier for spoilage_risk
    y_risk = df["spoilage_risk"]
    le_risk = LabelEncoder()
    y_risk_enc = le_risk.fit_transform(y_risk)
    encoders["spoilage_risk"] = le_risk
    
    X_train, X_test, y_train, y_test = train_test_split(X, y_risk_enc, test_size=0.2, random_state=42)
    clf = RandomForestClassifier(n_estimators=100, random_state=42)
    clf.fit(X_train, y_train)
    acc = accuracy_score(y_test, clf.predict(X_test))
    
    # Regressor for remaining days
    y_days = df["estimated_remaining_storage_days"]
    X_train_r, X_test_r, y_train_r, y_test_r = train_test_split(X, y_days, test_size=0.2, random_state=42)
    reg = RandomForestRegressor(n_estimators=100, random_state=42)
    reg.fit(X_train_r, y_train_r)
    pred_r = reg.predict(X_test_r)
    rmse = np.sqrt(mean_squared_error(y_test_r, pred_r))
    r2 = r2_score(y_test_r, pred_r)
    
    joblib.dump(clf, os.path.join(out_dir, "storage_spoilage_model.joblib"))
    joblib.dump(reg, os.path.join(out_dir, "storage_days_regressor.joblib"))
    joblib.dump({"encoders": encoders, "features": features}, os.path.join(out_dir, "storage_meta.joblib"))
    
    eval_summary["storage"] = {
        "classification": {
            "model": "RandomForestClassifier",
            "target": "spoilage_risk",
            "accuracy": round(float(acc), 4)
        },
        "regression": {
            "model": "RandomForestRegressor",
            "target": "estimated_remaining_storage_days",
            "rmse": round(float(rmse), 4),
            "r2_score": round(float(r2), 4)
        },
        "note": "Evaluates cumulative temperature-humidity exposure against crop thresholds."
    }
    print(f"Storage Model Risk Acc: {acc:.4f}, Days RMSE: {rmse:.4f}")

def train_equipment():
    print("Training Equipment models...")
    df = pd.read_csv(os.path.join(DATA_DIR, "equipment", "equipment_dataset.csv"))
    out_dir = os.path.join(MODELS_DIR, "equipment")
    os.makedirs(out_dir, exist_ok=True)
    
    # Anomaly detector
    sensor_features = ["operating_hours", "vibration_level", "operating_temperature"]
    iso = IsolationForest(contamination=0.08, random_state=42)
    iso.fit(df[sensor_features])
    
    # Failure classifier
    features = ["equipment_type", "operating_hours", "equipment_age_years", "maintenance_history", "vibration_level", "operating_temperature"]
    cat_cols = ["equipment_type", "maintenance_history"]
    
    encoders = {}
    X = df[features].copy()
    for col in cat_cols:
        le = LabelEncoder()
        X[col] = le.fit_transform(X[col].astype(str))
        encoders[col] = le
        
    y_fail = df["failure_probability_label"]
    le_fail = LabelEncoder()
    y_fail_enc = le_fail.fit_transform(y_fail)
    encoders["failure_probability_label"] = le_fail
    
    X_train, X_test, y_train, y_test = train_test_split(X, y_fail_enc, test_size=0.2, random_state=42)
    clf = RandomForestClassifier(n_estimators=100, random_state=42)
    clf.fit(X_train, y_train)
    acc = accuracy_score(y_test, clf.predict(X_test))
    
    joblib.dump(iso, os.path.join(out_dir, "equipment_anomaly_detector.joblib"))
    joblib.dump(clf, os.path.join(out_dir, "equipment_failure_model.joblib"))
    joblib.dump({"encoders": encoders, "features": features, "sensor_features": sensor_features}, os.path.join(out_dir, "equipment_meta.joblib"))
    
    eval_summary["equipment"] = {
        "anomaly_detector": "IsolationForest (contamination=0.08)",
        "classifier": {
            "model": "RandomForestClassifier",
            "target": "failure_probability_label",
            "accuracy": round(float(acc), 4)
        },
        "note": "Predicts operational breakdown risk based on operating hours and sensor deviations."
    }
    print(f"Equipment Failure Model Acc: {acc:.4f}")

def train_water():
    print("Training Water Quality models...")
    df = pd.read_csv(os.path.join(DATA_DIR, "water_quality", "water_quality_dataset.csv"))
    out_dir = os.path.join(MODELS_DIR, "water_quality")
    os.makedirs(out_dir, exist_ok=True)
    
    features = ["crop_name", "water_source", "water_ph", "electrical_conductivity", "temperature_c", "turbidity", "total_dissolved_solids", "sodium_level"]
    cat_cols = ["crop_name", "water_source"]
    
    encoders = {}
    X = df[features].copy()
    for col in cat_cols:
        le = LabelEncoder()
        X[col] = le.fit_transform(X[col].astype(str))
        encoders[col] = le
        
    y_cat = df["water_quality_category"]
    le_cat = LabelEncoder()
    y_cat_enc = le_cat.fit_transform(y_cat)
    encoders["water_quality_category"] = le_cat
    
    y_risk = df["crop_specific_risk"]
    le_risk = LabelEncoder()
    y_risk_enc = le_risk.fit_transform(y_risk)
    encoders["crop_specific_risk"] = le_risk
    
    X_train, X_test, y_train, y_test = train_test_split(X, y_cat_enc, test_size=0.2, random_state=42)
    clf_cat = RandomForestClassifier(n_estimators=100, random_state=42)
    clf_cat.fit(X_train, y_train)
    acc_cat = accuracy_score(y_test, clf_cat.predict(X_test))
    
    X_train_r, X_test_r, y_train_r, y_test_r = train_test_split(X, y_risk_enc, test_size=0.2, random_state=42)
    clf_risk = RandomForestClassifier(n_estimators=100, random_state=42)
    clf_risk.fit(X_train_r, y_train_r)
    acc_risk = accuracy_score(y_test_r, clf_risk.predict(X_test_r))
    
    joblib.dump(clf_cat, os.path.join(out_dir, "water_quality_cat_model.joblib"))
    joblib.dump(clf_risk, os.path.join(out_dir, "water_crop_risk_model.joblib"))
    joblib.dump({"encoders": encoders, "features": features}, os.path.join(out_dir, "water_meta.joblib"))
    
    eval_summary["water_quality"] = {
        "water_quality_category": {
            "model": "RandomForestClassifier",
            "accuracy": round(float(acc_cat), 4)
        },
        "crop_specific_risk": {
            "model": "RandomForestClassifier",
            "accuracy": round(float(acc_risk), 4)
        },
        "note": "Evaluates pH, EC, TDS and sodium against agronomic water standards."
    }
    print(f"Water Quality Model Acc: Cat={acc_cat:.4f}, Risk={acc_risk:.4f}")

def train_labour():
    print("Training Labour models...")
    df = pd.read_csv(os.path.join(DATA_DIR, "labour", "labour_dataset.csv"))
    out_dir = os.path.join(MODELS_DIR, "labour")
    os.makedirs(out_dir, exist_ok=True)
    
    features = ["worker_skill", "agricultural_task", "crop_name", "required_workers", "available_workers", "travel_distance_km", "expected_wage"]
    cat_cols = ["worker_skill", "agricultural_task", "crop_name"]
    
    encoders = {}
    X = df[features].copy()
    for col in cat_cols:
        le = LabelEncoder()
        X[col] = le.fit_transform(X[col].astype(str))
        encoders[col] = le
        
    y_status = df["allocation_status"]
    le_status = LabelEncoder()
    y_status_enc = le_status.fit_transform(y_status)
    encoders["allocation_status"] = le_status
    
    X_train, X_test, y_train, y_test = train_test_split(X, y_status_enc, test_size=0.2, random_state=42)
    clf = RandomForestClassifier(n_estimators=100, random_state=42)
    clf.fit(X_train, y_train)
    acc = accuracy_score(y_test, clf.predict(X_test))
    
    joblib.dump(clf, os.path.join(out_dir, "labour_allocation_model.joblib"))
    joblib.dump({"encoders": encoders, "features": features}, os.path.join(out_dir, "labour_meta.joblib"))
    
    eval_summary["labour"] = {
        "model": "RandomForestClassifier",
        "target": "allocation_status",
        "accuracy": round(float(acc), 4),
        "note": "Feasibility classifier before running greedy or linear optimization assignment."
    }
    print(f"Labour Allocation Model Acc: {acc:.4f}")

def train_waste():
    print("Training Waste models...")
    df = pd.read_csv(os.path.join(DATA_DIR, "waste", "waste_dataset.csv"))
    out_dir = os.path.join(MODELS_DIR, "waste")
    os.makedirs(out_dir, exist_ok=True)
    
    features = ["crop_name", "residue_type", "residue_quantity_kg", "moisture_percentage"]
    cat_cols = ["crop_name", "residue_type"]
    
    encoders = {}
    X = df[features].copy()
    for col in cat_cols:
        le = LabelEncoder()
        X[col] = le.fit_transform(X[col].astype(str))
        encoders[col] = le
        
    y_util = df["recommended_utilization"]
    le_util = LabelEncoder()
    y_util_enc = le_util.fit_transform(y_util)
    encoders["recommended_utilization"] = le_util
    
    X_train, X_test, y_train, y_test = train_test_split(X, y_util_enc, test_size=0.2, random_state=42)
    clf = RandomForestClassifier(n_estimators=100, random_state=42)
    clf.fit(X_train, y_train)
    acc = accuracy_score(y_test, clf.predict(X_test))
    
    joblib.dump(clf, os.path.join(out_dir, "waste_utilization_model.joblib"))
    joblib.dump({"encoders": encoders, "features": features}, os.path.join(out_dir, "waste_meta.joblib"))
    
    eval_summary["waste"] = {
        "model": "RandomForestClassifier",
        "target": "recommended_utilization",
        "accuracy": round(float(acc), 4),
        "note": "Recommends initial valorization path before multi-objective criteria ranking."
    }
    print(f"Waste Utilization Model Acc: {acc:.4f}")

def main():
    print("============================================================")
    print("SMARTFARM 360 - ML MODEL TRAINING PIPELINE")
    print("============================================================")
    train_crop_loss()
    train_storage()
    train_equipment()
    train_water()
    train_labour()
    train_waste()
    
    report_file = os.path.join(REPORTS_DIR, "model_evaluation_summary.json")
    with open(report_file, "w", encoding="utf-8") as f:
        json.dump(eval_summary, f, indent=2)
        
    # Generate Markdown Report
    md_file = os.path.join(REPORTS_DIR, "model_evaluation_report.md")
    with open(md_file, "w", encoding="utf-8") as f:
        f.write("# SmartFarm 360 - ML Model Evaluation Report\n\n")
        f.write("> **Disclaimer**: All evaluation metrics reported below were computed on partitioned synthetic datasets. Synthetic metrics serve for pipeline verification and baseline demonstration, and do not represent field validation on physical crop environments.\n\n")
        f.write("## Summary of Trained Models\n\n")
        f.write("| Module | Target Feature | Model Architecture | Metric | Value |\n")
        f.write("|---|---|---|---|---|\n")
        f.write(f"| Crop Loss | `risk_level` | Random Forest Classifier | Accuracy | {eval_summary['crop_loss']['accuracy'] * 100:.2f}% |\n")
        f.write(f"| Storage | `spoilage_risk` | Random Forest Classifier | Accuracy | {eval_summary['storage']['classification']['accuracy'] * 100:.2f}% |\n")
        f.write(f"| Storage | `remaining_days` | Random Forest Regressor | RMSE (Days) | {eval_summary['storage']['regression']['rmse']:.2f} |\n")
        f.write(f"| Equipment | `failure_probability` | Random Forest Classifier | Accuracy | {eval_summary['equipment']['classifier']['accuracy'] * 100:.2f}% |\n")
        f.write(f"| Water Quality | `water_quality_category` | Random Forest Classifier | Accuracy | {eval_summary['water_quality']['water_quality_category']['accuracy'] * 100:.2f}% |\n")
        f.write(f"| Water Quality | `crop_specific_risk` | Random Forest Classifier | Accuracy | {eval_summary['water_quality']['crop_specific_risk']['accuracy'] * 100:.2f}% |\n")
        f.write(f"| Labour | `allocation_status` | Random Forest Classifier | Accuracy | {eval_summary['labour']['accuracy'] * 100:.2f}% |\n")
        f.write(f"| Waste-to-Value | `recommended_utilization` | Random Forest Classifier | Accuracy | {eval_summary['waste']['accuracy'] * 100:.2f}% |\n\n")
        f.write("## Module Details\n\n")
        for k, v in eval_summary.items():
            f.write(f"### {k.replace('_', ' ').title()}\n")
            f.write(f"```json\n{json.dumps(v, indent=2)}\n```\n\n")

    print(f"\nTraining completed successfully! Saved models to {MODELS_DIR} and reports to {REPORTS_DIR}")

if __name__ == "__main__":
    main()
