"""
SmartFarm 360 - Livestock and Allied Farming Service
Comprehensive guidance across 6 subsections:
A. Cattle & Buffalo Management
B. Goat & Sheep Farming
C. Poultry Farming (Broiler, Layer & Desi)
D. Fish Farming (Aquaculture)
E. Beekeeping (Apiculture)
F. Feed & Health Guidance (Calculators, income estimators, veterinary reminders)
Includes strict veterinary advisory disclaimers.
"""

from services.gemini_service import ask_gemini

LIVESTOCK_MODULES = {
    "dairy": {
        "id": "dairy",
        "title": "Cattle & Buffalo Dairy Management",
        "subtitle": "Scientific dairy management for high milk yield, reproductive health, and clean milk production.",
        "icon": "fa-cow",
        "breeds": [
            {"name": "Gir", "origin": "Gujarat", "yield": "2,000 - 3,200 Litres/lactation", "desc": "Hardy indigenous Zebu breed, high heat tolerance, rich A2 milk with 4.5-5.0% fat."},
            {"name": "Sahiwal", "origin": "Punjab / Rajasthan border", "yield": "2,200 - 3,500 Litres/lactation", "desc": "Best indigenous dairy breed in India, gentle temperament, tick and parasite resistant."},
            {"name": "Murrah Buffalo", "origin": "Haryana / Punjab", "yield": "2,500 - 3,600 Litres/lactation", "desc": "Premier dairy buffalo, jet black with tightly curled horns, 7-8% butterfat milk."},
            {"name": "Crossbred Holstein Friesian (HF)", "origin": "Crossbred (HF x Sahiwal)", "yield": "4,500 - 6,000 Litres/lactation", "desc": "Heavy milk producer; requires cool well-ventilated housing and strict heat mitigation."}
        ],
        "housing": {
            "system": "Loose housing system with covered shelter and open paddock.",
            "dimensions": "Covered area: 3.5 - 4.0 m2 per cow; Open paddock: 7.0 - 8.0 m2 per cow.",
            "flooring": "Non-slippery grooved concrete floor with 1:40 slope towards rear drainage channel for rapid urine runoff.",
            "ventilation": "High ridge ventilation with minimum 3.5m ceiling height; install ceiling foggers and high-volume low-speed (HVLS) fans for summer heat mitigation."
        },
        "feeding": {
            "daily_dry_matter": "2.5 - 3.0 kg Dry Matter per 100 kg body weight.",
            "green_fodder": "25 - 30 kg/day (Leguminous: Lucerne/Berseem + Non-leguminous: Hybrid Napier CO-4/CO-5, Maize, Sorghum).",
            "dry_fodder": "4 - 6 kg/day (Paddy straw or sorghum stover treated with 4% urea for increased digestibility).",
            "concentrate": "Maintenance: 1.5 kg/day + 1.0 kg concentrate for every 2.5 kg milk produced (20% Crude Protein, 70% TDN).",
            "minerals_vitamins": "50 - 60 grams daily chelated mineral mixture + 30 grams common salt.",
            "water_requirement": "70 - 100 Litres of fresh, cool, clean drinking water per day (increased to 120-140 L in hot summer)."
        },
        "milking_and_health": {
            "milking_protocol": "Complete milking within 5-7 minutes (oxytocin surge window). Wash udder with potassium permanganate (0.05%) or chlorhexidine teat dip after milking.",
            "mastitis_prevention": "Perform California Mastitis Test (CMT) strip cup test weekly to detect sub-clinical mastitis before clot formation.",
            "vaccination_schedule": [
                {"vaccine": "Foot and Mouth Disease (FMD)", "age": "4 months & above", "booster": "Every 6 months (Pre-monsoon May & Post-monsoon Nov)"},
                {"vaccine": "Hemorrhagic Septicemia (HS)", "age": "6 months & above", "booster": "Annually in May-June before rains"},
                {"vaccine": "Black Quarter (BQ)", "age": "6 months & above", "booster": "Annually in May-June"},
                {"vaccine": "Brucellosis", "age": "Female calves 4-8 months old", "booster": "Single lifetime dose (Do not vaccinate adult pregnant cows)"}
            ]
        }
    },
    "goat_sheep": {
        "id": "goat_sheep",
        "title": "Goat & Sheep Farming",
        "subtitle": "Profitable small ruminant husbandry: intensive stall-fed and semi-intensive meat production.",
        "icon": "fa-paw",
        "breeds": [
            {"name": "Tellicherry / Malabari", "origin": "Kerala / Tamil Nadu", "twins": "High twinning rate (50-60%)", "desc": "Docile, medium sized, excellent milk and tender meat, thrives in high humidity."},
            {"name": "Jamunapari", "origin": "Uttar Pradesh", "twins": "Dual purpose (meat & milk)", "desc": "Tall, majestic Roman nose, long pendulous ears, produces 2.0-2.5 L milk/day."},
            {"name": "Boer Crossbred", "origin": "South African origin cross", "twins": "Rapid growth", "desc": "High average daily gain (150-200 g/day), high dressing percentage (52-54%)."},
            {"name": "Mecheri / Mandya Sheep", "origin": "Tamil Nadu / Karnataka", "twins": "Premier meat breed", "desc": "Short tail, compact body, premium market demand for mutton."}
        ],
        "housing": {
            "system": "Elevated slatted floor housing (1.0 - 1.2m above ground level).",
            "slat_details": "Wooden battens or virgin plastic slats with 12-14 mm gap allowing pellets and urine to drop cleanly through.",
            "advantages": "Completely eliminates coccidiosis, foot rot, and internal worm re-infection common on damp earthen floors.",
            "space": "Adult buck: 2.0 m2; Adult doe: 1.2 - 1.5 m2; Kids: 0.5 - 0.8 m2."
        },
        "feeding": {
            "stall_fed": "Daily 3-4 kg green fodder (Hedge lucerne / Desmanthus + Subabul / Moringa leaves + CO-4 grass).",
            "concentrate_mix": "Kids (2-4 months): 100-150 g/day; Adults: 250-350 g/day (Maize crush 40%, Soya/Groundnut cake 25%, Wheat bran 32%, Mineral mix 2%, Salt 1%).",
            "water": "6 - 10 Litres fresh clean water daily per adult goat."
        },
        "health": {
            "deworming": "Rotate anthelmintics (Albendazole, Fenbendazole, Ivermectin, Closantel) every 3 months; run fecal egg count (FEC).",
            "vaccination_schedule": [
                {"vaccine": "PPR (Peste des Petits Ruminants)", "timing": "3 months age", "repeat": "Once every 3 years"},
                {"vaccine": "Enterotoxemia (ET)", "timing": "Pre-monsoon (May & November)", "repeat": "Twice a year"},
                {"vaccine": "Goat Pox", "timing": "December - January", "repeat": "Annually"}
            ]
        }
    },
    "poultry": {
        "id": "poultry",
        "title": "Poultry Farming (Broiler, Layer & Desi)",
        "subtitle": "High-efficiency commercial meat and egg production systems and biosecurity management.",
        "icon": "fa-egg",
        "breeds": [
            {"name": "Commercial Broiler (Cobb 500 / Ross 308)", "purpose": "Meat", "cycle": "35 - 40 days", "target": "2.0 - 2.4 kg body weight with 1.55 - 1.62 FCR."},
            {"name": "Commercial Layer (BV-300 / Hy-Line)", "purpose": "Table Eggs", "cycle": "72 - 80 weeks", "target": "320 - 340 eggs per bird per year."},
            {"name": "Native Desi (Aseel Cross / Kadaknath / Gramapriya)", "purpose": "Backyard / Organic", "cycle": "90 - 120 days", "target": "Hardy, high market meat price (₹350-₹450/kg)."}
        ],
        "housing": {
            "brooding": "Round chick guards with infrared brooder lamps or gas brooders maintaining 35°C in week 1, reduced by 3°C each week down to 24°C.",
            "litter_management": "Dry wood shavings or paddy husk 5-7 cm thick. Rake daily to prevent caking and ammonia buildup (>20 ppm causes respiratory damage).",
            "biosecurity": "Foot dip with 2% bleaching powder/potassium permanganate at every shed entrance; strictly restrict unauthorized visitors."
        },
        "health": {
            "vaccination_schedule": [
                {"day": "Day 1 (Hatchery)", "vaccine": "Marek's Disease (HVT)", "route": "Subcutaneous"},
                {"day": "Day 5 - 7", "vaccine": "Newcastle Disease (Ranikhet F / Lasota)", "route": "Eye drop / Nasal"},
                {"day": "Day 12 - 14", "vaccine": "Infectious Bursal Disease (Gumboro - IBD)", "route": "Drinking water"},
                {"day": "Day 21 - 24", "vaccine": "Newcastle Lasota Booster", "route": "Drinking water"}
            ]
        }
    },
    "aquaculture": {
        "id": "aquaculture",
        "title": "Freshwater Fish Farming (Aquaculture)",
        "subtitle": "Scientific composite carp culture, pond ecology, dissolved oxygen, and growth monitoring.",
        "icon": "fa-fish",
        "species": [
            {"name": "Catla (Catla catla)", "feeding_zone": "Surface feeder", "food": "Zooplankton", "stocking_ratio": "30 - 35%"},
            {"name": "Rohu (Labeo rohita)", "feeding_zone": "Column feeder", "food": "Phytoplankton & algae", "stocking_ratio": "30 - 35%"},
            {"name": "Mrigal (Cirrhinus mrigala)", "feeding_zone": "Bottom feeder", "food": "Organic detritus & decaying matter", "stocking_ratio": "20 - 25%"},
            {"name": "Grass Carp (Ctenopharyngodon idella)", "feeding_zone": "Marginal macrophyte feeder", "food": "Aquatic weeds and hybrid napier grass", "stocking_ratio": "10%"}
        ],
        "pond_management": {
            "preparation": "Drain pond, dry bed until cracked; apply Agricultural Quicklime (CaO) @ 250 - 300 kg/ha to sterilize pathogens and buffer pH.",
            "manuring": "Raw cow dung @ 5,000 kg/ha or vermicompost @ 2,000 kg/ha to produce rich green natural plankton bloom before stocking.",
            "water_parameters": "Water depth: 1.5 - 2.0 m; pH: 7.5 - 8.2; Dissolved Oxygen (DO): > 5.0 mg/L; Alkalinity: 100 - 150 ppm."
        },
        "feeding": {
            "pelleted_feed": "Floating extruded pellets (28-32% protein for fingerlings, 24-26% for grow-out) fed at 2.5-3.0% of total fish biomass daily.",
            "aeration": "Paddle wheel aerators run from 03:00 AM to 06:00 AM when algal respiration drops dissolved oxygen to critical lows."
        }
    },
    "beekeeping": {
        "id": "beekeeping",
        "title": "Beekeeping & Apiculture",
        "subtitle": "Honey production, royal jelly, wax, and crop cross-pollination yield boost (20-30%).",
        "icon": "fa-archive",
        "bee_species": [
            {"name": "Apis cerana indica (Indian Honeybee)", "yield": "6 - 10 kg honey/box/year", "traits": "Gentle, native, resistant to Thai Sacbrood Virus (TSBV), excellent pollinator for small farms."},
            {"name": "Apis mellifera (Italian Honeybee)", "yield": "25 - 40 kg honey/box/year", "traits": "Prolific queen, high honey gathering capacity, suited for commercial migratory beekeeping."},
            {"name": "Tetragonula iridipennis (Stingless Bee / Dammer Bee)", "yield": "300 - 500 g honey/year", "traits": "Zero sting, medicinal honey fetching ₹2,000-₹3,000/kg."}
        ],
        "apiary_management": {
            "placement": "Place hives under tree shade facing East to catch morning sun; install ant-wells on hive stands filled with water/oil.",
            "dearth_feeding": "Provide 1:1 sugar syrup (50% boiled sugar solution) during monsoon or winter flowering dearth periods.",
            "swarming_control": "Provide extra super frames with wax foundation sheets during peak nectar flow; clip queen cells."
        }
    }
}

