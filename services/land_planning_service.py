import os
import json
from services.gemini_service import ask_agricultural_assistant

# Agronomic parameters per acre for land planning calculations
AGRONOMIC_SPECS = {
    "Tomato": {
        "seed_rate_kg_per_acre": 0.12,  # 120 grams hybrid seed
        "spacing_cm": "90 cm × 60 cm",
        "plant_population_per_acre": 7400,
        "urea_kg_per_acre": 110,
        "dap_kg_per_acre": 75,
        "mop_kg_per_acre": 60,
        "cultivation_cost_per_acre": 35000,
        "labour_cost_per_acre": 22000,
        "irrigation_cost_per_acre": 8000,
        "expected_yield_tonnes_per_acre": 22.0,
        "expected_market_price_per_tonne": 18000,
        "harvest_duration_days": 120
    },
    "Paddy (Rice)": {
        "seed_rate_kg_per_acre": 18.0,
        "spacing_cm": "20 cm × 15 cm",
        "plant_population_per_acre": 133000,
        "urea_kg_per_acre": 90,
        "dap_kg_per_acre": 50,
        "mop_kg_per_acre": 40,
        "cultivation_cost_per_acre": 16000,
        "labour_cost_per_acre": 14000,
        "irrigation_cost_per_acre": 6000,
        "expected_yield_tonnes_per_acre": 2.8,
        "expected_market_price_per_tonne": 23000,
        "harvest_duration_days": 135
    },
    "Maize (Corn)": {
        "seed_rate_kg_per_acre": 8.0,
        "spacing_cm": "60 cm × 20 cm",
        "plant_population_per_acre": 33000,
        "urea_kg_per_acre": 120,
        "dap_kg_per_acre": 65,
        "mop_kg_per_acre": 45,
        "cultivation_cost_per_acre": 14000,
        "labour_cost_per_acre": 9000,
        "irrigation_cost_per_acre": 5000,
        "expected_yield_tonnes_per_acre": 3.4,
        "expected_market_price_per_tonne": 21000,
        "harvest_duration_days": 105
    },
    "Cotton": {
        "seed_rate_kg_per_acre": 1.8,
        "spacing_cm": "90 cm × 60 cm",
        "plant_population_per_acre": 7400,
        "urea_kg_per_acre": 85,
        "dap_kg_per_acre": 50,
        "mop_kg_per_acre": 40,
        "cultivation_cost_per_acre": 22000,
        "labour_cost_per_acre": 16000,
        "irrigation_cost_per_acre": 7000,
        "expected_yield_tonnes_per_acre": 1.4,
        "expected_market_price_per_tonne": 68000,
        "harvest_duration_days": 165
    },
    "Groundnut": {
        "seed_rate_kg_per_acre": 45.0,  # kernel weight
        "spacing_cm": "30 cm × 10 cm",
        "plant_population_per_acre": 133000,
        "urea_kg_per_acre": 25,
        "dap_kg_per_acre": 45,
        "mop_kg_per_acre": 40,
        "cultivation_cost_per_acre": 18000,
        "labour_cost_per_acre": 12000,
        "irrigation_cost_per_acre": 5000,
        "expected_yield_tonnes_per_acre": 1.6,
        "expected_market_price_per_tonne": 65000,
        "harvest_duration_days": 115
    },
    "Sugarcane": {
        "seed_rate_kg_per_acre": 3000.0,  # Sett weight / ~25000 setts
        "spacing_cm": "120 cm × 60 cm",
        "plant_population_per_acre": 5500,
        "urea_kg_per_acre": 250,
        "dap_kg_per_acre": 110,
        "mop_kg_per_acre": 120,
        "cultivation_cost_per_acre": 38000,
        "labour_cost_per_acre": 26000,
        "irrigation_cost_per_acre": 14000,
        "expected_yield_tonnes_per_acre": 55.0,
        "expected_market_price_per_tonne": 3200,
        "harvest_duration_days": 340
    },
    "Onion": {
        "seed_rate_kg_per_acre": 4.0,
        "spacing_cm": "15 cm × 10 cm",
        "plant_population_per_acre": 266000,
        "urea_kg_per_acre": 80,
        "dap_kg_per_acre": 60,
        "mop_kg_per_acre": 50,
        "cultivation_cost_per_acre": 28000,
        "labour_cost_per_acre": 20000,
        "irrigation_cost_per_acre": 7000,
        "expected_yield_tonnes_per_acre": 13.0,
        "expected_market_price_per_tonne": 22000,
        "harvest_duration_days": 120
    },
    "Banana": {
        "seed_rate_kg_per_acre": 1000.0,  # ~1000 suckers / TC plants
        "spacing_cm": "200 cm × 200 cm",
        "plant_population_per_acre": 1000,
        "urea_kg_per_acre": 220,
        "dap_kg_per_acre": 90,
        "mop_kg_per_acre": 250,
        "cultivation_cost_per_acre": 55000,
        "labour_cost_per_acre": 30000,
        "irrigation_cost_per_acre": 16000,
        "expected_yield_tonnes_per_acre": 38.0,
        "expected_market_price_per_tonne": 17000,
        "harvest_duration_days": 320
    }
}

