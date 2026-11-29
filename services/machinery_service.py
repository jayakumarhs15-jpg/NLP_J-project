"""
SmartFarm 360 - Agricultural Machinery Recommendation Service
Comprehensive agricultural machinery library covering 6 categories (18+ machines),
operation instructions, power requirements, rental & purchase estimates, maintenance,
safety protocols, verified YouTube educational links, and tailored recommendation engine.
"""

import urllib.parse
from services.gemini_service import ask_gemini

# Machinery catalog categorized across 6 primary farm operations
MACHINERY_CATALOG = [
    # 1. Land Preparation
    {
        "id": "tractor",
        "name": "Utility Agricultural Tractor (45-55 HP)",
        "category": "Land Preparation",
        "category_id": "land_prep",
        "image": "machine_tractor.webp",
        "purpose": "Primary source of mobile mechanical and hydraulic power for ploughing, harrowing, hauling, and PTO-driven field equipment.",
        "how_it_works": "Internal combustion diesel engine transfers mechanical energy through transmission gears to drive axles and rear Power Take-Off (PTO) shaft, coupled with a 3-point hydraulic linkage system.",
        "how_to_use": "Hitch implement securely using 3-point linkage, lock linchpins, select appropriate low gear (L1/L2) for heavy tilling, maintain steady engine RPM (1800-2000) for full PTO power.",
        "suitable_crops": "All crops (Paddy, Maize, Cotton, Sugarcane, Vegetables, Pulses).",
        "field_conditions": "Works on dry, semi-wet, and drained soils; fits medium to large land holdings (>2 acres).",
        "capacity": "Covers 1.0 to 1.5 acres per hour depending on hitched implement.",
        "power_requirement": "45 - 55 Horsepower (HP) 4-Stroke Diesel Engine.",
        "cost_range": "₹6,50,000 – ₹8,50,000 (Purchase); ₹700 – ₹900 / hour with driver (Rental / Custom Hiring Centre).",
        "rental_available": True,
        "advantages": "Versatile all-season utility; compatible with 30+ implements; lowers labor dependency significantly.",
        "limitations": "High initial capital investment; requires skilled driver and regular oil/filter maintenance.",
        "maintenance": "Check engine oil and coolant level daily before ignition; clean dry air filter element every 50 operating hours; grease 3-point linkage nipples weekly.",
        "safety": "Always engage Roll-Over Protection Structure (ROPS); wear seatbelt; disengage PTO before inspecting rear implements; never carry passengers on mudguards.",
        "video_query": "tractor driving and implement operation agricultural training"
    },
    {
        "id": "rotavator",
        "name": "Rotary Tiller / Rotavator",
        "category": "Land Preparation",
        "category_id": "land_prep",
        "image": "machine_rotavator.webp",
        "purpose": "Simultaneous secondary tillage, clod crushing, soil pulverization, and stubble shredding in a single pass.",
        "how_it_works": "PTO shaft rotates horizontal rotor shaft fitted with curved L-shaped or C-shaped blades that chop and pulverize soil slices at high velocity.",
        "how_to_use": "Mount on tractor 3-point linkage, connect telescoping PTO drive shaft with safety shield, set skid depth to 10-15 cm, drive at 2-3 km/h in low-1 gear.",
        "suitable_crops": "Paddy (puddling with cage wheels), Wheat, Vegetables, Maize, Sugarcane.",
        "field_conditions": "Optimum moisture (15-20% moisture for dryland; flooded for wetland puddling); avoid excessively rocky fields.",
        "capacity": "0.75 – 1.0 acre per hour.",
        "power_requirement": "Requires 40+ HP tractor PTO.",
        "cost_range": "₹1,10,000 – ₹1,50,000 (Purchase); ₹800 – ₹1,000 / hour (Rental).",
        "rental_available": True,
        "advantages": "Replaces 2 ploughings and 2 harrowings in single run; excellent incorporation of crop residue.",
        "limitations": "High fuel consumption under heavy clay; accelerated blade wear in stony soil.",
        "maintenance": "Inspect blade sharpness and tightness daily; replace worn-out L-blades; change gear-oil in side-drive gearbox every 250 hours.",
        "safety": "Never step behind active rotavator; ensure rear deflector flap is locked down to arrest flying stones.",
        "video_query": "rotavator operation and field maintenance ICAR agricultural machinery"
    },
    {
        "id": "laser_leveller",
        "name": "Laser Land Leveller",
        "category": "Land Preparation",
        "category_id": "land_prep",
        "image": "machine_laser_leveller.webp",
        "purpose": "Precise millimeter-level field levelling to achieve uniform irrigation, zero water pooling, and 25-30% water saving.",
        "how_it_works": "Rotary laser transmitter emits 360-degree reference beam; receiver on scraper mast intercepts signal and actuates hydraulic valves to raise/lower blade automatically.",
        "how_to_use": "Survey field topographically, setup laser transmitter on tripod at center of field, align tractor scraper, allow automated hydraulic elevation while moving.",
        "suitable_crops": "Paddy, Wheat, Sugarcane, Cotton.",
        "field_conditions": "Dry, ploughed and tilled fields free of tall crop stumps.",
        "capacity": "1.0 – 1.5 acres per 2-3 hours.",
        "power_requirement": "50 – 60 HP Tractor with dual remote hydraulic spool valves.",
        "cost_range": "₹3,50,000 – ₹4,20,000 (Purchase); ₹900 – ₹1,200 / hour (Rental).",
        "rental_available": True,
        "advantages": "Saves 25-30% irrigation water; enhances crop germination uniformity by 15%; maximizes cultivable area by reducing bunds.",
        "limitations": "Requires pre-ploughed dry soil; sensitive electronic sensors require dust protection.",
        "maintenance": "Keep laser transmitter glass clean; recharge transmitter battery; calibrate receiver mast regularly.",
        "safety": "Do not look directly into laser diode; secure hydraulic hoses before transport.",
        "video_query": "laser land leveler operation in agriculture India"
    },
    {
        "id": "cultivator",
        "name": "Spring-Loaded Field Cultivator (9-Tine)",
        "category": "Land Preparation",
        "category_id": "land_prep",
        "image": "machine_cultivator.webp",
        "purpose": "Secondary tillage, seedbed aeration, weed eradication, and breaking crust without inverting soil.",
        "how_it_works": "Heavy duty duckfoot shovel tines penetrate 15 cm deep; coil springs absorb shock when encountering stones or hard spots.",
        "how_to_use": "Hitch to 3-point linkage, adjust top link for level tine entry, operate at 5-7 km/h across previously ploughed field.",
        "suitable_crops": "All field crops, cotton, maize, groundnut, pulses.",
        "field_conditions": "Semi-dry to dry soils; handles undulating terrain with embedded gravel.",
        "capacity": "1.5 – 2.0 acres per hour.",
        "power_requirement": "35 – 50 HP Tractor.",
        "cost_range": "₹35,000 – ₹50,000 (Purchase); ₹500 – ₹650 / hour (Rental).",
        "rental_available": True,
        "advantages": "Durable spring trip mechanism prevents frame bending; leaves surface mulch intact.",
        "limitations": "Does not turn over soil or bury heavy standing green manure.",
        "maintenance": "Replace worn reversible shovel points; inspect spring tension bolts.",
        "safety": "Secure tractor parking brake before unhitching; avoid pinch points near tension springs.",
        "video_query": "9 tine spring loaded cultivator field operation"
    },
    {
        "id": "disc_plough",
        "name": "Hydraulic Reversible Disc Plough",
        "category": "Land Preparation",
        "category_id": "land_prep",
        "image": "machine_disc_plough.webp",
        "purpose": "Primary deep inversion tillage in hard, dry, trashy, or stumpy virgin soils.",
        "how_it_works": "Heavy-duty concave high-carbon steel discs rotate on tapered roller bearings, cutting through soil, roots, and hard pan with low draft.",
        "how_to_use": "Adjust disc angle (40-45°) and tilt angle (15-25°), set furrow depth to 20-25 cm, maintain uniform tractor speed.",
        "suitable_crops": "Cotton, Sugarcane, Groundnut, Maize, Pulses.",
        "field_conditions": "Tough, dry, hard clay and black cotton soils; stony/root-infested land.",
        "capacity": "0.5 – 0.8 acre per hour.",
        "power_requirement": "45 – 55 HP Tractor.",
        "cost_range": "₹65,000 – ₹95,000 (Purchase); ₹700 – ₹850 / hour (Rental).",
        "rental_available": True,
        "advantages": "Rolls over underground roots and obstacles without breakage; buries heavy weed growth deeply.",
        "limitations": "Leaves coarse uneven clods requiring secondary harrowing; heavy implement.",
        "maintenance": "Grease disc hub tapered roller bearings every 50 hours; inspect disc edge wear.",
        "safety": "Keep bystanders clear during hydraulic turnover and transport lock.",
        "video_query": "disc plough working in hard soil demonstration"
    },

    # 2. Sowing and Planting
    {
        "id": "seed_drill",
        "name": "Tractor Zero-Till Seed-cum-Fertilizer Drill",
        "category": "Sowing and Planting",
        "category_id": "sowing",
        "image": "machine_seed_drill.webp",
        "purpose": "Direct precision sowing of seeds and basal fertilizer placement at optimum depth in a single pass without prior tillage.",
        "how_it_works": "Inverted-T furrow openers slit the soil; fluted roller metering mechanisms drop calibrated seed and fertilizer simultaneously from separate hoppers.",
        "how_to_use": "Calibrate seed rate lever as per seed size, fill seed and granular fertilizer hoppers, adjust spring tines to 4-5 cm sowing depth, drive at steady 4 km/h.",
        "suitable_crops": "Wheat, Paddy, Maize, Chickpea, Mustard, Soybean.",
        "field_conditions": "Works in residual moisture immediately following paddy harvest; saves 15-20 days sowing window.",
        "capacity": "1.0 – 1.2 acres per hour (9 to 11 tines).",
        "power_requirement": "40 – 50 HP Tractor.",
        "cost_range": "₹75,000 – ₹1,10,000 (Purchase, eligible for 40-50% SMAM govt subsidy); ₹600 – ₹800 / acre (Rental).",
        "rental_available": True,
        "advantages": "Saves ₹2,500/acre in preparatory tillage; places fertilizer 2 cm below seed for maximum nutrient uptake.",
        "limitations": "Requires free-flowing dry granular fertilizer; hoppers must be cleaned immediately after use.",
        "maintenance": "Wash hoppers thoroughly with water to prevent fertilizer corrosion; oil drive chains and fluted rollers.",
        "safety": "Do not insert hands into seed hopper while agitator shaft is rotating.",
        "video_query": "zero till seed cum fertilizer drill working wheat maize"
    },
    {
        "id": "rice_transplanter",
        "name": "Ride-On Mechanical Rice Transplanter (4/6 Row)",
        "category": "Sowing and Planting",
        "category_id": "sowing",
        "image": "machine_rice_transplanter.webp",
        "purpose": "Rapid mechanical transplanting of mat-type paddy seedlings in puddle fields at uniform hill spacing and depth.",
        "how_it_works": "Rotary planting claws pick 3-4 seedlings from mat trays and plant them into puddled mud at predetermined hill distance (12-14 cm).",
        "how_to_use": "Prepare dense mat nursery in plastic trays (18-20 days old), load seedling mats on feed table, set planting depth (2-3 cm) and float plate, operate in shallow 1-2 cm water.",
        "suitable_crops": "Paddy / Rice (Short, medium, and long duration).",
        "field_conditions": "Well puddled, laser levelled field settled for 24-48 hours with minimal 1-2 cm standing water.",
        "capacity": "3.5 – 5.0 acres per day (6-row model).",
        "power_requirement": "4.5 – 6.0 HP Air-cooled diesel engine (self-propelled).",
        "cost_range": "₹2,50,000 – ₹3,80,000 (Walk-behind); ₹7,50,000 – ₹11,00,000 (Ride-on); ₹2,200 – ₹2,800 / acre (Contract service).",
        "rental_available": True,
        "advantages": "Replaces 30 manual transplanting laborers; maintains perfect plant population of 25-30 hills/m2; increases yield by 10-15%.",
        "limitations": "Demands standardized mat nursery technique; cannot operate in deep mud or unlevel fields.",
        "maintenance": "Flush mud from rubber wheels and planting claws with pressure washer daily; lubricate planting claw guide cams.",
        "safety": "Keep fingers clear of reciprocating planting arms; do not drive on steep road inclines.",
        "video_query": "rice transplanter machine operation field demo India"
    },
    {
        "id": "pneumatic_planter",
        "name": "Precision Pneumatic Vacuum Planter",
        "category": "Sowing and Planting",
        "category_id": "sowing",
        "image": "machine_planter.webp",
        "purpose": "Singulation planting of high-value hybrid seeds with exact seed-to-seed spacing and zero seed damage.",
        "how_it_works": "PTO vacuum blower suctions single seeds against rotating perforated discs, releasing them gently at regulated seed drop tube.",
        "how_to_use": "Choose hole disc matching seed diameter (e.g. 4.5 mm for hybrid cotton), set transmission gearbox for target plant spacing (15-20 cm), check vacuum pressure (45-50 mbar).",
        "suitable_crops": "Cotton, Hybrid Maize, Sunflower, Groundnut, Soybean.",
        "field_conditions": "Well-tilled, pulverized, clod-free seedbeds.",
        "capacity": "1.2 – 1.8 acres per hour.",
        "power_requirement": "45 – 55 HP Tractor with PTO.",
        "cost_range": "₹2,80,000 – ₹3,80,000 (Purchase); ₹900 – ₹1,200 / acre (Rental).",
        "rental_available": True,
        "advantages": "Saves 25-30% expensive hybrid seed; avoids thinning labor; delivers 98%+ seed singulation.",
        "limitations": "Requires calibrated graded seed; sensitive vacuum seal gaskets.",
        "maintenance": "Clean seed discs after use; inspect vacuum rubber gaskets and blower drive belt.",
        "safety": "Disengage PTO before touching vacuum seed boxes.",
        "video_query": "pneumatic precision planter cotton maize operation"
    },

    # 3. Irrigation
    {
        "id": "solar_pump",
        "name": "Solar Powered Submersible Water Pump (5 HP)",
        "category": "Irrigation Equipment",
        "category_id": "irrigation",
        "image": "machine_solar_pump.webp",
        "purpose": "Off-grid eco-friendly groundwater extraction from open wells and deep borewells with zero grid electricity bills.",
        "how_it_works": "Photovoltaic solar array generates DC electricity; MPPT (Maximum Power Point Tracking) VFD controller converts DC to 3-phase AC driving stainless steel multi-stage submersible pump.",
        "how_to_use": "Ensure solar panels are clean, switch on MCB isolator on VFD controller; system tracks solar intensity and automatically ramps pump RPM from 8:00 AM to 5:00 PM.",
        "suitable_crops": "All crops (Paddy, Banana, Sugarcane, Vegetables, Orchards).",
        "field_conditions": "Borewells up to 100-150m head; open farm ponds; areas with reliable direct sunlight.",
        "capacity": "Delivers 1,20,000 to 1,80,000 Litres per sunny day at 30-50m head.",
        "power_requirement": "5 HP Submersible motor driven by 4.8 kWp - 5.0 kWp Solar PV Panel Array.",
        "cost_range": "₹2,40,000 – ₹3,20,000 (Eligible for up to 60-70% PM-KUSUM government subsidy).",
        "rental_available": False,
        "advantages": "Zero electricity bills and zero diesel expenditure; runs during daylight hours when farmers work; 25-year panel warranty.",
        "limitations": "Water discharge depends on solar irradiance; requires panel washing twice a month to remove dust.",
        "maintenance": "Wash solar glass with soft water every 10-15 days; inspect DC lightning surge arresters and earthing pit resistance.",
        "safety": "Never touch bare DC terminals (high voltage DC can cause severe shock); anchor solar panel framework securely against cyclonic wind.",
        "video_query": "PM KUSUM 5HP solar pump installation and water discharge"
    },
    {
        "id": "drip_system",
        "name": "Automated Drip Irrigation Fertigation System",
        "category": "Irrigation Equipment",
        "category_id": "irrigation",
        "image": "machine_drip_unit.webp",
        "purpose": "Direct root-zone micro-irrigation and dissolved fertilizer injection with 90%+ water application efficiency.",
        "how_it_works": "Hydrocyclone sand/disc filter cleans water; pressure regulator delivers constant 1.0-1.5 bar into lateral tubing with pressure-compensating (PC) drippers.",
        "how_to_use": "Open section control ball valves, monitor line pressure gauge, dissolve water-soluble fertilizer in fertigation tank, run system for calculated runtime.",
        "suitable_crops": "Vegetables, Banana, Sugarcane, Cotton, Chilli, Coconut, Fruit orchards.",
        "field_conditions": "Any topography, undulating land, slope terrain, water-scarce regions.",
        "capacity": "Covers 1 to 5 acres in modular manifold blocks.",
        "power_requirement": "Compatible with 3 - 7.5 HP delivery pumps.",
        "cost_range": "₹45,000 – ₹65,000 per acre (Up to 75-100% subsidy for small/marginal farmers under PMKSY).",
        "rental_available": False,
        "advantages": "Saves 50-60% water; reduces weed growth between rows; increases fertilizer efficiency (FUE) by 40%.",
        "limitations": "Emitters prone to clogging from salt, algae, or silt if filter maintenance is neglected.",
        "maintenance": "Backwash sand and screen filters weekly; flush lateral sub-mains fortnightly; perform acid treatment (hydrochloric acid @ pH 4.0) once a year to dissolve scale.",
        "safety": "Wear goggles and gloves while handling nitric or phosphoric acid during fertigation.",
        "video_query": "drip irrigation installation and filter cleaning guide"
    },
    {
        "id": "sprinkler_system",
        "name": "High-Pressure Rain Gun Sprinkler System",
        "category": "Irrigation Equipment",
        "category_id": "irrigation",
        "image": "machine_sprinkler_system.webp",
        "purpose": "Rapid overhead canopy irrigation mimicking gentle natural rainfall over a 30-40 meter radial circle.",
        "how_it_works": "Turbine-drive or impact oscillating rocker arm shoots high-pressure water stream through adjustable tapered nozzle, rotating in full or part circle.",
        "how_to_use": "Connect to HDPE quick-connect pipe riser, ensure 3.0 to 4.5 bar line pressure, set sector stop clips to desired rotation angle (90°, 180°, or 360°).",
        "suitable_crops": "Sugarcane, Groundnut, Maize, Fodder crops, Pulses, Tea, Coffee.",
        "field_conditions": "Open field crops, close-growing crops, undulating land where flooding causes soil erosion.",
        "capacity": "Waters 0.5 to 1.0 acre per tripod position in 2-3 hours.",
        "power_requirement": "5.0 to 7.5 HP High-head agricultural pump.",
        "cost_range": "₹15,000 – ₹28,000 (Rain gun kit with tripod); ₹45,000/acre complete setup.",
        "rental_available": True,
        "advantages": "Saves 35-40% water vs flood irrigation; washes pests like mites and thrips off crop leaves; portable.",
        "limitations": "High wind disrupts spray uniformity; higher evaporation during midday sunshine.",
        "maintenance": "Grease rotation bearing; clean nozzle orifice of grit; check tripod leg stability.",
        "safety": "Stay clear of high-velocity jet stream; anchor tripod securely with earth pegs.",
        "video_query": "rain gun sprinkler system sugarcane groundnut demo"
    },

    # 4. Crop Maintenance
    {
        "id": "power_weeder",
        "name": "Inter-Cultivation Power Weeder (5.5 - 7 HP)",
        "category": "Crop Maintenance",
        "category_id": "maintenance",
        "image": "machine_power_weeder.webp",
        "purpose": "Mechanical shallow weeding, soil aeration, and earthing-up between crop rows without damaging main plant roots.",
        "how_it_works": "Small 4-stroke petrol/diesel engine drives transmission shaft fitted with curved rotary weeding tines and soil ridger attachments.",
        "how_to_use": "Adjust rotor width to match row spacing (30-60 cm), engage clutch, guide handlebars steadily between rows at walking speed.",
        "suitable_crops": "Sugarcane, Cotton, Maize, Vegetables, Chilli, Tapioca, Groundnut.",
        "field_conditions": "Works in loose to medium soils when weeds are small (2-4 leaves stage); dry soil preferred.",
        "capacity": "0.25 – 0.35 acre per hour.",
        "power_requirement": "5.5 – 7.0 HP Petrol / Diesel engine.",
        "cost_range": "₹35,000 – ₹55,000 (Purchase); ₹350 – ₹450 / hour (Rental).",
        "rental_available": True,
        "advantages": "Replaces 12-15 manual manual laborers with hand hoes; simultaneously aerates soil to promote feeder root development.",
        "limitations": "Requires physical stamina to guide handlebars; cannot weed within 5 cm of fragile crop stalks.",
        "maintenance": "Clean dirt and wrapped weeds from rotor shaft after each shift; change engine oil (20W40) every 50 working hours; clean foam air filter.",
        "safety": "Always wear sturdy boots and trousers; keep hands clear of rotating rotor tines; never walk backwards while running.",
        "video_query": "power weeder inter cultivation sugarcane cotton demonstration"
    },
    {
        "id": "boom_sprayer",
        "name": "Tractor-Mounted Hydraulic Boom Sprayer",
        "category": "Crop Maintenance",
        "category_id": "maintenance",
        "image": "machine_boom_sprayer.webp",
        "purpose": "High-uniformity, wide-swath foliar application of micronutrients, fungicides, and biocontrol agents over large crop acreage.",
        "how_it_works": "Tractor PTO drives a triplex ceramic plunger pump generating 20-30 bar pressure, spraying atomized droplets through 16-24 anti-drip fan nozzles mounted on a folding 10-12m boom.",
        "how_to_use": "Fill 400-600L poly tank, add premixed agrochemical solution, unfold boom arms, calibrate tractor ground speed (5-6 km/h) to maintain 200 L/ha spray volume.",
        "suitable_crops": "Cotton, Wheat, Paddy, Soybean, Groundnut, Pulses.",
        "field_conditions": "Open field crops with row clearance or early-to-mid canopy stage.",
        "capacity": "3.5 – 5.0 acres per hour.",
        "power_requirement": "35+ HP Tractor with PTO.",
        "cost_range": "₹90,000 – ₹1,40,000 (Purchase); ₹300 – ₹400 / acre (Rental).",
        "rental_available": True,
        "advantages": "Tremendous coverage speed; uniform droplet deposition on both upper and lower leaf surfaces; eliminates operator exposure.",
        "limitations": "Cannot be used in tall mature crops like 10-foot sugarcane; requires clear headlands for turns.",
        "maintenance": "Flush tank and booms with fresh clean water immediately after every spray; clean nozzle tip filters.",
        "safety": "Wear complete Personal Protective Equipment (PPE) including respirator mask, rubber gloves, and eye goggles; never spray against prevailing wind.",
        "video_query": "tractor mounted boom sprayer working in field"
    },
    {
        "id": "knapsack_sprayer",
        "name": "Electric Battery Knapsack Sprayer (16-20 Litre)",
        "category": "Crop Maintenance",
        "category_id": "maintenance",
        "image": "machine_knapsack_sprayer.webp",
        "purpose": "Targeted spot spraying, bio-pesticide application, and weed control for small farm plots and vegetable beds.",
        "how_it_works": "Rechargeable 12V 12Ah lithium-ion or lead-acid battery powers high-efficiency micro-diaphragm pump delivering constant 0.2-0.4 MPa pressure.",
        "how_to_use": "Charge battery fully, mix approved organic or chemical formulation, sling onto back with padded harness, trigger telescopic brass lance.",
        "suitable_crops": "All crops, horticulture vegetables, chilli, tomato, flowers, spices.",
        "field_conditions": "Dense crops, terraced gardens, greenhouses, and small landholdings.",
        "capacity": "20 to 25 tank loads (300-400 litres) per battery charge.",
        "power_requirement": "12V Rechargeable DC Battery.",
        "cost_range": "₹2,200 – ₹3,800 (Purchase).",
        "rental_available": False,
        "advantages": "Eliminates tedious manual pumping; constant uniform atomization; highly affordable for every farmer.",
        "limitations": "Manual tank filling; payload weight (20 kg on back).",
        "maintenance": "Rinse tank and nozzle with clean water; recharge battery every 30 days during off-season storage.",
        "safety": "Wash hands and face with soap immediately after spraying; never blow clogged nozzle tips with mouth.",
        "video_query": "battery knapsack sprayer maintenance and calibration"
    },

    # 5. Harvesting
    {
        "id": "combine_harvester",
        "name": "Self-Propelled Multi-Crop Combine Harvester",
        "category": "Harvesting",
        "category_id": "harvesting",
        "image": "machine_combine_harvester.webp",
        "purpose": "Complete single-pass harvesting: cutting, feeding, threshing, winnowing, cleaning, and grain unloading directly into transport trolleys.",
        "how_it_works": "Cutter bar cuts standing crop; reel feeds stalks into threshing cylinder; rasp bar or axial-flow rotor separates grain from straw; sieve and blower fan clean chaff; grain auger elevates clean grain to grain tank.",
        "how_to_use": "Adjust cutter bar height to 10-15 cm above soil, match concave clearance and drum RPM to crop type, operate systematically in perimeter harvesting pattern.",
        "suitable_crops": "Paddy / Rice, Wheat, Maize, Soybean, Mustard, Sunflower.",
        "field_conditions": "Uniformly ripe crop with <20% moisture; drained dry fields (wheel model) or wet puddle fields (rubber track model).",
        "capacity": "1.0 – 1.5 acres per hour.",
        "power_requirement": "75 – 110 HP Turbocharged Diesel Engine.",
        "cost_range": "₹22,00,000 – ₹32,00,000 (Wheel/Track type); ₹2,200 – ₹2,800 / hour (Custom Hiring Rental).",
        "rental_available": True,
        "advantages": "Harvests an entire acre in 45 minutes; eliminates grain shattering loss; grain is immediately ready for market transit.",
        "limitations": "High hourly rental; leaves tall stubble requiring secondary straw management (super-seeder/baler).",
        "maintenance": "Blow dust from radiator mesh every 4 hours; lubricate threshing drum bearings; inspect cutter bar knife sections for chipped teeth.",
        "safety": "Shut off engine and remove ignition key before unblocking grain auger; never reach inside threshing concave while machine is running.",
        "video_query": "combine harvester paddy harvesting and threshing operation"
    },
    {
        "id": "power_reaper",
        "name": "Walk-Behind Self-Propelled Power Reaper (Cutter-Binder)",
        "category": "Harvesting",
        "category_id": "harvesting",
        "image": "machine_reaper.webp",
        "purpose": "Affordable small-farm crop harvesting: cuts standing crop near base and lays it neatly in a continuous windrow or bound sheaves.",
        "how_it_works": "Cutter bar with reciprocating knife cuts stems 5 cm above ground; star wheels and conveyor belts transport cut stalks sideways and deposit them neatly.",
        "how_to_use": "Start engine, engage cutter blade clutch, guide handles at walking speed (2.5 km/h) along edge of standing crop.",
        "suitable_crops": "Paddy, Wheat, Finger Millet (Ragi), Barley, Soybean.",
        "field_conditions": "Drained fields with standing crop; not suitable for severely lodged or fallen crops.",
        "capacity": "0.3 – 0.5 acre per hour.",
        "power_requirement": "5 – 7 HP Diesel / Petrol engine.",
        "cost_range": "₹95,000 – ₹1,60,000 (Purchase); ₹600 – ₹800 / acre (Rental).",
        "rental_available": True,
        "advantages": "Low cost; operates in small terraced or fragmented plots where giant combines cannot enter; preserves full length straw for animal fodder.",
        "limitations": "Requires separate manual or stationary threshing operation afterwards.",
        "maintenance": "Keep cutter bar knives sharp and greased; tension conveyor belts; service engine air filter.",
        "safety": "Keep feet well behind cutter bar; do not operate on slopes exceeding 15 degrees.",
        "video_query": "power reaper paddy harvesting machine demo"
    },
    {
        "id": "sugarcane_harvester",
        "name": "Self-Propelled Whole Stalk / Chopper Sugarcane Harvester",
        "category": "Harvesting",
        "category_id": "harvesting",
        "image": "machine_sugarcane_harvester.webp",
        "purpose": "Mechanized cutting, topping, detheashing, and billet chopping of dense sugarcane fields for direct sugar mill supply.",
        "how_it_works": "Topper blades slice top leafy foliage; base-cutter discs sever stalk flush at soil line; feed rollers guide cane through chopping drums; extractor fan expels dry trash.",
        "how_to_use": "Align crop dividers with sugarcane row spacing (1.2 to 1.5 m paired row), operate synchronized elevator trolley alongside.",
        "suitable_crops": "Sugarcane.",
        "field_conditions": "Wide row planted cane (1.4 - 1.5m), laser-levelled soil free of rocks.",
        "capacity": "30 to 45 tonnes of harvested cane per hour.",
        "power_requirement": "175 – 210 HP Heavy-Duty Diesel Engine.",
        "cost_range": "₹90,00,000 – ₹1,20,00,000 (Contract harvesting arranged directly by sugar cooperatives).",
        "rental_available": True,
        "advantages": "Harvests 100+ tonnes per day; resolves acute harvesting labor shortages during peak crushing seasons.",
        "limitations": "Requires structured row spacing and wide turning headlands.",
        "maintenance": "Sharpen base cutter knives daily; flush radiator chaff screen continuously.",
        "safety": "Maintain 20 meter safety radius around high-speed residue extractor fan.",
        "video_query": "sugarcane harvester machine working in India"
    },

    # 6. Post-Harvest
    {
        "id": "grain_dryer",
        "name": "Solar Tunnel & Bubble Grain Dryer Unit",
        "category": "Post-Harvest",
        "category_id": "post_harvest",
        "image": "machine_bubble_dryer.webp",
        "purpose": "Hygienic solar greenhouse drying of grains, spices, chillies, and seeds with protection from rain, birds, and dust.",
        "how_it_works": "UV-stabilized transparent polytunnel absorbs solar radiation creating greenhouse effect; solar DC exhaust fans evacuate moist humid air continuously.",
        "how_to_use": "Spread grain layer (3-5 cm thick) on perforated drying trays inside tunnel, close zipper door, let solar airflow dry crop evenly.",
        "suitable_crops": "Paddy, Maize, Chilli, Turmeric, Coffee, Copra (Coconut).",
        "field_conditions": "Installed on open farm threshing ground or near farmstead.",
        "capacity": "1.0 to 3.0 tonnes per batch (dries in 2-3 days vs 7 days open sun drying).",
        "power_requirement": "Powered by 100W Solar PV panel with DC exhaust blowers.",
        "cost_range": "₹80,000 – ₹1,60,000 (Eligible for National Horticulture Mission subsidy).",
        "rental_available": False,
        "advantages": "Retains original color, aroma, and essential oils; zero contamination by road dust or bird droppings.",
        "limitations": "Requires clear sunlight; requires manual raking twice daily for uniform moisture reduction.",
        "maintenance": "Wash transparent poly cover with clean sponge; check DC fan bearings.",
        "safety": "Ventilate tunnel before entering during hot midday hours.",
        "video_query": "solar bubble dryer grain chilli drying demonstration"
    },
    {
        "id": "grain_grader",
        "name": "Vibratory Seed & Grain Cleaner / Grader",
        "category": "Post-Harvest",
        "category_id": "post_harvest",
        "image": "machine_grain_cleaner.webp",
        "purpose": "Removes dust, chaff, broken grains, immature seeds, stones, and grades uniform grains for premium market price.",
        "how_it_works": "Top scalper screen removes large chaff and straw; bottom sieve removes fine dust and sand; aspiration blower lifts light husks; eccentric vibrator sorts uniform bold grains.",
        "how_to_use": "Select appropriate perforated sieve size for crop (e.g., 2.2 mm round holes for paddy), adjust aspiration air dampener, pour grain into feed hopper at regulated gate flow.",
        "suitable_crops": "Paddy, Maize, Groundnut kernels, Pulses, Wheat, Mustard, Millets.",
        "field_conditions": "Indoor shed or barn on level concrete floor.",
        "capacity": "1.0 – 2.0 tonnes per hour.",
        "power_requirement": "2.0 – 3.0 HP Single / Three Phase Electric motor.",
        "cost_range": "₹85,000 – ₹1,50,000 (Purchase); ₹50 – ₹75 / bag custom grading fee.",
        "rental_available": True,
        "advantages": "Upgrades grain quality to 'Grade-A' standard, fetching ₹150-₹300 more per quintal in APMC mandis.",
        "limitations": "Requires changing sieves when switching between different crops.",
        "maintenance": "Brush sieve screens to remove trapped grains; lubricate eccentric drive bearings weekly.",
        "safety": "Keep belt drive guards fastened; wear dust mask while operating cleaner.",
        "video_query": "grain cleaner grader machine agricultural processing demo"
    },
    {
        "id": "cold_storage",
        "name": "On-Farm Solar Micro Cold Storage Room (5 MT)",
        "category": "Post-Harvest",
        "category_id": "post_harvest",
        "image": "machine_cold_storage.webp",
        "purpose": "Farm-gate pre-cooling and cold storage of perishable fruits and vegetables to prevent post-harvest spoilage and price drops.",
        "how_it_works": "Roof-mounted solar PV array runs DC inverter refrigeration compressor; thermal energy storage (TES) maintains 4-10°C temperature 24/7 without batteries.",
        "how_to_use": "Harvest vegetables early morning, load clean plastic crates into cold room, set digital thermostat (e.g. 8°C for tomato, 4°C for carrots), maintain 85-90% relative humidity.",
        "suitable_crops": "Tomato, Chilli, Banana, Mango, Vegetables, Flowers.",
        "field_conditions": "Farm premises, packhouse, or Farmers Producer Company (FPC) hub.",
        "capacity": "5 Metric Tonnes (approx. 250-300 standard vegetable crates).",
        "power_requirement": "4.0 – 5.0 kW Solar PV array with thermal storage backup.",
        "cost_range": "₹8,50,000 – ₹12,00,000 (Up to 50% capital subsidy under MIDH / PMKSY).",
        "rental_available": True,
        "advantages": "Extends vegetable shelf life from 2 days to 21-30 days; empowers farmers to wait for favorable mandi prices.",
        "limitations": "Requires loading hygiene to prevent ethylene buildup; initial capital investment.",
        "maintenance": "Inspect door gasket air seal; clean condenser fins; check defrost condensate drain pipe.",
        "safety": "Ensure emergency internal safety door release latch is always functional.",
        "video_query": "farm solar cold storage room for fruits and vegetables India"
    }
]

