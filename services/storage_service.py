import os
import joblib
import pandas as pd
import numpy as np

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
MODEL_PATH = os.path.join(BASE_DIR, "models", "storage", "storage_spoilage_model.joblib")
REG_PATH = os.path.join(BASE_DIR, "models", "storage", "storage_days_regressor.joblib")
META_PATH = os.path.join(BASE_DIR, "models", "storage", "storage_meta.joblib")

# Crop-specific reference thresholds (TNAU / ICAR reference assumptions)
CROP_THRESHOLDS = {
    "Tomato": {"max_temp": 24.0, "max_humidity": 85.0, "max_safe_days": 14},
    "Onion": {"max_temp": 30.0, "max_humidity": 70.0, "max_safe_days": 120},
    "Paddy": {"max_temp": 32.0, "max_humidity": 68.0, "max_safe_days": 270},
    "Wheat": {"max_temp": 30.0, "max_humidity": 65.0, "max_safe_days": 300},
    "Banana": {"max_temp": 20.0, "max_humidity": 90.0, "max_safe_days": 18},
    "Chilli": {"max_temp": 28.0, "max_humidity": 65.0, "max_safe_days": 90},
    "Potato": {"max_temp": 18.0, "max_humidity": 85.0, "max_safe_days": 90},
    "Default": {"max_temp": 25.0, "max_humidity": 75.0, "max_safe_days": 30}
}

_model = None
_reg = None
_meta = None

def _load_models():
    global _model, _reg, _meta
    if _model is None and os.path.exists(MODEL_PATH):
        try:
            _model = joblib.load(MODEL_PATH)
            _reg = joblib.load(REG_PATH)
            _meta = joblib.load(META_PATH)
        except Exception:
            pass

def assess_storage_batch(batch_data):
    _load_models()
    
    crop = batch_data.get("crop_name", "Tomato")
    storage_type = batch_data.get("storage_type", "Dry Warehouse")
    qty = float(batch_data.get("quantity_kg", 500))
    temp = float(batch_data.get("temperature_c", 28.0))
    hum = float(batch_data.get("humidity_percentage", 75.0))
    duration_days = int(batch_data.get("storage_duration_days", 4))
    
    thresholds = CROP_THRESHOLDS.get(crop, CROP_THRESHOLDS["Default"])
    
    # Cumulative environmental exposure
    temp_excess = max(0.0, temp - thresholds["max_temp"])
    hum_excess = max(0.0, hum - thresholds["max_humidity"])
    exposure_score = round(duration_days * (temp_excess * 0.6 + hum_excess * 0.4), 2)
    
    spoilage_risk = "Low"
    remaining_days = max(1, thresholds["max_safe_days"] - duration_days)
    confidence = 0.90
    
    # Run ML prediction if available
    if _model and _reg and _meta:
        try:
            encoders = _meta["encoders"]
            features = _meta["features"]
            
            c_val = encoders["crop_name"].transform([crop])[0] if crop in encoders["crop_name"].classes_ else 0
            s_val = encoders["storage_type"].transform([storage_type])[0] if storage_type in encoders["storage_type"].classes_ else 0
            
            feat_df = pd.DataFrame([[c_val, s_val, qty, temp, hum, duration_days, exposure_score]], columns=features)
            pred_idx = _model.predict(feat_df)[0]
            spoilage_risk = encoders["spoilage_risk"].inverse_transform([pred_idx])[0]
            remaining_days = max(1, int(round(_reg.predict(feat_df)[0])))
            probs = _model.predict_proba(feat_df)[0]
            confidence = round(float(np.max(probs)), 2)
        except Exception:
            pass
            
    # Risk categorization fallback / override if exposure is extreme
    if exposure_score > 35.0:
        spoilage_risk = "Critical"
        remaining_days = min(remaining_days, 2)
    elif exposure_score > 18.0:
        spoilage_risk = "High"
        remaining_days = min(remaining_days, 5)
        
    alert_triggered = spoilage_risk in ["Critical", "High"]
    
    if spoilage_risk == "Critical":
        advice = f"URGENT: Your {crop} batch is at critical spoilage risk. Sell or transport to market within {remaining_days} days."
    elif spoilage_risk == "High":
        advice = f"Warning: High heat/humidity exposure. Increase ventilation or move {crop} to cold storage."
    else:
        advice = f"Storage conditions within safe limits. Expected remaining usable shelf-life: {remaining_days} days."

    return {
        "crop_name": crop,
        "quantity_kg": qty,
        "temperature_c": temp,
        "humidity_percentage": hum,
        "duration_days": duration_days,
        "environmental_exposure_score": exposure_score,
        "spoilage_risk": spoilage_risk,
        "estimated_remaining_days": remaining_days,
        "confidence": confidence,
        "alert_triggered": alert_triggered,
        "advice": advice,
        "thresholds_used": thresholds,
        "evidence": f"Computed from {duration_days} days storage at {temp}C / {hum}% RH against {crop} safe ceiling ({thresholds['max_temp']}C / {thresholds['max_humidity']}%)."
    }
