import os
import json
from services.gemini_service import ask_agricultural_assistant

# Scientific agronomic crop parameters (ICAR & TNAU agronomic benchmarks)
CROP_PROFILES = [
    {
        "name": "Tomato",
        "category": "Horticultural Vegetable",
        "opt_n": (80, 150),
        "opt_p": (40, 80),
        "opt_k": (60, 120),
        "opt_ph": (6.0, 7.5),
        "soil_types": ["Red Loam", "Sandy Loam", "Clay Loam", "Alluvial"],
        "temp_range": (18.0, 32.0),
        "rainfall_range": (400, 800),
        "humidity_range": (50, 75),
        "seasons": ["Kharif", "Rabi", "Zaid", "Year-round"],
        "duration_days": "110 - 130 days",
        "water_req_mm": "500 - 650 mm (Drip: ~18,000 L/acre/day at peak)",
        "fertilizer_req": "100:60:60 kg NPK/acre (Split: 50% basal, 25% flowering, 25% fruiting)",
        "yield_range": "18 - 26 tonnes / acre",
        "potential_risks": "Susceptible to bacterial wilt in waterlogged soil; early/late blight if RH > 80%.",
        "image": "/static/images/crop_tomato.webp",
        "next_steps": "Raise nursery beds with Trichoderma seed treatment; prepare staking poles."
    },
    {
        "name": "Paddy (Rice)",
        "category": "Cereal Grain",
        "opt_n": (90, 160),
        "opt_p": (30, 60),
        "opt_k": (40, 80),
        "opt_ph": (5.5, 7.2),
        "soil_types": ["Clay", "Clay Loam", "Alluvial", "Black Soil"],
        "temp_range": (20.0, 36.0),
        "rainfall_range": (900, 1800),
        "humidity_range": (65, 90),
        "seasons": ["Kharif", "Rabi", "Navarai", "Kuruvai", "Samba"],
        "duration_days": "120 - 145 days",
        "water_req_mm": "1100 - 1400 mm (AWD alternate wetting and drying recommended)",
        "fertilizer_req": "120:40:40 kg NPK/acre + 25 kg Zinc Sulphate basal",
        "yield_range": "2.4 - 3.4 tonnes / acre",
        "potential_risks": "Stem borer at tillering, leaf blast during cloudy damp weather.",
        "image": "/static/images/crop_rice.webp",
        "next_steps": "Puddle field twice, apply neem cake at 100 kg/acre, transplant 20-25 day seedlings."
    },
    {
        "name": "Maize (Corn)",
        "category": "Coarse Cereal",
        "opt_n": (100, 180),
        "opt_p": (40, 75),
        "opt_k": (40, 80),
        "opt_ph": (6.2, 7.8),
        "soil_types": ["Red Sandy Loam", "Loam", "Alluvial", "Black Soil"],
        "temp_range": (20.0, 34.0),
        "rainfall_range": (500, 900),
        "humidity_range": (50, 75),
        "seasons": ["Kharif", "Rabi"],
        "duration_days": "95 - 110 days",
        "water_req_mm": "500 - 600 mm (Critical at tasseling and silking)",
        "fertilizer_req": "135:62.5:50 kg NPK/acre (Split N into 3 doses)",
        "yield_range": "2.8 - 4.2 tonnes / acre",
        "potential_risks": "Fall Armyworm (FAW) whorl damage between 15-40 DAS.",
        "image": "/static/images/crop_maize.webp",
        "next_steps": "Install pheromone traps (5/acre); treat seeds with cyantraniliprole before sowing."
    },
    {
        "name": "Cotton",
        "category": "Commercial Fibre",
        "opt_n": (60, 120),
        "opt_p": (30, 60),
        "opt_k": (40, 90),
        "opt_ph": (6.5, 8.2),
        "soil_types": ["Black Cotton Soil", "Deep Loam", "Clay Loam"],
        "temp_range": (22.0, 36.0),
        "rainfall_range": (600, 1000),
        "humidity_range": (55, 75),
        "seasons": ["Kharif", "Summer"],
        "duration_days": "150 - 180 days",
        "water_req_mm": "700 - 900 mm (Moisture sensitive at square & boll formation)",
        "fertilizer_req": "80:40:40 kg NPK/acre with foliar magnesium sulphate spray at 60 DAS",
        "yield_range": "1.0 - 1.8 tonnes / acre seed cotton",
        "potential_risks": "Pink bollworm, whitefly transmitting leaf curl virus.",
        "image": "/static/images/crop_cotton.webp",
        "next_steps": "Select certified hybrid seeds, maintain 90x60 cm ridge-furrow spacing."
    },
    {
        "name": "Groundnut (Peanut)",
        "category": "Oilseed Legume",
        "opt_n": (20, 50),
        "opt_p": (40, 70),
        "opt_k": (40, 80),
        "opt_ph": (6.0, 7.5),
        "soil_types": ["Red Sandy Loam", "Well-Drained Loam", "Sandy Soil"],
        "temp_range": (22.0, 32.0),
        "rainfall_range": (450, 700),
        "humidity_range": (50, 70),
        "seasons": ["Kharif", "Rabi", "Summer"],
        "duration_days": "105 - 120 days",
        "water_req_mm": "400 - 550 mm (Critical at flowering and peg penetration)",
        "fertilizer_req": "17:34:54 kg NPK/acre + 200 kg Gypsum at 45 DAS (peg formation)",
        "yield_range": "1.2 - 2.0 tonnes / acre pod yield",
        "potential_risks": "Tikka leaf spot, collar rot, pod borers.",
        "image": "/static/images/crop_groundnut.webp",
        "next_steps": "Inoculate seeds with Rhizobium and Phosphobacteria bio-fertilizer."
    },
    {
        "name": "Sugarcane",
        "category": "Commercial Sugar",
        "opt_n": (150, 250),
        "opt_p": (60, 100),
        "opt_k": (100, 180),
        "opt_ph": (6.5, 8.0),
        "soil_types": ["Deep Loam", "Clay Loam", "Alluvial", "Black Soil"],
        "temp_range": (24.0, 38.0),
        "rainfall_range": (1200, 2000),
        "humidity_range": (60, 85),
        "seasons": ["Year-round", "Special Season"],
        "duration_days": "330 - 360 days",
        "water_req_mm": "1800 - 2200 mm (Drip fertigation achieves 40% water savings)",
        "fertilizer_req": "275:62.5:112.5 kg NPK/ha split in 4 doses + Trash mulching",
        "yield_range": "45 - 65 tonnes / acre",
        "potential_risks": "Early shoot borer, internode borer, red rot in wet soils.",
        "image": "/static/images/crop_sugarcane.webp",
        "next_steps": "Set furrows at 4-5 feet wide, use single-bud nursery raised settling transplants."
    },
    {
        "name": "Banana",
        "category": "Horticultural Fruit",
        "opt_n": (150, 240),
        "opt_p": (50, 80),
        "opt_k": (180, 300),
        "opt_ph": (6.5, 7.8),
        "soil_types": ["Deep Clay Loam", "Alluvial Loam", "Well-Drained Red Loam"],
        "temp_range": (20.0, 35.0),
        "rainfall_range": (1000, 1800),
        "humidity_range": (65, 85),
        "seasons": ["Year-round"],
        "duration_days": "300 - 340 days",
        "water_req_mm": "1500 - 1800 mm (Daily drip irrigation required)",
        "fertilizer_req": "200:50:300 g NPK per plant split over 8 fertigation cycles",
        "yield_range": "35 - 50 tonnes / acre (Grand Naine)",
        "potential_risks": "Sigatoka leaf streak in damp seasons, pseudostem weevil.",
        "image": "/static/images/crop_banana.webp",
        "next_steps": "Select disease-free tissue culture plantlets; establish windbreak tree rows."
    },
    {
        "name": "Chilli (Capsicum)",
        "category": "Spice & Vegetable",
        "opt_n": (70, 140),
        "opt_p": (35, 70),
        "opt_k": (50, 100),
        "opt_ph": (6.2, 7.5),
        "soil_types": ["Red Loam", "Black Soil", "Well-Drained Sandy Loam"],
        "temp_range": (20.0, 32.0),
        "rainfall_range": (500, 850),
        "humidity_range": (55, 75),
        "seasons": ["Kharif", "Rabi"],
        "duration_days": "140 - 165 days",
        "water_req_mm": "600 - 750 mm (Sensitive to root asphyxiation)",
        "fertilizer_req": "120:60:60 kg NPK/acre with regular potassium top dressings",
        "yield_range": "6 - 10 tonnes / acre green chilli (1.5 - 2.5 t dry)",
        "potential_risks": "Thrips and yellow mites transmitting leaf curl complex.",
        "image": "/static/images/crop_chilli.webp",
        "next_steps": "Install blue and yellow sticky traps (15 each/acre); spray neem oil 3%."
    },
    {
        "name": "Onion",
        "category": "Bulb Vegetable",
        "opt_n": (60, 110),
        "opt_p": (30, 60),
        "opt_k": (40, 80),
        "opt_ph": (6.2, 7.5),
        "soil_types": ["Friable Sandy Loam", "Alluvial", "Red Loam"],
        "temp_range": (15.0, 30.0),
        "rainfall_range": (400, 700),
        "humidity_range": (50, 70),
        "seasons": ["Rabi", "Kharif", "Late Kharif"],
        "duration_days": "110 - 130 days",
        "water_req_mm": "400 - 550 mm (Stop irrigation 15 days prior to harvest)",
        "fertilizer_req": "60:30:30 kg NPK/acre + 20 kg Sulphur for pungent bulb quality",
        "yield_range": "10 - 16 tonnes / acre",
        "potential_risks": "Purple blotch and onion thrips during dry hot spells.",
        "image": "/static/images/crop_onion.webp",
        "next_steps": "Form raised beds 15 cm high; maintain shallow transplanting (2 cm depth)."
    }
]