UNIT_TO_ACRES = {
    "acre": 1.0,
    "hectare": 2.47105,
    "cent": 0.01,
    "sqm": 0.000247105
}

def calculate_land_plan(data, farmer_context=None):
    raw_area = float(data.get("total_area", 4.0))
    unit = data.get("area_unit", "acre").lower()
    conversion_factor = UNIT_TO_ACRES.get(unit, 1.0)
    total_acres = round(raw_area * conversion_factor, 2)
    
    crops_input = data.get("crop_allocations", [])
    if not crops_input:
        # Default smart diversification: 50% Tomato, 30% Maize, 20% Groundnut
        crops_input = [
            {"crop_name": "Tomato", "percentage": 50},
            {"crop_name": "Maize (Corn)", "percentage": 30},
            {"crop_name": "Groundnut", "percentage": 20}
        ]
        
    allocations = []
    total_cost = 0.0
    total_revenue = 0.0
    total_seeds_kg = 0.0
    total_fertilizer_urea = 0.0
    total_fertilizer_dap = 0.0
    total_fertilizer_mop = 0.0
    
    for c in crops_input:
        c_name = c.get("crop_name", "Tomato")
        pct = float(c.get("percentage", 0))
        c_acres = round(total_acres * (pct / 100.0), 2)
        if c_acres <= 0:
            continue
            
        spec = AGRONOMIC_SPECS.get(c_name, AGRONOMIC_SPECS["Tomato"])
        
        seeds_needed = round(spec["seed_rate_kg_per_acre"] * c_acres, 2)
        plant_pop = int(spec["plant_population_per_acre"] * c_acres)
        urea_needed = round(spec["urea_kg_per_acre"] * c_acres, 1)
        dap_needed = round(spec["dap_kg_per_acre"] * c_acres, 1)
        mop_needed = round(spec["mop_kg_per_acre"] * c_acres, 1)
        
        c_cult_cost = round(spec["cultivation_cost_per_acre"] * c_acres, 0)
        c_labour_cost = round(spec["labour_cost_per_acre"] * c_acres, 0)
        c_irrig_cost = round(spec["irrigation_cost_per_acre"] * c_acres, 0)
        c_total_cost = c_cult_cost + c_labour_cost + c_irrig_cost
        
        c_exp_yield = round(spec["expected_yield_tonnes_per_acre"] * c_acres, 1)
        c_exp_rev = round(c_exp_yield * spec["expected_market_price_per_tonne"], 0)
        c_net_profit = round(c_exp_rev - c_total_cost, 0)
        c_roi = round((c_net_profit / c_total_cost * 100) if c_total_cost > 0 else 0, 1)
        
        allocations.append({
            "crop_name": c_name,
            "percentage": pct,
            "allocated_acres": c_acres,
            "spacing": spec["spacing_cm"],
            "seed_required_kg": seeds_needed,
            "estimated_plant_population": plant_pop,
            "fertilizer_req": {
                "urea_kg": urea_needed,
                "dap_kg": dap_needed,
                "mop_kg": mop_needed
            },
            "costs": {
                "cultivation": c_cult_cost,
                "labour": c_labour_cost,
                "irrigation": c_irrig_cost,
                "total": c_total_cost
            },
            "expected_yield_tonnes": c_exp_yield,
            "expected_revenue": c_exp_rev,
            "net_profit": c_net_profit,
            "roi_percentage": c_roi,
            "duration_days": spec["harvest_duration_days"]
        })
        
        total_cost += c_total_cost
        total_revenue += c_exp_rev
        total_seeds_kg += seeds_needed
        total_fertilizer_urea += urea_needed
        total_fertilizer_dap += dap_needed
        total_fertilizer_mop += mop_needed
        
    net_farm_profit = round(total_revenue - total_cost, 0)
    overall_roi = round((net_farm_profit / total_cost * 100) if total_cost > 0 else 0, 1)
    
    summary = {
        "total_area_input": raw_area,
        "input_unit": unit,
        "total_acres": total_acres,
        "total_cultivation_cost": round(total_cost, 0),
        "total_expected_revenue": round(total_revenue, 0),
        "total_net_profit": net_farm_profit,
        "overall_roi_percentage": overall_roi,
        "total_fertilizer": {
            "urea_kg": round(total_fertilizer_urea, 1),
            "dap_kg": round(total_fertilizer_dap, 1),
            "mop_kg": round(total_fertilizer_mop, 1)
        }
    }
    
    # Gemini AI Planning Advice
    crop_names = [a["crop_name"] for a in allocations]
    prompt = (
        f"You are SmartFarm 360's Agricultural Land Planning Specialist. "
        f"A farmer has planned {total_acres} acres divided among: {crop_names}. "
        f"Projected Total Expenditure: Rs. {summary['total_cultivation_cost']}. "
        f"Projected Revenue: Rs. {summary['total_expected_revenue']}. "
        f"Projected Net Profit: Rs. {summary['total_net_profit']} (ROI: {summary['overall_roi_percentage']}%). "
        f"In 3 concise bullet points: 1. Evaluate this multi-crop intercropping/diversification balance, "
        f"2. Suggest cash flow optimization between short-cycle and long-cycle crops, "
        f"3. Highlight a key labor or staggered harvesting recommendation."
    )
    gemini_resp = ask_agricultural_assistant(prompt, context=farmer_context)
    gemini_analysis = gemini_resp.get("reply", "Multi-crop allocation optimizes risk by balancing high-value horticultural crops with stable pulses/cereals.")
    
    return {
        "summary": summary,
        "allocations": allocations,
        "gemini_analysis": gemini_analysis,
        "status": "success"
    }

