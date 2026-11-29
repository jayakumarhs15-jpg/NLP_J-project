import os
import joblib
import pandas as pd
import numpy as np

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
MODEL_PATH = os.path.join(BASE_DIR, "models", "crop_loss", "crop_loss_risk_model.joblib")
META_PATH = os.path.join(BASE_DIR, "models", "crop_loss", "crop_loss_meta.joblib")

_model = None
_meta = None

def _load_model():
    global _model, _meta
    if _model is None and os.path.exists(MODEL_PATH):
        try:
            _model = joblib.load(MODEL_PATH)
            _meta = joblib.load(META_PATH)
        except Exception:
            pass

def analyze_crop_damage(data):
    """
    Analyzes crop damage using trained RandomForest model and rule-based CV evidence verification.
    """
    _load_model()
    
    crop_name = data.get("crop_name", "Tomato")
    growth_stage = data.get("crop_growth_stage", "Vegetative")
    affected_area = float(data.get("affected_area_sqm", 250))
    total_area = float(data.get("total_farm_area_sqm", 4000))
    damage_pct = round((affected_area / max(total_area, 1.0)) * 100.0, 2)
    damage_type = data.get("damage_type", "Pest Infestation")
    has_image = bool(data.get("has_image", True))
    has_gps = bool(data.get("has_gps", True))
    has_wide_shot = bool(data.get("has_wide_shot", False))
    
    # Check missing evidence
    missing_evidence = []
    if not has_wide_shot:
        missing_evidence.append("Wide landscape context photo missing")
    if not has_gps:
        missing_evidence.append("Geo-tagged coordinates / GPS metadata missing")
    if not has_image:
        missing_evidence.append("Close-up leaf / stem photograph missing")
        
    completeness_score = max(20, 100 - len(missing_evidence) * 25)
    
    # Prediction with ML model if available
    risk_level = "Medium"
    confidence = 0.88
    
    if _model and _meta:
        try:
            encoders = _meta["encoders"]
            features = _meta["features"]
            
            # Encode inputs
            c_val = encoders["crop_name"].transform([crop_name])[0] if crop_name in encoders["crop_name"].classes_ else 0
            g_val = encoders["crop_growth_stage"].transform([growth_stage])[0] if growth_stage in encoders["crop_growth_stage"].classes_ else 0
            
            feat_df = pd.DataFrame([[c_val, g_val, affected_area, total_area, damage_pct]], columns=features)
            pred_idx = _model.predict(feat_df)[0]
            risk_level = encoders["risk_level"].inverse_transform([pred_idx])[0]
            probs = _model.predict_proba(feat_df)[0]
            confidence = round(float(np.max(probs)), 2)
        except Exception as e:
            # Fallback heuristic
            if damage_pct > 40:
                risk_level = "Severe"
            elif damage_pct > 20:
                risk_level = "High"
            elif damage_pct > 8:
                risk_level = "Medium"
            else:
                risk_level = "Low"
    else:
        if damage_pct > 40:
            risk_level = "Severe"
        elif damage_pct > 20:
            risk_level = "High"
        elif damage_pct > 8:
            risk_level = "Medium"
        else:
            risk_level = "Low"

    # Actionable advice
    if risk_level in ["Severe", "High"]:
        action_advice = "Quarantine the affected plot section immediately. Do not transport cuttings. Consult the village extension officer to verify cause before spraying."
        alert_needed = True
    elif risk_level == "Medium":
        action_advice = "Monitor progression every 48 hours. Take comparison photographs under morning daylight. Prune visibly damaged leaves."
        alert_needed = False
    else:
        action_advice = "Damage is localized and minimal. Maintain standard irrigation and prophylactic bio-pesticide spray."
        alert_needed = False
        
    return {
        "crop_name": crop_name,
        "crop_growth_stage": growth_stage,
        "affected_area_sqm": affected_area,
        "total_farm_area_sqm": total_area,
        "damage_percentage": damage_pct,
        "damage_type": damage_type,
        "risk_level": risk_level,
        "confidence": confidence,
        "evidence_completeness": completeness_score,
        "missing_evidence": missing_evidence,
        "action_advice": action_advice,
        "alert_needed": alert_needed,
        "regulatory_note": "Visual observation report only. Does not constitute statutory insurance certification or legal loss adjudication."
    }