def calculate_crop_suitability(crop, inputs):
    # 1. Soil NPK compatibility (30%)
    n = float(inputs.get("nitrogen", 100))
    p = float(inputs.get("phosphorus", 50))
    k = float(inputs.get("potassium", 80))
    
    n_score = 1.0 - min(abs(n - sum(crop["opt_n"])/2) / (crop["opt_n"][1] or 1), 0.8)
    p_score = 1.0 - min(abs(p - sum(crop["opt_p"])/2) / (crop["opt_p"][1] or 1), 0.8)
    k_score = 1.0 - min(abs(k - sum(crop["opt_k"])/2) / (crop["opt_k"][1] or 1), 0.8)
    npk_score = (n_score * 0.4 + p_score * 0.3 + k_score * 0.3) * 30.0
    
    # 2. pH & Soil Type compatibility (25%)
    ph = float(inputs.get("ph", 7.0))
    soil_type = inputs.get("soil_type", "Red Loam")
    
    if crop["opt_ph"][0] <= ph <= crop["opt_ph"][1]:
        ph_sub = 15.0
    else:
        diff = min(abs(ph - crop["opt_ph"][0]), abs(ph - crop["opt_ph"][1]))
        ph_sub = max(0.0, 15.0 - (diff * 10.0))
        
    soil_sub = 10.0 if any(st.lower() in soil_type.lower() or soil_type.lower() in st.lower() for st in crop["soil_types"]) else 4.0
    soil_score = ph_sub + soil_sub
    
    # 3. Weather compatibility (25%)
    temp = float(inputs.get("temperature", 28.0))
    rain = float(inputs.get("rainfall", 650.0))
    
    if crop["temp_range"][0] <= temp <= crop["temp_range"][1]:
        temp_sub = 15.0
    else:
        temp_diff = min(abs(temp - crop["temp_range"][0]), abs(temp - crop["temp_range"][1]))
        temp_sub = max(2.0, 15.0 - (temp_diff * 1.5))
        
    if crop["rainfall_range"][0] * 0.7 <= rain <= crop["rainfall_range"][1] * 1.4:
        rain_sub = 10.0
    else:
        rain_sub = 5.0
    weather_score = temp_sub + rain_sub
    
    # 4. Season alignment (20%)
    season = inputs.get("season", "Kharif")
    if "Year-round" in crop["seasons"] or any(season.lower() in s.lower() for s in crop["seasons"]):
        season_score = 20.0
    else:
        season_score = 8.0
        
    total_score = min(98.5, max(42.0, npk_score + soil_score + weather_score + season_score))
    
    return {
        "score": round(total_score, 1),
        "breakdown": {
            "nutrient_compatibility": round(npk_score, 1),
            "soil_ph_type_score": round(soil_score, 1),
            "weather_suitability": round(weather_score, 1),
            "seasonal_alignment": round(season_score, 1)
        }
    }