# Veterinary Health Disclaimer (Mandatory)
VETERINARY_DISCLAIMER = (
    "IMPORTANT VETERINARY ADVISORY: The information, vaccination schedules, and feeding ratios provided on this platform "
    "are for agricultural educational guidance only. SmartFarm 360 does not provide formal veterinary diagnosis, drug prescriptions, "
    "or surgery advisories. Always consult a licensed local Veterinary Assistant Surgeon or Animal Husbandry Officer for animal illnesses, "
    "vaccine administration, or medical emergencies."
)

def calculate_dairy_income(cows_count=2, avg_milk_litres_day=12.0, milk_selling_price_litre=42.0):
    """Calculate dairy financial budget, feed expenditure, and monthly net profit."""
    cows = int(cows_count or 1)
    daily_litres_per_cow = float(avg_milk_litres_day or 10.0)
    price_per_l = float(milk_selling_price_litre or 40.0)
    
    total_daily_milk = cows * daily_litres_per_cow
    monthly_milk_revenue = total_daily_milk * 30 * price_per_l
    
    # Cost breakdown per cow per day:
    # Green fodder (30kg @ ₹1.5/kg) = ₹45
    # Dry straw (5kg @ ₹3.0/kg) = ₹15
    # Concentrate (4kg @ ₹28/kg) = ₹112
    # Mineral mix, salt, healthcare = ₹18
    # Total daily feed cost per cow = ₹190
    daily_feed_cost_per_cow = 190.0
    monthly_feed_cost = cows * daily_feed_cost_per_cow * 30
    monthly_labor_misc = cows * 600.0 # bedding, water, electricity
    total_monthly_cost = monthly_feed_cost + monthly_labor_misc
    
    net_monthly_profit = monthly_milk_revenue - total_monthly_cost
    profit_per_litre = (monthly_milk_revenue - total_monthly_cost) / (total_daily_milk * 30) if total_daily_milk > 0 else 0
    
    return {
        "cows_count": cows,
        "daily_milk_litres": round(total_daily_milk, 1),
        "monthly_milk_litres": round(total_daily_milk * 30, 1),
        "milk_selling_price": price_per_l,
        "monthly_gross_revenue": round(monthly_milk_revenue, 0),
        "monthly_feed_cost": round(monthly_feed_cost, 0),
        "monthly_misc_cost": round(monthly_labor_misc, 0),
        "total_monthly_cost": round(total_monthly_cost, 0),
        "net_monthly_profit": round(net_monthly_profit, 0),
        "profit_per_litre": round(profit_per_litre, 2),
        "disclaimer": VETERINARY_DISCLAIMER
    }