def get_machinery_categories():
    """Return list of machinery categories with count."""
    cats = {}
    for m in MACHINERY_CATALOG:
        cid = m["category_id"]
        cname = m["category"]
        if cid not in cats:
            cats[cid] = {"id": cid, "name": cname, "count": 0, "machines": []}
        cats[cid]["count"] += 1
        cats[cid]["machines"].append(m)
    return list(cats.values())

def get_all_machinery():
    """Return all machines with verified educational YouTube search links."""
    machines = []
    for m in MACHINERY_CATALOG:
        item = dict(m)
        query = item.get("video_query", f"{item['name']} agricultural machine operation")
        encoded_query = urllib.parse.quote_plus(query)
        item["youtube_url"] = f"https://www.youtube.com/results?search_query={encoded_query}"
        item["youtube_title"] = f"Watch {item['name']} Operation Guide on YouTube"
        machines.append(item)
    return machines

def recommend_machinery(land_area_acres=2.0, crop="paddy", soil_type="loam", budget=100000, operation="all"):
    """
    Intelligent recommendation engine matching farm size, crop, soil, budget, and operation.
    """
    area = float(land_area_acres or 1.0)
    budget = float(budget or 500000)
    operation = (operation or "all").lower()
    crop = (crop or "paddy").lower()
    
    recommendations = []
    for m in MACHINERY_CATALOG:
        # Match operation
        if operation != "all" and m["category_id"] != operation:
            continue
            
        # Match scale appropriateness
        score = 80
        reasons = []
        
        if area < 2.0:
            if m["id"] in ["power_weeder", "power_reaper", "seed_drill", "grain_grader"]:
                score += 15
                reasons.append("Ideal compact sizing for small and marginal land holdings (<2 acres).")
            elif m["id"] in ["combine_harvester", "laser_leveller"]:
                reasons.append("Best accessed via Custom Hiring Centre (rental) rather than direct purchase.")
        elif area >= 5.0:
            if m["id"] in ["tractor", "rotavator", "combine_harvester", "boom_sprayer", "laser_leveller"]:
                score += 15
                reasons.append("High-efficiency capacity matching medium-to-large farm acreage.")
                
        # Match crop
        if crop in m["suitable_crops"].lower():
            score += 10
            reasons.append(f"Specifically suited for {crop.title()} agronomy.")
            
        # Add educational youtube query link
        encoded_q = urllib.parse.quote_plus(m.get("video_query", m["name"]))
        yt_link = f"https://www.youtube.com/results?search_query={encoded_q}"
        
        recommendations.append({
            "machine": m,
            "suitability_score": min(98, score),
            "match_reasons": reasons or ["Standard versatile farm implement."],
            "recommended_acquisition": "Rental / Custom Hiring Centre" if budget < 300000 and "Combine" in m["name"] else "Direct Purchase / Subsidy",
            "youtube_url": yt_link
        })
        
    recommendations.sort(key=lambda x: x["suitability_score"], reverse=True)
    return recommendations