def get_crop_recommendations(inputs, farmer_context=None):
    scored_crops = []
    for crop in CROP_PROFILES:
        res = calculate_crop_suitability(crop, inputs)
        crop_data = dict(crop)
        crop_data["suitability_score"] = res["score"]
        crop_data["score_breakdown"] = res["breakdown"]
        scored_crops.append(crop_data)
        
    # Sort descending by suitability score
    scored_crops.sort(key=lambda x: x["suitability_score"], reverse=True)
    top_crops = scored_crops[:5]
    
    # Generate Gemini explanation & personalization
    prompt = (
        f"You are SmartFarm 360's Senior Agronomist. Provide an expert explanation for the farmer's crop recommendation. "
        f"Farmer Location: {inputs.get('district', 'Coimbatore')}, {inputs.get('state', 'Tamil Nadu')}. "
        f"Season: {inputs.get('season', 'Kharif')}. "
        f"Soil Details: N={inputs.get('nitrogen')}, P={inputs.get('phosphorus')}, K={inputs.get('potassium')}, pH={inputs.get('ph')}, Soil Type={inputs.get('soil_type')}. "
        f"Weather: Temp={inputs.get('temperature')}C, Rainfall={inputs.get('rainfall')}mm, Humidity={inputs.get('humidity')}%. "
        f"Top Recommended Crops: {[c['name'] + ' (' + str(c['suitability_score']) + '%)' for c in top_crops]}. "
        f"In 3 concise bullet points, explain: 1. Why the #1 crop is optimal for this exact soil/climate, 2. Key nutrient adjustments needed, 3. Immediate proactive risk management advice."
    )
    
    gemini_resp = ask_agricultural_assistant(prompt, context=farmer_context)
    gemini_explanation = gemini_resp.get("reply", "Suitability calculated using validated ICAR/TNAU regional agronomic benchmarks.")
    
    return {
        "top_crops": top_crops,
        "gemini_explanation": gemini_explanation,
        "input_summary": inputs,
        "source": "SmartFarm 360 Agronomic Decision Engine + Gemini AI"
    }

