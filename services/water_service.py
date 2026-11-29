import os
import joblib
import pandas as pd
import numpy as np

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
CAT_PATH = os.path.join(BASE_DIR, "models", "water_quality", "water_quality_cat_model.joblib")
RISK_PATH = os.path.join(BASE_DIR, "models", "water_quality", "water_crop_risk_model.joblib")
META_PATH = os.path.join(BASE_DIR, "models", "water_quality", "water_meta.joblib")

_cat_model = None
_risk_model = None
_meta = None

def _load_models():
    global _cat_model, _risk_model, _meta
    if _cat_model is None and os.path.exists(CAT_PATH):
        try:
            _cat_model = joblib.load(CAT_PATH)
            _risk_model = joblib.load(RISK_PATH)
            _meta = joblib.load(META_PATH)
        except Exception:
            pass

def assess_water_quality(data):
    _load_models()
    
    crop = data.get("crop_name", "Tomato")
    source = data.get("water_source", "Borewell")
    ph = float(data.get("water_ph", 7.2))
    ec = float(data.get("electrical_conductivity", 1.4))
    temp = float(data.get("temperature_c", 26.5))
    turbidity = float(data.get("turbidity", 4.2))
    tds = float(data.get("total_dissolved_solids", 750))
    sodium = float(data.get("sodium_level", 85))
    
    quality_cat = "Good"
    crop_risk = "Safe"
    confidence = 0.90
    
    # Model inference
    if _cat_model and _risk_model and _meta:
        try:
            encoders = _meta["encoders"]
            features = _meta["features"]
            
            c_val = encoders["crop_name"].transform([crop])[0] if crop in encoders["crop_name"].classes_ else 0
            s_val = encoders["water_source"].transform([source])[0] if source in encoders["water_source"].classes_ else 0
            
            feat_df = pd.DataFrame([[c_val, s_val, ph, ec, temp, turbidity, tds, sodium]], columns=features)
            pred_cat = _cat_model.predict(feat_df)[0]
            quality_cat = encoders["water_quality_category"].inverse_transform([pred_cat])[0]
            
            pred_risk = _risk_model.predict(feat_df)[0]
            crop_risk = encoders["crop_specific_risk"].inverse_transform([pred_risk])[0]
            
            probs = _cat_model.predict_proba(feat_df)[0]
            confidence = round(float(np.max(probs)), 2)
        except Exception:
            pass
            
    # Agronomic benchmark rule checks (FAO / TNAU Irrigation standards)
    reasons = []
    if ph < 6.0:
        reasons.append(f"Acidic pH ({ph}) can increase heavy metal solubility and reduce nutrient uptake.")
    elif ph > 8.5:
        reasons.append(f"Alkaline pH ({ph}) induces phosphorus, zinc, and iron chlorosis.")
        
    if ec > 2.25:
        reasons.append(f"High salinity (EC {ec} dS/m) causes osmotic stress and leaf tip burning.")
        crop_risk = "High Risk"
    elif ec > 1.5:
        reasons.append(f"Moderate salinity (EC {ec} dS/m) requires monitoring for sensitive crops.")
        
    if sodium > 150:
        reasons.append(f"Elevated sodium ({sodium} mg/L) causes soil structure dispersal and crusting.")
        
    alert_needed = crop_risk in ["High Risk", "Toxic"] or quality_cat in ["Poor", "Unsuitable"]
    
    if alert_needed:
        advice = "Water parameters exceed safe agronomic thresholds. Blend with rainwater / canal sources and submit a sample to TNAU Agricultural Chemistry Lab for certified ICAR analysis."
    elif crop_risk == "Mild Stress":
        advice = "Slight salinity or alkalinity detected. Apply agricultural gypsum and irrigate in early morning to minimize root salinity stress."
    else:
        advice = "Irrigation water parameters are within standard acceptable limits for typical Tamil Nadu crops."

    return {
        "crop_name": crop,
        "water_source": source,
        "water_ph": ph,
        "electrical_conductivity": ec,
        "total_dissolved_solids": tds,
        "sodium_level": sodium,
        "water_quality_category": quality_cat,
        "crop_specific_risk": crop_risk,
        "confidence": confidence,
        "alert_needed": alert_needed,
        "diagnostic_reasons": reasons,
        "action_advice": advice,
        "lab_recommendation": "Field sensor and portable probe readings provide indicative screening. Send sample to certified NABL accredited soil & water lab annually.",
        "uncertainty_note": "Assessment relies on primary inorganic indicators (pH, EC, TDS). Heavy metals, biological pathogens, and pesticide residues require wet chemistry laboratory testing."
    }