def calculate_goat_income(adult_does=10, kids_per_year=18, avg_market_weight_kg=25.0, meat_price_kg=650.0):
    """Estimate goat unit annual economics."""
    does = int(adult_does or 10)
    kids = int(kids_per_year or 16)
    weight = float(avg_market_weight_kg or 25.0)
    price_kg = float(meat_price_kg or 650.0)
    
    total_live_weight_kg = kids * weight
    gross_annual_revenue = total_live_weight_kg * (price_kg * 0.55) # live body price ~ 55% of dressed meat
    annual_feed_vaccination_cost = (does * 2500) + (kids * 1800)
    net_annual_profit = gross_annual_revenue - annual_feed_vaccination_cost
    
    return {
        "adult_does": does,
        "kids_marketed_year": kids,
        "gross_annual_revenue": round(gross_annual_revenue, 0),
        "annual_expenditure": round(annual_feed_vaccination_cost, 0),
        "net_annual_profit": round(net_annual_profit, 0),
        "monthly_equivalent_profit": round(net_annual_profit / 12.0, 0),
        "disclaimer": VETERINARY_DISCLAIMER
    }

def ask_livestock_expert(query, subsection="dairy", language="en"):
    """Gemini livestock agricultural assistant."""
    prompt = f"""
You are the Chief Livestock Officer at SmartFarm 360 Agricultural Intelligence.
Subsection: {subsection}
Farmer Query: "{query}"

Provide practical, scientifically validated animal husbandry guidance:
1. Direct answer with clear numerical feeding or housing guidelines.
2. Hygiene and biosecurity precautions.
3. Natural prevention / nutritional support.
4. Conclude with a clear reminder to consult a registered veterinarian for any injections, medicines, or emergency symptoms.
Keep your response professional and farmer-friendly.
Respond in the requested language: {language}.
"""
    return ask_gemini(prompt)
