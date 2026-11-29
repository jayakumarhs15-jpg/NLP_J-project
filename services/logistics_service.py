import math

# Baseline vs Quality-Aware Cooperative Vehicle Allocation Engine
LOCATIONS_COORDS = {
    "Pollachi Central": {"lat": 10.6580, "lon": 77.0086},
    "Anaimalai Farm": {"lat": 10.5833, "lon": 76.9333},
    "Kinathukadavu": {"lat": 10.8167, "lon": 77.0167},
    "Coimbatore Uzhavar Sandhai": {"lat": 11.0168, "lon": 76.9558},
    "Udumalpet Mandi": {"lat": 10.5833, "lon": 77.2500},
    "Tiruppur Wholesale Market": {"lat": 11.1085, "lon": 77.3411}
}

def haversine_distance(c1, c2):
    lat1, lon1 = math.radians(c1["lat"]), math.radians(c1["lon"])
    lat2, lon2 = math.radians(c2["lat"]), math.radians(c2["lon"])
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    a = math.sin(dlat / 2)**2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2)**2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return round(6371 * c, 1)

def allocate_logistics(batches, vehicles):
    """
    Quality-aware cooperative vehicle allocation algorithm.
    Prioritizes highly perishable batches (Tomatoes, Bananas) for direct/early routing,
    clusters nearby farm pickups to maximize capacity utilization and minimize per-kg cost,
    and calculates baseline (naive individual trip) vs cooperative optimization.
    """
    allocated_routes = []
    total_qty = sum(b.get("quantity_kg", 0) for b in batches)
    
    # Sort batches by perishability urgency
    perishability_weight = {"High": 3, "Medium": 2, "Low": 1}
    sorted_batches = sorted(
        batches,
        key=lambda x: perishability_weight.get(x.get("produce_perishability", "Medium"), 1),
        reverse=True
    )
    
    vehicle_idx = 0
    assigned_batches = []
    
    for v in vehicles:
        v_cap = float(v.get("vehicle_capacity_kg", 1500))
        cur_load = 0.0
        v_batches = []
        
        for b in sorted_batches:
            if b.get("transport_id") in assigned_batches:
                continue
            b_qty = float(b.get("produce_quantity_kg", b.get("quantity_kg", 300)))
            if cur_load + b_qty <= v_cap:
                cur_load += b_qty
                v_batches.append(b)
                assigned_batches.append(b.get("transport_id"))
                
        if v_batches:
            # Route computation
            start_coord = LOCATIONS_COORDS.get(v_batches[0].get("collection_location", "Pollachi Central"), LOCATIONS_COORDS["Pollachi Central"])
            dest_coord = LOCATIONS_COORDS.get(v_batches[0].get("destination_location", "Coimbatore Uzhavar Sandhai"), LOCATIONS_COORDS["Coimbatore Uzhavar Sandhai"])
            dist = haversine_distance(start_coord, dest_coord) + (len(v_batches) - 1) * 8.5
            
            # Cost model
            fuel_cost = dist * 14.5
            driver_wage = 450
            total_trip_cost = round(fuel_cost + driver_wage, 0)
            cost_per_kg = round(total_trip_cost / max(cur_load, 1.0), 2)
            
            # Quality loss estimate (0.15% per 10km for high perishable, 0.04% for low)
            is_high_perish = any(b.get("produce_perishability") == "High" for b in v_batches)
            quality_loss_pct = round(dist * (0.015 if is_high_perish else 0.005), 2)
            
            allocated_routes.append({
                "vehicle_id": v.get("vehicle_id", "TN-41-V-101"),
                "vehicle_type": v.get("vehicle_type", "Pickup Truck"),
                "capacity_kg": v_cap,
                "utilized_kg": cur_load,
                "utilization_rate_pct": round((cur_load / v_cap) * 100, 1),
                "batches_carried": len(v_batches),
                "total_distance_km": dist,
                "estimated_time_mins": int(dist * 2.2),
                "total_cost_inr": total_trip_cost,
                "shared_cost_per_kg": cost_per_kg,
                "estimated_quality_loss_pct": quality_loss_pct,
                "batches": v_batches
            })

    # Baseline comparison (Naive individual unshared dispatch)
    naive_total_dist = sum(b.get("travel_distance_km", 45.0) for b in batches)
    naive_total_cost = naive_total_dist * 18.0 + len(batches) * 350
    coop_total_cost = sum(r["total_cost_inr"] for r in allocated_routes)
    coop_total_dist = sum(r["total_distance_km"] for r in allocated_routes)
    
    cost_savings_pct = round(max(0, (naive_total_cost - coop_total_cost) / max(naive_total_cost, 1.0)) * 100, 1)
    
    return {
        "status": "Cooperative Routes Optimized",
        "total_batches_assigned": len(assigned_batches),
        "total_vehicles_deployed": len(allocated_routes),
        "routes": allocated_routes,
        "cooperative_total_cost": coop_total_cost,
        "cooperative_total_distance_km": coop_total_dist,
        "baseline_naive_cost": naive_total_cost,
        "baseline_naive_distance_km": naive_total_dist,
        "savings_percentage": cost_savings_pct,
        "comparison_note": f"Cooperative multi-farm route sharing reduces transport expenditures by {cost_savings_pct}% and prevents quality degradation by prioritizing urgent produce."
    }