SUPPORTED_CROPS = [
    {"key": "rice", "name": "Paddy / Rice"},
    {"key": "tomato", "name": "Tomato"},
    {"key": "maize", "name": "Maize / Corn"},
    {"key": "cotton", "name": "Cotton"},
    {"key": "sugarcane", "name": "Sugarcane"},
    {"key": "groundnut", "name": "Groundnut"},
    {"key": "banana", "name": "Banana"},
    {"key": "chilli", "name": "Chilli"}
]

CROP_KEY_MAP = {
    "rice": "Paddy (Rice)",
    "paddy": "Paddy (Rice)",
    "tomato": "Tomato",
    "maize": "Maize (Corn)",
    "corn": "Maize (Corn)",
    "cotton": "Cotton",
    "sugarcane": "Sugarcane",
    "groundnut": "Groundnut",
    "banana": "Banana",
    "chilli": "Chilli"
}

def calculate_multi_crop_plan(total_area=4.0, area_unit="acre", allocations=None, soil_type="Clay Loam", irrigation_available="Drip", budget=150000.0, season="Kharif"):
    total_area = float(total_area or 4.0)
    unit = (area_unit or "acre").lower()
    conv = UNIT_TO_ACRES.get(unit, 1.0)
    total_acres = round(total_area * conv, 2)
    
    if not allocations:
        allocations = [{"crop": "rice", "allocated_pct": 50}, {"crop": "tomato", "allocated_pct": 50}]
        
    crop_allocations_input = []
    for a in allocations:
        raw_crop = a.get("crop", "rice").lower()
        pct = float(a.get("allocated_pct", 50))
        canonical = CROP_KEY_MAP.get(raw_crop, "Paddy (Rice)")
        crop_allocations_input.append({"crop_name": canonical, "percentage": pct})
        
    raw_res = calculate_land_plan({
        "total_area": total_area,
        "area_unit": unit,
        "crop_allocations": crop_allocations_input
    })
    
    # Format according to template & test expectations
    crop_breakdown = []
    for item in raw_res["allocations"]:
        c_acres = item["allocated_acres"]
        crop_breakdown.append({
            "crop_name": item["crop_name"],
            "allocated_percentage": item["percentage"],
            "allocated_acres": c_acres,
            "duration_days": item["duration_days"],
            "plant_spacing_cm": item["spacing"],
            "seed_rate_kg": item["seed_required_kg"],
            "seed_rate_per_acre_kg": round(item["seed_required_kg"] / c_acres, 2) if c_acres > 0 else 1.0,
            "estimated_plant_population": item["estimated_plant_population"],
            "fertilizer_requirement_kg": {
                "nitrogen_n_kg": int(item["fertilizer_req"]["urea_kg"] * 0.46),
                "phosphorus_p_kg": int(item["fertilizer_req"]["dap_kg"] * 0.46),
                "potassium_k_kg": int(item["fertilizer_req"]["mop_kg"] * 0.60)
            },
            "fertilizer_commercial_bags": {
                "urea_kg": item["fertilizer_req"]["urea_kg"],
                "dap_kg": item["fertilizer_req"]["dap_kg"],
                "mop_kg": item["fertilizer_req"]["mop_kg"]
            },
            "financials": {
                "cultivation_cost": item["costs"]["cultivation"],
                "labour_cost": item["costs"]["labour"],
                "irrigation_cost": item["costs"]["irrigation"],
                "total_cost": item["costs"]["total"],
                "revenue": item["expected_revenue"],
                "net_profit": item["net_profit"]
            },
            "expected_yield_total_quintals": int(item["expected_yield_tonnes"] * 10),
            "expected_yield_range_quintals_per_acre": f"{int(item['expected_yield_tonnes']*10/c_acres)}-{int(item['expected_yield_tonnes']*10/c_acres + 5)}" if c_acres > 0 else "25-30"
        })
        
    s = raw_res["summary"]
    return {
        "land_summary": {
            "total_input_area": total_area,
            "input_unit": unit,
            "acres_standardized": total_acres,
            "soil_type": soil_type,
            "irrigation_source": irrigation_available,
            "season": season
        },
        "crop_breakdown": crop_breakdown,
        "financials": {
            "total_budget": float(budget or 150000.0),
            "total_expenditure": s["total_cultivation_cost"],
            "expected_revenue": s["total_expected_revenue"],
            "estimated_profit": s["total_net_profit"],
            "roi_percentage": s["overall_roi_percentage"],
            "is_profitable": s["total_net_profit"] > 0
        },
        "gemini_analysis": raw_res.get("gemini_analysis", "")
    }

def explain_land_plan_gemini(plan_data):
    from services.gemini_service import ask_gemini
    land = plan_data.get("land_summary", {})
    fin = plan_data.get("financials", {})
    crops = [c.get("crop_name", "") + f" ({c.get('allocated_acres', '')} ac)" for c in plan_data.get("crop_breakdown", [])]
    
    prompt = (
        f"You are SmartFarm 360's Senior Agricultural Land Planning Specialist. "
        f"A farmer has planned {land.get('acres_standardized', 4.0)} acres in {land.get('season', 'Kharif')} divided among: {', '.join(crops)}. "
        f"Total Expenditure: Rs. {fin.get('total_expenditure')}, Expected Revenue: Rs. {fin.get('expected_revenue')}, Net Profit: Rs. {fin.get('estimated_profit')}. "
        f"Provide a clear agronomic evaluation: "
        f"1. How this crop combination mitigates agricultural and price risk. "
        f"2. Labor and machinery scheduling between the selected crops. "
        f"3. Practical recommendations for maximizing net profit per acre."
    )
    return ask_gemini(prompt)

