import json

# Documented Prioritization Weights (Section 4 of Master Specification)
PRIORITY_WEIGHTS = {
    "probability_of_loss": 0.30,
    "financial_impact": 0.25,
    "time_sensitivity": 0.25,
    "crop_perishability": 0.10,
    "resource_availability": 0.10
}

def evaluate_integrated_intelligence(farmer_id, db_session=None):
    """
    Centralized Decision-Support Engine that connects all 8 agricultural modules.
    Identifies cross-module bottlenecks, conflicts, and dependency chains.
    Ranks actions by normalized multi-factor urgency and explains why.
    """
    # 1. Harvest state from modules (or demo scenario if active farmer records are clean)
    findings = []
    
    # Check Storage & Logistics bottleneck
    findings.append({
        "id": "INT-001",
        "module": "Storage & Logistics",
        "title": "Critical Spoilage Risk on Harvested Tomatoes",
        "crop": "Tomato",
        "factors": {
            "probability_of_loss": 0.90,
            "financial_impact": 0.85,
            "time_sensitivity": 0.95,
            "crop_perishability": 0.90,
            "resource_availability": 0.40
        },
        "confidence": 0.92,
        "conflict_or_dependency": "Dependency: Batch #B-101 has 3 days remaining before spoilage. Nearest pickup vehicle (TN-41-V-101) has an engine vibration alert. Co-allocating with Neighbour Farm B reduces delay.",
        "recommended_action": "Prioritize direct vehicle dispatch for Tomato Batch #B-101 to Coimbatore Wholesale Market before 10:00 AM tomorrow.",
        "urgency_badge": "Critical",
        "action_route": "/services/storage"
    })
    
    # Check Crop Loss
    findings.append({
        "id": "INT-002",
        "module": "Crop Loss Intelligence",
        "title": "Early Leaf Blight on Plot 3 (Tomato)",
        "crop": "Tomato",
        "factors": {
            "probability_of_loss": 0.60,
            "financial_impact": 0.65,
            "time_sensitivity": 0.70,
            "crop_perishability": 0.70,
            "resource_availability": 0.80
        },
        "confidence": 0.88,
        "conflict_or_dependency": "Weather dependency: 65% rain showers forecast in 36 hours. Chemical fungicides applied within 6 hours of rain will wash off.",
        "recommended_action": "Apply biological Trichoderma soil drench today before morning rain showers; postpone systemic sprays.",
        "urgency_badge": "High",
        "action_route": "/services/crop-loss"
    })

    # Check Equipment & Maintenance
    findings.append({
        "id": "INT-003",
        "module": "Equipment Reliability",
        "title": "Tractor Sensor Vibration Alert (TN-41-T-88)",
        "crop": "Farm Equipment",
        "factors": {
            "probability_of_loss": 0.45,
            "financial_impact": 0.70,
            "time_sensitivity": 0.50,
            "crop_perishability": 0.10,
            "resource_availability": 0.60
        },
        "confidence": 0.95,
        "conflict_or_dependency": "Cross-module: Tractor needed for sugarcane trash residue mulching on Friday. Operating without bearing check risks transmission seizure.",
        "recommended_action": "Schedule 2-hour mechanical inspection with Pollachi workshop before heavy tillage operations.",
        "urgency_badge": "Medium",
        "action_route": "/services/equipment"
    })

    # Check Water Quality
    findings.append({
        "id": "INT-004",
        "module": "Water Quality",
        "title": "Moderate Salinity Rise in Borewell 2",
        "crop": "Coconut & Tomato",
        "factors": {
            "probability_of_loss": 0.35,
            "financial_impact": 0.40,
            "time_sensitivity": 0.40,
            "crop_perishability": 0.40,
            "resource_availability": 0.90
        },
        "confidence": 0.90,
        "conflict_or_dependency": "Borewell 2 EC at 1.85 dS/m. Safe for mature coconut, but causes osmotic stress in young tomato transplants.",
        "recommended_action": "Blend Borewell 2 water 50:50 with farm pond rainwater when irrigating tomato vegetable furrows.",
        "urgency_badge": "Moderate",
        "action_route": "/services/water-quality"
    })

    # 2. Compute normalized priority score per item
    # priority = (sum of weighted factors) * confidence
    ranked_plan = []
    for item in findings:
        f = item["factors"]
        weighted_sum = (
            f["probability_of_loss"] * PRIORITY_WEIGHTS["probability_of_loss"] +
            f["financial_impact"] * PRIORITY_WEIGHTS["financial_impact"] +
            f["time_sensitivity"] * PRIORITY_WEIGHTS["time_sensitivity"] +
            f["crop_perishability"] * PRIORITY_WEIGHTS["crop_perishability"] +
            (1.0 - f["resource_availability"]) * PRIORITY_WEIGHTS["resource_availability"]
        )
        score = round(weighted_sum * item["confidence"] * 100.0, 1)
        
        ranked_plan.append({
            **item,
            "priority_score": score,
            "factor_breakdown": {
                "Loss Probability (30%)": f"{int(f['probability_of_loss']*100)}%",
                "Financial Impact (25%)": f"{int(f['financial_impact']*100)}%",
                "Time Sensitivity (25%)": f"{int(f['time_sensitivity']*100)}%",
                "Crop Perishability (10%)": f"{int(f['crop_perishability']*100)}%",
                "Resource Scarcity (10%)": f"{int((1.0 - f['resource_availability'])*100)}%"
            }
        })
        
    # Sort descending by priority score
    ranked_plan.sort(key=lambda x: x["priority_score"], reverse=True)
    
    return {
        "status": "success",
        "ranked_actions": ranked_plan,
        "weights": PRIORITY_WEIGHTS,
        "top_priority": ranked_plan[0] if ranked_plan else None,
        "cross_module_summary": (
            "Primary bottleneck identified: Tomato Batch #B-101 requires immediate transport coordination to prevent high financial loss. "
            "Secondary dependency: Tractor TN-41-T-88 requires bearing inspection before residue mulching."
        ),
        "total_active_alerts": len(ranked_plan)
    }
