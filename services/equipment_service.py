import os
import joblib
import pandas as pd
import numpy as np

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
ISO_PATH = os.path.join(BASE_DIR, "models", "equipment", "equipment_anomaly_detector.joblib")
CLF_PATH = os.path.join(BASE_DIR, "models", "equipment", "equipment_failure_model.joblib")
META_PATH = os.path.join(BASE_DIR, "models", "equipment", "equipment_meta.joblib")

_iso = None
_clf = None
_meta = None

def _load_models():
    global _iso, _clf, _meta
    if _clf is None and os.path.exists(CLF_PATH):
        try:
            _iso = joblib.load(ISO_PATH)
            _clf = joblib.load(CLF_PATH)
            _meta = joblib.load(META_PATH)
        except Exception:
            pass

def inspect_equipment(data):
    _load_models()
    
    eq_type = data.get("equipment_type", "Tractor")
    hours = float(data.get("operating_hours", 450))
    age = float(data.get("equipment_age_years", 3.5))
    maint_hist = data.get("maintenance_history", "Regular")
    vib = float(data.get("vibration_level", 2.4))
    temp = float(data.get("operating_temperature", 78.0))
    symptoms = data.get("observed_symptoms", "None")
    
    is_anomaly = False
    failure_risk = "Low"
    confidence = 0.88
    
    # Run Isolation Forest anomaly detection
    if _iso:
        try:
            feat_iso = pd.DataFrame([[hours, vib, temp]], columns=["operating_hours", "vibration_level", "operating_temperature"])
            pred_iso = _iso.predict(feat_iso)[0]
            is_anomaly = bool(pred_iso == -1)
        except Exception:
            is_anomaly = bool(vib > 4.5 or temp > 95.0)
    else:
        is_anomaly = bool(vib > 4.5 or temp > 95.0)
        
    # Run Failure Risk Classifier
    if _clf and _meta:
        try:
            encoders = _meta["encoders"]
            features = _meta["features"]
            t_val = encoders["equipment_type"].transform([eq_type])[0] if eq_type in encoders["equipment_type"].classes_ else 0
            m_val = encoders["maintenance_history"].transform([maint_hist])[0] if maint_hist in encoders["maintenance_history"].classes_ else 0
            
            feat_df = pd.DataFrame([[t_val, hours, age, m_val, vib, temp]], columns=features)
            pred_idx = _clf.predict(feat_df)[0]
            failure_risk = str(encoders["failure_probability_label"].inverse_transform([pred_idx])[0])
            probs = _clf.predict_proba(feat_df)[0]
            confidence = round(float(np.max(probs)), 2)
        except Exception:
            if hours > 1200 or vib > 4.0:
                failure_risk = "High"
            elif hours > 600 or vib > 2.8:
                failure_risk = "Medium"
            else:
                failure_risk = "Low"
    else:
        if hours > 1200 or vib > 4.0:
            failure_risk = "High"
        elif hours > 600 or vib > 2.8:
            failure_risk = "Medium"
        else:
            failure_risk = "Low"

    # Repair cost estimate ranges
    if failure_risk == "High":
        est_cost = "Rs. 12,000 - 28,000"
        maint_priority = "Critical / Immediate"
        advice = "High failure probability detected with abnormal sensor deviation. Ground vehicle for professional mechanical workshop inspection before field dispatch."
        alert_needed = True
    elif failure_risk == "Medium" or is_anomaly:
        est_cost = "Rs. 3,500 - 8,500"
        maint_priority = "Moderate / Scheduled"
        advice = "Operating sensor readings indicate elevated wear. Inspect engine oil level, air filter, and hydraulic line pressure within next 40 operating hours."
        alert_needed = False
    else:
        est_cost = "Rs. 800 - 2,000"
        maint_priority = "Routine Check"
        advice = "Equipment operating smoothly within manufacturer tolerances. Proceed with standard grease and fuel filter inspection."
        alert_needed = False

    return {
        "equipment_type": str(eq_type),
        "operating_hours": float(hours),
        "vibration_level": float(vib),
        "operating_temperature": float(temp),
        "sensor_anomaly_detected": bool(is_anomaly),
        "failure_risk": str(failure_risk),
        "confidence": float(confidence),
        "maintenance_priority": str(maint_priority),
        "estimated_repair_cost_range": str(est_cost),
        "action_advice": str(advice),
        "alert_needed": bool(alert_needed),
        "safety_disclaimer": "Diagnostic assessment from sensor and history models. Not a definitive safety certification. Always employ certified technicians for structural and hydraulic repairs."
    }
