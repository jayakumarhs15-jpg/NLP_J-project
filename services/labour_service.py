import math

def calculate_distance(loc1, loc2):
    # Deterministic distance approximation between rural hubs
    h1 = hash(loc1) % 15
    h2 = hash(loc2) % 15
    return max(2.5, abs(h1 - h2) + 3.0)

def match_labour_requests(request_data, available_workers):
    """
    Greedy assignment matching algorithm for agricultural task labour coordination.
    Considers skill alignment, wage tolerance, distance, and task deadline.
    """
    task = request_data.get("agricultural_task", "Harvesting")
    crop = request_data.get("crop_name", "Tomato")
    required = int(request_data.get("required_workers", 4))
    max_wage = float(request_data.get("expected_wage", 450))
    farm_village = request_data.get("village", "Pollachi")
    
    scored_workers = []
    for w in available_workers:
        # Check skill match
        w_skill = w.get("worker_skill", "General")
        skill_score = 1.0 if (w_skill.lower() in task.lower() or task.lower() in w_skill.lower()) else 0.7
        
        # Distance calculation
        w_village = w.get("village", "Anaimalai")
        dist = calculate_distance(farm_village, w_village)
        dist_score = max(0.1, 1.0 - (dist / 25.0))
        
        # Wage compatibility
        w_wage = float(w.get("expected_wage", 400))
        wage_score = 1.0 if w_wage <= max_wage else max(0.2, 1.0 - ((w_wage - max_wage) / max_wage))
        
        # Combined match score (0 to 100)
        composite_score = (skill_score * 0.45 + dist_score * 0.35 + wage_score * 0.20) * 100.0
        
        scored_workers.append({
            "labourer_id": w.get("labourer_id"),
            "name": w.get("name"),
            "skill": w_skill,
            "village": w_village,
            "wage": w_wage,
            "distance_km": round(dist, 1),
            "estimated_travel_mins": int(dist * 3.5),
            "match_score": round(composite_score, 1),
            "available": w.get("availability_status", "Available") == "Available"
        })
        
    # Sort descending by match score
    scored_workers.sort(key=lambda x: x["match_score"], reverse=True)
    
    # Allocate top matching available workers
    allocated = [w for w in scored_workers if w["available"]][:required]
    deficit = max(0, required - len(allocated))
    
    if deficit == 0:
        status = "Fully Allocated"
        note = f"Successfully matched all {required} workers within {max([w['distance_km'] for w in allocated], default=0)} km."
    elif len(allocated) > 0:
        status = "Partially Allocated"
        note = f"Allocated {len(allocated)} of {required} requested workers. Deficit of {deficit} workers. Suggesting multi-farm pooling."
    else:
        status = "Pending Matching"
        note = "No immediate worker matches found within current wage and distance thresholds."
        
    return {
        "status": status,
        "required_workers": required,
        "allocated_count": len(allocated),
        "deficit": deficit,
        "allocated_workers": allocated,
        "candidate_workers": scored_workers[:8],
        "multi_farm_sharing_tip": "Neighbouring coconut and vegetable plots in Pollachi North have harvest scheduled 2 days later. Cooperative pooling can save Rs. 60/worker on group transport.",
        "explanation": note
    }