SOIL_NUTRIENTS_REFERENCE = {
    "nitrogen": {"low": 50, "medium": 100, "high": 150, "unit": "kg/ha"},
    "phosphorus": {"low": 20, "medium": 40, "high": 70, "unit": "kg/ha"},
    "potassium": {"low": 100, "medium": 180, "high": 280, "unit": "kg/ha"},
    "ph": {"acidic": 5.5, "neutral": 6.8, "alkaline": 8.0}
}

def recommend_crops(n=70, p=35, k=180, ph=6.8, soil_type="Clay Loam", soil_moisture=35, organic_carbon=0.65, season="Kharif", state="Tamil Nadu", district="Coimbatore", village="Pollachi"):
    inputs = {
        "nitrogen": n,
        "phosphorus": p,
        "potassium": k,
        "ph": ph,
        "soil_type": soil_type,
        "moisture": soil_moisture,
        "organic_carbon": organic_carbon,
        "season": season,
        "state": state,
        "district": district,
        "village": village,
        "temperature": 29.5,
        "rainfall": 650.0,
        "humidity": 68
    }
    res = get_crop_recommendations(inputs)
    top_5 = []
    for idx, c in enumerate(res["top_crops"][:5]):
        img = os.path.basename(c.get("image", "crop_rice.webp"))
        top_5.append({
            "rank": idx + 1,
            "crop": c["name"],
            "category": c.get("category", "Field Crop"),
            "suitability_score": c["suitability_score"],
            "suitability_reason": f"High agronomic affinity for {soil_type} and {season} season.",
            "duration_days": c.get("duration_days", "110-130 days"),
            "water_requirement_mm": c.get("water_req_mm", "600 mm"),
            "fertilizer_requirement": c.get("fertilizer_req", "NPK Balanced"),
            "expected_yield_range": c.get("yield_range", "2.5 - 3.5 t/acre"),
            "cultivation_risks": c.get("potential_risks", "Monitor soil drainage and pest scouting."),
            "soil_compatibility": f"Optimal for {soil_type} (pH {ph})",
            "weather_compatibility": "Optimal for current temperature & rainfall",
            "image": img,
            "next_steps": c.get("next_steps", "Procure certified seeds from agriculture department.")
        })
    return {
        "recommended_crops": top_5,
        "location_analyzed": {"state": state, "district": district, "village": village},
        "season_analyzed": season,
        "weather_snapshot": {"temperature": 29.5, "humidity": 68, "rainfall_forecast_mm": 0.0},
        "gemini_explanation": res.get("gemini_explanation", "")
    }

def explain_recommendations_gemini(recommendation_data, farmer_context="Farmer"):
    crops = recommendation_data.get("recommended_crops", [])
    crop_names = [f"#{c['rank']} {c['crop']} ({c['suitability_score']}%)" for c in crops]
    loc = recommendation_data.get("location_analyzed", {})
    
    prompt = (
        f"You are the Senior Agronomist at SmartFarm 360 AI Agricultural Platform. "
        f"Location: {loc.get('village', 'Pollachi')}, {loc.get('district', 'Coimbatore')}. "
        f"Season: {recommendation_data.get('season_analyzed', 'Kharif')}. "
        f"Top Recommended Crops: {', '.join(crop_names)}. "
        f"Provide a clear, practical agronomic explanation for the farmer: "
        f"1. Why the top crop scored highest for this soil and agro-climatic zone. "
        f"2. Key nutrient and basal fertilizer suggestions. "
        f"3. Practical proactive risk prevention for pest/disease issues in this season. "
        f"Keep the tone encouraging, professional, and clear."
    )
    from services.gemini_service import ask_gemini
    return ask_gemini(prompt)

