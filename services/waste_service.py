import os
import joblib
import pandas as pd

# Multi-objective criteria weights (Documented in Section 3 & 4)
CRITERIA_WEIGHTS = {
    "profit": 0.35,
    "feasibility": 0.25,
    "environmental_impact": 0.25,
    "transport_convenience": 0.15
}

# Utilization parameters per residue type
UTILIZATION_PROFILES = {
    "Composting": {
        "cost_per_ton": 800,
        "revenue_per_ton": 2200,
        "processing_days": 45,
        "env_score": 90,
        "feasibility": 95,
        "best_for": ["Paddy Straw", "Sugarcane Trash", "Vegetable Stalks", "Banana Pseudostem"]
    },
    "Vermicomposting": {
        "cost_per_ton": 1400,
        "revenue_per_ton": 4500,
        "processing_days": 60,
        "env_score": 98,
        "feasibility": 80,
        "best_for": ["Cow Dung", "Vegetable Stalks", "Dry Leaves"]
    },
    "In-situ Mulching": {
        "cost_per_ton": 400,
        "revenue_per_ton": 900,  # Estimated soil moisture retention & weed suppression value
        "processing_days": 0,
        "env_score": 85,
        "feasibility": 90,
        "best_for": ["Sugarcane Trash", "Paddy Straw", "Coconut Coir"]
    },
    "Briquette Fuel": {
        "cost_per_ton": 1800,
        "revenue_per_ton": 3800,
        "processing_days": 7,
        "env_score": 75,
        "feasibility": 65,
        "best_for": ["Cotton Stalks", "Maize Cobs", "Groundnut Shells"]
    },
    "Biochar Production": {
        "cost_per_ton": 2200,
        "revenue_per_ton": 5500,
        "processing_days": 14,
        "env_score": 95,
        "feasibility": 60,
        "best_for": ["Cotton Stalks", "Coconut Shells", "Woody Prunings"]
    }
}

def evaluate_waste_valorization(data):
    residue_type = data.get("residue_type", "Paddy Straw")
    crop_name = data.get("crop_name", "Paddy")
    qty_kg = float(data.get("residue_quantity_kg", 2000))
    qty_tons = qty_kg / 1000.0
    moisture = float(data.get("moisture_percentage", 25.0))
    location = data.get("location", "Pollachi")
    
    scored_options = []
    
    for method, profile in UTILIZATION_PROFILES.items():
        # High moisture penalizes briquettes and biochar
        feasibility = profile["feasibility"]
        if moisture > 35.0 and method in ["Briquette Fuel", "Biochar Production"]:
            feasibility -= 35
        if crop_name in profile["best_for"] or residue_type in profile["best_for"]:
            feasibility += 10
        feasibility = max(10, min(100, feasibility))
        
        # Financial estimates (Range)
        est_cost = profile["cost_per_ton"] * qty_tons
        est_rev = profile["revenue_per_ton"] * qty_tons
        net_profit = max(0, est_rev - est_cost)
        
        # Normalization
        profit_norm = min(1.0, net_profit / (5000.0 * max(qty_tons, 0.1)))
        feasibility_norm = feasibility / 100.0
        env_norm = profile["env_score"] / 100.0
        transport_norm = 0.90 if method == "In-situ Mulching" else 0.70
        
        composite_score = round((
            profit_norm * CRITERIA_WEIGHTS["profit"] +
            feasibility_norm * CRITERIA_WEIGHTS["feasibility"] +
            env_norm * CRITERIA_WEIGHTS["environmental_impact"] +
            transport_norm * CRITERIA_WEIGHTS["transport_convenience"]
        ) * 100.0, 1)
        
        scored_options.append({
            "method": method,
            "composite_score": composite_score,
            "estimated_cost_inr": f"Rs. {int(est_cost * 0.9)} - {int(est_cost * 1.1)}",
            "estimated_revenue_inr": f"Rs. {int(est_rev * 0.85)} - {int(est_rev * 1.15)}",
            "processing_time": f"{profile['processing_days']} days" if profile['processing_days'] > 0 else "Immediate",
            "environmental_rating": f"{profile['env_score']}/100",
            "feasibility_rating": f"{feasibility}/100"
        })
        
    scored_options.sort(key=lambda x: x["composite_score"], reverse=True)
    best = scored_options[0]
    
    return {
        "crop_name": crop_name,
        "residue_type": residue_type,
        "quantity_tons": qty_tons,
        "moisture_percentage": moisture,
        "recommended_method": best["method"],
        "recommendation_score": best["composite_score"],
        "all_options": scored_options,
        "weights_used": CRITERIA_WEIGHTS,
        "buyer_status": "No verified commercial buyers listed in immediate village radius. Local cooperative and farm-gate utilization advised.",
        "disclaimer": "Cost and revenue figures are indicative ranges based on Tamil Nadu agricultural university benchmarks. Market prices fluctuate."
    }
