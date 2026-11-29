"""
SmartFarm 360 - Crop Cultivation Guide Service
Authoritative agronomic guidance based on ICAR, TNAU, and State Agricultural Universities.
Covers 6 essential stages: Land Preparation, Seed & Sowing, Fertilizers, Growth Stages,
Integrated Pest & Disease Management, and Harvesting & Storage.
"""

from datetime import datetime, timedelta
import logging
from services.gemini_service import ask_gemini

logger = logging.getLogger(__name__)

# Authoritative crop cultivation knowledge base
CROP_GUIDE_DATA = {
    "rice": {
        "crop_name": "Paddy / Rice (Oryza sativa)",
        "tamil_name": "நெல் (Nel)",
        "duration_days": 125,
        "image": "crop_rice.webp",
        "varieties": [
            {"name": "CO 51", "duration": "105-110 days", "yield": "6.5 t/ha", "desc": "Blast resistant, fine grain, short duration."},
            {"name": "ADT 43", "duration": "110-115 days", "yield": "6.0 t/ha", "desc": "Early duration, popular kuruvai/kar variety."},
            {"name": "BPT 5204 (Samba Mahsuri)", "duration": "145-150 days", "yield": "6.5 t/ha", "desc": "Premium medium slender grain, high market value."},
            {"name": "CR 1009 Sub 1", "duration": "155 days", "yield": "5.5 t/ha", "desc": "Submergence tolerant, suited for lowlands and samba."}
        ],
        "stages": [
            {"stage": "Nursery & Seedling", "start_day": 0, "end_day": 25, "focus": "Root development, seedling vigor, nursery pest scouting"},
            {"stage": "Tillering & Vegetative", "start_day": 26, "end_day": 55, "focus": "Panicle initiation, basal & top-dressing N, shallow water management"},
            {"stage": "Stem Elongation & Panicle Initiation", "start_day": 56, "end_day": 75, "focus": "Stem borer check, potassium top dressing, moisture maintenance"},
            {"stage": "Flowering & Heading", "start_day": 76, "end_day": 95, "focus": "Standing water 3-5 cm, monitor false smut and sheath blight"},
            {"stage": "Grain Filling (Milk & Dough)", "start_day": 96, "end_day": 115, "focus": "Avoid water deficit, alternate wetting and drying, drain before harvest"},
            {"stage": "Ripening & Maturity", "start_day": 116, "end_day": 125, "focus": "85% grains straw yellow, harvest at 20-22% moisture"}
        ],
        "land_prep": {
            "ploughing": "Plough the field twice with disc/mould board plough followed by puddling twice with cage wheels in standing water.",
            "soil_conditioning": "Apply 12.5 tonnes of well-rotted FYM (Farm Yard Manure) or green manure (Sesbania/Daincha @ 12 kg/ha) 15 days before puddling.",
            "drainage": "Provide peripheral drainage channels 30 cm wide and 15 cm deep to prevent water stagnation and facilitate intermittent aeration.",
            "levelling": "Level thoroughly with a wooden plank or laser leveller to maintain uniform 2-3 cm standing water layer."
        },
        "seeds_sowing": {
            "seed_rate": "30-35 kg/ha for transplanted seedlings; 7-8 kg/ha for SRI (System of Rice Intensification); 40-50 kg/ha for direct wet seeding.",
            "seed_treatment": "Treat seeds with Pseudomonas fluorescens @ 10 g/kg seed or Carbendazim @ 2 g/kg. Soak in Azospirillum & Phosphobacteria bio-slurry @ 600 g/ha.",
            "nursery": "Raised nursery beds of 1.5 m width and convenient length. Sow sprouted seeds uniformly. Irrigate nursery gently.",
            "transplanting": "Transplant 18-22 day old seedlings (SRI: 12-14 days). Plant 2-3 seedlings per hill at 20 x 10 cm spacing (SRI: 25 x 25 cm single seedling)."
        },
        "fertilizer": {
            "basal": "Apply 50% of recommended P (50 kg P2O5/ha as SSP) and 25% of N (30 kg N/ha as Urea) + Zinc Sulphate @ 25 kg/ha before last puddling. Never mix Zinc with DAP.",
            "top_dress_1": "Tillering stage (20-25 DAT): Apply 25% N (30 kg/ha) + 50% K (25 kg K2O/ha as MOP).",
            "top_dress_2": "Panicle initiation (40-45 DAT): Apply 25% N (30 kg/ha) + 25% K (12.5 kg K2O/ha).",
            "top_dress_3": "Heading stage (60-65 DAT): Apply remaining 20% N (24 kg/ha) + 25% K (12.5 kg/ha) based on leaf color chart (LCC)."
        },
        "ipm": {
            "pests": [
                {"name": "Yellow Stem Borer", "symptom": "Dead hearts in vegetative stage, White heads in flowering stage.", "control": "Install pheromone traps @ 12/ha. Spray Chlorantraniliprole 18.5 SC @ 0.3 ml/L or Cartap hydrochloride 50 SP @ 2 g/L."},
                {"name": "Brown Plant Hopper (BPH)", "symptom": "Hopper burn, drying in circular patches in field.", "control": "Avoid excess urea. Maintain alternate wetting & drying. Spray Pymetrozine 50 WG @ 0.6 g/L or Triflumezopyrim 10 SC @ 0.5 ml/L."}
            ],
            "diseases": [
                {"name": "Blast (Magnaporthe oryzae)", "symptom": "Spindle-shaped spots on leaves with grey center and brown margin; neck rot.", "control": "Avoid excess nitrogen. Spray Tricyclazole 75 WP @ 0.6 g/L or Isoprothiolane 40 EC @ 1.5 ml/L."},
                {"name": "Sheath Blight (Rhizoctonia solani)", "symptom": "Snake-skin lesions on sheath near water line.", "control": "Spray Validamycin 3L @ 2.5 ml/L or Hexaconazole 5 EC @ 2 ml/L."}
            ]
        },
        "harvesting": {
            "maturity_signs": "85-90% of panicles turn golden yellow. Grains in lower portion become hard and dry.",
            "method": "Drain field 10 days before harvest. Cut manually using serrated sickles or combine harvester.",
            "threshing_storage": "Thresh immediately. Sun dry paddy on tarpaulin to 12-14% moisture before bagging in HDPE bags. Store on wooden pallets."
        }
    },
    "tomato": {
        "crop_name": "Tomato (Solanum lycopersicum)",
        "tamil_name": "தக்காளி (Thakkali)",
        "duration_days": 130,
        "image": "crop_tomato.webp",
        "varieties": [
            {"name": "Shivam / US 440", "duration": "120-130 days", "yield": "50-60 t/ha", "desc": "High yielding F1 hybrid, firm fruits, excellent long transit tolerance."},
            {"name": "Arka Rakshak", "duration": "130-140 days", "yield": "70-80 t/ha", "desc": "Triple disease resistant (ToLCV + BW + Early Blight), IIHR release."},
            {"name": "PKM 1", "duration": "135 days", "yield": "35-40 t/ha", "desc": "TNAU variety, determinate, juicy fruits suited for local consumption."}
        ],
        "stages": [
            {"stage": "Pro-tray Nursery", "start_day": 0, "end_day": 25, "focus": "Protected shade net nursery, damping-off prevention, root trainers"},
            {"stage": "Establishment & Vegetative", "start_day": 26, "end_day": 50, "focus": "Staking with bamboo poles/twine, drip fertigation, early shoot pruning"},
            {"stage": "Flowering & Fruit Set", "start_day": 51, "end_day": 75, "focus": "Calcium-Boron foliar spray for blossom-end rot prevention, water regularity"},
            {"stage": "Fruit Development", "start_day": 76, "end_day": 100, "focus": "Fruit borer management, potassium fertigation for fruit weight & color"},
            {"stage": "Harvesting Flush 1 & 2", "start_day": 101, "end_day": 130, "focus": "Breaker stage picking for transit, red ripe for processing, grading"}
        ],
        "land_prep": {
            "ploughing": "Deep ploughing 2-3 times with rotavator to achieve fine tilth. Form raised beds 90 cm width, 30 cm height with 40 cm furrow.",
            "soil_conditioning": "Incorporate 25 t/ha well decomposed FYM + 2 kg Trichoderma viride + 2 kg Pseudomonas fluorescens mixed in 200 kg FYM.",
            "drainage": "Furrow irrigation or drip system with raised beds ensures zero water stagnation around the root crown.",
            "mulching": "Lay 25-30 micron UV-stabilized silver/black plastic mulch film to suppress weeds and conserve soil moisture."
        },
        "seeds_sowing": {
            "seed_rate": "100-150 g/ha for F1 hybrids; 300 g/ha for open-pollinated varieties.",
            "seed_treatment": "Treat seeds with Trichoderma harzianum @ 5 g/kg seed + Imidacloprid 70 WS @ 3 g/kg for sucking pest protection in nursery.",
            "nursery": "Grow in 98-well protrays filled with sterilized cocopeat amended with neem cake and biofertilizers under 50% shade net.",
            "transplanting": "Transplant 25-day old vigorous seedlings at 60 cm intra-row and 90 cm inter-row spacing on raised beds."
        },
        "fertilizer": {
            "basal": "Basal dose: 50 kg N, 100 kg P2O5, 50 kg K2O per hectare along with 10 kg Borax and 25 kg Zinc sulphate.",
            "top_dress_1": "Vegetative stage: Fertigate with 19-19-19 water soluble fertilizer @ 4 kg/ha twice weekly.",
            "top_dress_2": "Flowering & Fruit set: Fertigate with 13-0-45 (Potassium Nitrate) @ 5 kg/ha and 12-61-00 (MAP) @ 3 kg/ha.",
            "top_dress_3": "Foliar spray: Calcium Chloride (0.3%) or Calcium Nitrate (0.5%) + Boron (0.1%) to prevent blossom-end rot."
        },
        "ipm": {
            "pests": [
                {"name": "Fruit Borer (Helicoverpa armigera)", "symptom": "Circular bore holes in fruits with larval droppings, rotting.", "control": "Plant marigold as trap crop (1:16 ratio). Install 12 pheromone traps/ha. Spray Spinosad 45 SC @ 0.3 ml/L or Flubendiamide 480 SC @ 0.2 ml/L."},
                {"name": "Whitefly & Leaf Miner", "symptom": "Leaf curl virus transmission, silver serpentine mines on leaves.", "control": "Install yellow sticky traps @ 25/ha. Spray Neem oil 1500 ppm @ 3 ml/L or Cyantraniliprole 10.26 OD @ 1.8 ml/L."}
            ],
            "diseases": [
                {"name": "Early Blight (Alternaria solani)", "symptom": "Concentric rings ('target board') on older leaves leading to defoliation.", "control": "Spray Mancozeb 75 WP @ 2.5 g/L or Azoxystrobin + Difenoconazole @ 1 ml/L."},
                {"name": "Bacterial Wilt (Ralstonia solanacearum)", "symptom": "Sudden daytime wilting of healthy green plants without yellowing.", "control": "Drench roots with Streptocycline @ 1 g/10 L + Copper Oxychloride @ 2.5 g/L. Use resistant rootstocks."}
            ]
        },
        "harvesting": {
            "maturity_signs": "Pick at 'Breaker stage' (10% pink color at blossom end) for distant markets; 'Pink' to 'Red ripe' for local retail.",
            "method": "Gently twist fruits with pedicel attached during cool morning or evening hours. Place in plastic crates, avoid stacking over 3 layers.",
            "threshing_storage": "Sort and grade by size and color. Store at 12-15°C with 85-90% RH for 14-20 days shelf life."
        }
    },
    "maize": {
        "crop_name": "Maize / Corn (Zea mays)",
        "tamil_name": "மக்காச்சோளம் (Makkacholam)",
        "duration_days": 105,
        "image": "crop_maize.webp",
        "varieties": [
            {"name": "CO 6 / CO H(M) 8", "duration": "95-100 days", "yield": "7.5-8.0 t/ha", "desc": "High grain yield, bold yellow grain, drought tolerant."},
            {"name": "DKC 9108 (Bayer)", "duration": "100-105 days", "yield": "8.5-9.0 t/ha", "desc": "High yielding commercial hybrid, strong stalk, heavy cob fill."},
            {"name": "Pioneer P3396", "duration": "105-110 days", "yield": "8.0-9.2 t/ha", "desc": "Excellent adaptability, stay-green trait, high starch content."}
        ],
        "stages": [
            {"stage": "Sowing to Emergence", "start_day": 0, "end_day": 12, "focus": "Uniform germination, soil moisture check, pre-emergence weed control"},
            {"stage": "Knee-High Stage (V6-V8)", "start_day": 13, "end_day": 35, "focus": "Fall Armyworm (FAW) whorl scouting, first top-dressing urea, earthing up"},
            {"stage": "Tasseling & Silking (R1)", "start_day": 36, "end_day": 60, "focus": "Critical water stage! Do not allow moisture stress. Second top-dressing"},
            {"stage": "Grain Filling (Milk to Dough)", "start_day": 61, "end_day": 85, "focus": "Cob borer check, adequate soil moisture for complete grain filling"},
            {"stage": "Physiological Maturity & Harvest", "start_day": 86, "end_day": 105, "focus": "Black layer formation at grain base, husk leaves turn paper-dry"}
        ],
        "land_prep": {
            "ploughing": "Plough field to fine tilth with disc plough followed by cultivator twice. Form ridges and furrows at 60 cm spacing.",
            "soil_conditioning": "Apply 12.5 t/ha FYM or compost along with Azospirillum @ 2 kg and Phosphobacteria @ 2 kg/ha mixed with 100 kg FYM.",
            "drainage": "Ensure furrows have 0.2-0.3% slope to avoid water stagnation, as maize is highly sensitive to waterlogging.",
            "levelling": "Well levelled field prevents uneven water distribution in furrows."
        },
        "seeds_sowing": {
            "seed_rate": "18-20 kg/ha for hybrids; 25 kg/ha for composites.",
            "seed_treatment": "Treat with Thiamethoxam 30 FS @ 4 ml/kg seed (for early shoot fly/FAW) + Trichoderma viride @ 4 g/kg.",
            "nursery": "Direct sowing on side of ridges at 1/3 height from top.",
            "transplanting": "Sow at 60 cm row-to-row and 20-25 cm plant-to-plant spacing at 4 cm depth. Thin out to single plant/hill at 12 DAS."
        },
        "fertilizer": {
            "basal": "Apply 25% N (35 kg/ha) + 100% P2O5 (60 kg/ha) + 50% K2O (25 kg/ha) + 25 kg Zinc sulphate in furrows before sowing.",
            "top_dress_1": "At knee-high stage (25-30 DAS): Top dress 50% N (70 kg/ha) + 50% K2O (25 kg/ha) followed by earthing up.",
            "top_dress_2": "At tasseling stage (45-50 DAS): Top dress remaining 25% N (35 kg/ha).",
            "top_dress_3": "Foliar spray: 1% Micronutrient mixture (Fe, Zn, B) at 35 and 50 DAS for enhanced grain setting."
        },
        "ipm": {
            "pests": [
                {"name": "Fall Armyworm (Spodoptera frugiperda)", "symptom": "Elongated papery feeding windows on leaves, sawdust-like frass in whorls, chewed tassel/cobs.", "control": "Scout weekly. Apply Metarhizium rileyi or Beauveria bassiana @ 5 g/L early. For heavy infestation, spray Chlorantraniliprole 18.5 SC @ 0.4 ml/L or Emamectin benzoate 5 SG @ 0.4 g/L directly into whorls."},
                {"name": "Stem Borer (Chilo partellus)", "symptom": "Pin holes on leaves, central shoot drying (dead heart).", "control": "Apply Carbofuran 3G granules @ 8 kg/ha in leaf whorls at 25 DAS."}
            ],
            "diseases": [
                {"name": "Maydis Leaf Blight", "symptom": "Elongated elliptical grayish-buff lesions with brownish borders.", "control": "Spray Mancozeb @ 2.5 g/L or Tebuconazole @ 1 ml/L upon first symptom."},
                {"name": "Turcicum Leaf Blight", "symptom": "Long boat-shaped grayish spindle spots on lower leaves.", "control": "Spray Propiconazole 25 EC @ 1 ml/L."}
            ]
        },
        "harvesting": {
            "maturity_signs": "Sheath covering the cob turns dry, papery brown. Grains show distinct black layer at hilum (placental junction).",
            "method": "De-husk cobs and snap from stalks manually or harvest with maize combine harvester.",
            "threshing_storage": "Dry cobs in sun to 13% grain moisture before mechanical shelling. Store clean grains in moisture-proof bags."
        }
    },
    "cotton": {
        "crop_name": "Cotton (Gossypium hirsutum)",
        "tamil_name": "பருத்தி (Paruthi)",
        "duration_days": 160,
        "image": "crop_cotton.webp",
        "varieties": [
            {"name": "RCH 659 BG II", "duration": "150-160 days", "yield": "2.8-3.2 t/ha", "desc": "Bt hybrid, broad boll size, resistant to American bollworm."},
            {"name": "DCH 32", "duration": "170-180 days", "yield": "2.0-2.5 t/ha", "desc": "Extra-long staple hybrid, premium spinning quality."},
            {"name": "Suraj", "duration": "140-150 days", "yield": "2.2-2.5 t/ha", "desc": "Non-Bt high yielding variety released by CICR Nagpur."}
        ],
        "stages": [
            {"stage": "Germination & Square Formation", "start_day": 0, "end_day": 45, "focus": "Sucking pest control, gap filling within 10 days, weed management"},
            {"stage": "Flowering & Peak Boll Setting", "start_day": 46, "end_day": 95, "focus": "Pink bollworm pheromone monitoring, magnesium sulphate foliar spray"},
            {"stage": "Boll Development", "start_day": 96, "end_day": 130, "focus": "Avoid water logging, potassium nitrate foliar spray for boll weight"},
            {"stage": "Boll Bursting & Picking", "start_day": 131, "end_day": 160, "focus": "Clean picking in morning hours, avoid trash/bract contamination"}
        ],
        "land_prep": {
            "ploughing": "Deep summer ploughing to 30 cm depth to expose pupae of bollworms. Two passes with cultivator to achieve deep, friable seedbed.",
            "soil_conditioning": "Apply 10 t/ha FYM + 250 kg Neem cake before final harrowing.",
            "drainage": "Cotton cannot tolerate waterlogging for even 24 hours. Form broad beds and furrows (BBF) at 120 cm intervals.",
            "levelling": "Gentle gradient ensuring rapid drainage of excess monsoon runoff."
        },
        "seeds_sowing": {
            "seed_rate": "2.0-2.5 kg/ha for Bt hybrids; 12-15 kg/ha for varieties.",
            "seed_treatment": "Delint acid-treated seeds with Imidacloprid 70 WS @ 5 g/kg seed + Trichoderma viride @ 4 g/kg.",
            "nursery": "Direct dibbling.",
            "transplanting": "Dibble 2 seeds per hill at 90 x 60 cm spacing (or 120 x 45 cm for HDPS). Thin to single healthy plant at 15-20 DAS."
        },
        "fertilizer": {
            "basal": "Basal: 25% N (30 kg/ha) + 100% P2O5 (60 kg/ha) + 50% K2O (30 kg/ha) + 20 kg Sulphur per ha.",
            "top_dress_1": "Square formation (40-45 DAS): Top dress 50% N (60 kg/ha) followed by earthing up.",
            "top_dress_2": "Peak flowering (65-70 DAS): Top dress remaining 25% N (30 kg/ha) + 50% K2O (30 kg/ha).",
            "top_dress_3": "Foliar spray: 1% MgSO4 + 1% Urea at 50 & 70 DAS to prevent red leaf disease (leaf reddening)."
        },
        "ipm": {
            "pests": [
                {"name": "Pink Bollworm (Pectinophora gossypiella)", "symptom": "Rosetted flowers, exit holes in bolls, stained lint, damaged seeds.", "control": "Install 10 pink bollworm pheromone traps/ha. Release Trichogramma @ 1.5 lakh/ha. Spray Profenofos 50 EC @ 2 ml/L or Emamectin benzoate 5 SG @ 0.5 g/L."},
                {"name": "Sucking Pests (Aphids, Jassids, Thrips, Whitefly)", "symptom": "Downward leaf curling, yellow hopper burn on leaf margins.", "control": "Spray Flonicamid 50 WG @ 0.3 g/L or Diafenthiuron 50 WP @ 1.2 g/L."}
            ],
            "diseases": [
                {"name": "Bacterial Blight / Angular Leaf Spot", "symptom": "Angular water-soaked spots on leaves bounded by veins.", "control": "Spray Streptocycline @ 1 g + Copper Oxychloride @ 2.5 g in 10 L water."},
                {"name": "Grey Mildew (Dahiya disease)", "symptom": "White powdery angular growth on lower surface of leaves.", "control": "Spray Wettable Sulphur @ 2.5 g/L or Carbendazim @ 1 g/L."}
            ]
        },
        "harvesting": {
            "maturity_signs": "Bolls burst open fully exposing fluffy white seed cotton (kapas).",
            "method": "Pick clean cotton in dry morning hours after dew has evaporated. Keep separate pickings (1st & 2nd are highest quality).",
            "threshing_storage": "Dry kapas on clean cement floor or tarpaulin to <8% moisture. Store in dry, well-ventilated godowns free from moisture and grease."
        }
    },
    "sugarcane": {
        "crop_name": "Sugarcane (Saccharum officinarum)",
        "tamil_name": "கரும்பு (Karumbu)",
        "duration_days": 365,
        "image": "crop_sugarcane.webp",
        "varieties": [
            {"name": "Co 0238 (Karan 4)", "duration": "330-360 days", "yield": "110-130 t/ha", "desc": "Revolutionary high sucrose early variety, excellent tillering."},
            {"name": "Co 86032 (Nayana)", "duration": "360 days", "yield": "120-140 t/ha", "desc": "Top variety in Southern India, high jaggery recovery, drought hardy."},
            {"name": "CoC 13339", "duration": "330 days", "yield": "115 t/ha", "desc": "Early mid-late maturing, red rot resistant, TNAU/SBI release."}
        ],
        "stages": [
            {"stage": "Germination Phase", "start_day": 0, "end_day": 35, "focus": "Bud sprout, sett decay check, early shoot borer monitoring"},
            {"stage": "Tillering (Formative Phase)", "start_day": 36, "end_day": 100, "focus": "Heavy irrigation need, partial earthing up, weed suppression"},
            {"stage": "Grand Growth Phase", "start_day": 101, "end_day": 270, "focus": "Rapid internode elongation, full earthing up, detrashed leaves on soil"},
            {"stage": "Ripening & Maturity Phase", "start_day": 271, "end_day": 365, "focus": "Withhold water 15 days before cutting, brix check (>18-20%)"}
        ],
        "land_prep": {
            "ploughing": "Deep ploughing with subsoiler/chisel plough to break hard pan, followed by 3 disk harrow passes. Form furrows at 120-150 cm spacing for wider-row mechanized planting.",
            "soil_conditioning": "Apply 25 t/ha FYM or pressmud cake (10 t/ha) + Azospirillum (5 kg/ha) in furrows.",
            "drainage": "Deep drainage furrows every 10 rows to remove heavy monsoon runoff.",
            "levelling": "Smooth grade to ensure uniform furrow flood irrigation or drip lateral placement."
        },
        "seeds_sowing": {
            "seed_rate": "75,000 two-budded setts/ha or 50,000 single-bud chip seedlings/ha (SSI technology).",
            "seed_treatment": "Dip setts in Carbendazim 50 WP (1 g/L) + Chlorpyrifos 20 EC (2 ml/L) in hot water (50°C) for 15 mins to eliminate smut and grassy shoot.",
            "nursery": "Grow single-bud chips in protrays for 30 days under Sustainable Sugarcane Initiative (SSI).",
            "transplanting": "Plant two-bud setts end-to-end in furrows and cover with 2-3 cm soil. In SSI, transplant single seedlings at 150 x 60 cm spacing."
        },
        "fertilizer": {
            "basal": "Basal at planting: 25% N (70 kg/ha) + 100% P2O5 (60 kg/ha) + 25% K2O (28 kg/ha) + 25 kg Ferrous sulphate + 25 kg Zinc sulphate.",
            "top_dress_1": "Tillering (30-45 DAP): Top dress 25% N (70 kg/ha) + 25% K2O (28 kg/ha).",
            "top_dress_2": "Peak tillering (90 DAP): Top dress 25% N (70 kg/ha) + 25% K2O (28 kg/ha) with partial earthing up.",
            "top_dress_3": "Grand growth (150 DAP): Top dress remaining 25% N (70 kg/ha) + 25% K2O (28 kg/ha) followed by final earthing up."
        },
        "ipm": {
            "pests": [
                {"name": "Early Shoot Borer (Chilo infuscatellus)", "symptom": "Dead hearts in 1-3 month old tillers that pull out easily with foul odor.", "control": "Soil application of Fipronil 0.3 GR @ 25 kg/ha at planting or spray Chlorantraniliprole 18.5 SC @ 0.4 ml/L at 30 DAP."},
                {"name": "Internode Borer & Woolly Aphid", "symptom": "Constricted internodes, white woolly colonies under leaves producing sooty mold.", "control": "Release egg parasitoid Trichogramma chilonis @ 2.5 cc/ha fortnightly from 4th month."}
            ],
            "diseases": [
                {"name": "Red Rot (Colletotrichum falcatum)", "symptom": "Third/fourth leaf yellowing, split cane shows red pith with cross white patches and alcohol odor.", "control": "Use SBI certified disease-free setts. Drench with Carbendazim @ 1 g/L. Uproot and burn diseased clumps immediately."},
                {"name": "Smut (Sporisorium scitamineum)", "symptom": "Emergence of black whip-like curved structure from central spindle.", "control": "Rogue out infected shoots inside plastic cover to avoid spore drift."}
            ]
        },
        "harvesting": {
            "maturity_signs": "Brix reading on hand refractometer reaches 18-20%. Crop age completes 11-12 months. Bottom leaves dry.",
            "method": "Cut canes flush with ground level using sharp sugarcane knives (bottom internodes contain highest sugar concentration).",
            "threshing_storage": "De-trash canes and transport to sugar mill within 24-48 hours to minimize sucrose inversion (dextran loss)."
        }
    },
    "groundnut": {
        "crop_name": "Groundnut / Peanut (Arachis hypogaea)",
        "tamil_name": "நிலக்கடலை (Nilakkadalai)",
        "duration_days": 110,
        "image": "crop_groundnut.webp",
        "varieties": [
            {"name": "TMV (Gn) 13", "duration": "105-110 days", "yield": "2.5-2.8 t/ha", "desc": "High shelling percentage (72%), Spanish bunch type, drought tolerant."},
            {"name": "KDG 128 (Phule Unnati)", "duration": "105-112 days", "yield": "2.8-3.2 t/ha", "desc": "High oil content (51%), bold pods, resistant to stem rot."},
            {"name": "VRI 8", "duration": "105-110 days", "yield": "2.7 t/ha", "desc": "Released by Vridhachalam, high pod density, well suited for rainfed."}
        ],
        "stages": [
            {"stage": "Emergence & Early Vegetative", "start_day": 0, "end_day": 20, "focus": "Uniform stand, root nodulation, weed-free environment"},
            {"stage": "Flowering & Peg Initiation (Critical)", "start_day": 21, "end_day": 45, "focus": "Gypsum application (400 kg/ha), shallow earthing up, do NOT disturb soil after peg entry!"},
            {"stage": "Pod Development (Pegging)", "start_day": 46, "end_day": 80, "focus": "Adequate soil moisture in top 10 cm, collar rot scouting"},
            {"stage": "Pod Maturation & Harvest", "start_day": 81, "end_day": 110, "focus": "Inner shell wall turns brownish-black, seed coat develops true color"}
        ],
        "land_prep": {
            "ploughing": "Plough 2-3 times to create friable, loose topsoil (15-20 cm deep) so pegs penetrate easily without resistance.",
            "soil_conditioning": "Apply 10 t/ha well decomposed FYM + 2 kg Trichoderma viride per ha.",
            "drainage": "Form broad beds and furrows (BBF) 1.2 m wide or ridges at 30 cm spacing for ease of pegging.",
            "levelling": "Even surface prevents localized water ponding which causes pod rot."
        },
        "seeds_sowing": {
            "seed_rate": "120-140 kg/ha kernels for bunch type; 150 kg/ha for semi-spreading.",
            "seed_treatment": "Treat kernels with Tebuconazole 2% DS @ 1.5 g/kg seed + Rhizobium & Phosphobacteria biofertilizers @ 600 g/ha.",
            "nursery": "Direct sowing.",
            "transplanting": "Sow at 30 cm row-to-row and 10 cm plant-to-plant spacing at 4-5 cm depth."
        },
        "fertilizer": {
            "basal": "Basal: 17 kg N, 34 kg P2O5, 54 kg K2O/ha + 20 kg Zinc Sulphate + 10 kg Borax.",
            "top_dress_1": "At 40-45 DAS (Pegging stage): CRITICAL: Apply 400 kg Gypsum/ha around root zone and lightly incorporate. Calcium in gypsum ensures pod filling and eliminates blind pods ('pops').",
            "top_dress_2": "Foliar spray: 0.5% FeSO4 + 0.1% Citric acid at 30 & 45 DAS if leaves show iron chlorosis (yellowing between veins).",
            "top_dress_3": "Foliar spray: 1% Urea + 0.5% Potassium Chloride at 60 DAS to sustain leaf photosynthesis during pod filling."
        },
        "ipm": {
            "pests": [
                {"name": "Leaf Miner (Aproaerema modicella)", "symptom": "Small blister-like mines on leaflets, later webbing and drying.", "control": "Set up light traps. Spray Dimethoate 30 EC @ 1.7 ml/L or Quinalphos 25 EC @ 2 ml/L."},
                {"name": "Spodoptera litura & Red Hairy Caterpillar", "symptom": "Defoliation, skeletonized leaves.", "control": "Trench around field for caterpillars. Spray Chlorantraniliprole 18.5 SC @ 0.3 ml/L."}
            ],
            "diseases": [
                {"name": "Tikka Leaf Spot & Rust", "symptom": "Small circular brown-black spots with yellow halos; orange-brown pustules on underside.", "control": "Spray Mancozeb 75 WP @ 2 g/L or Hexaconazole 5 EC @ 1.5 ml/L at 40 and 60 DAS."},
                {"name": "Collar Rot / Stem Rot (Sclerotium rolfsii)", "symptom": "White mycelial fan around collar region at ground line with mustard-like sclerotia, plant wilts.", "control": "Soil drenching with Carbendazim @ 1 g/L or Validamycin @ 2 ml/L."}
            ]
        },
        "harvesting": {
            "maturity_signs": "Older leaves turn yellow and drop. Pull out sample plant: 75-80% pods show inner shell netting dark brown/black.",
            "method": "Irrigate lightly 2 days before harvest if soil is hard. Pull out plants manually or with tractor-mounted groundnut digger shaker.",
            "threshing_storage": "Strip pods using mechanical pod stripper. Sun dry pods on threshing floor for 4-5 days to <9% pod moisture. Store in dry ventilated gunny bags with lime dusting."
        }
    },
    "banana": {
        "crop_name": "Banana (Musa acuminata / paradisiaca)",
        "tamil_name": "வாழை (Vazhai)",
        "duration_days": 330,
        "image": "crop_banana.webp",
        "varieties": [
            {"name": "Grand Naine (G9)", "duration": "300-330 days", "yield": "80-100 t/ha", "desc": "Cavendish subgroup, heavy uniform bunches (30-35 kg), export standard."},
            {"name": "Nendran", "duration": "300-320 days", "yield": "25-30 t/ha", "desc": "Kerala/TN staple for chips and cooking, high processing demand."},
            {"name": "Red Banana (Sevvazhai)", "duration": "420-450 days", "yield": "25-30 t/ha", "desc": "Nutritionally rich, premium market retail price."}
        ],
        "stages": [
            {"stage": "Establishment Phase", "start_day": 0, "end_day": 60, "focus": "Root establishment, sucker pruning, nematode prevention"},
            {"stage": "Vegetative Phase", "start_day": 61, "end_day": 180, "focus": "Rapid leaf emergence, fortnightly fertigation, weed control"},
            {"stage": "Shooting & Bunch Emergence", "start_day": 181, "end_day": 240, "focus": "Denavelling (removal of male bud), bunch feeding, propping with bamboo poles"},
            {"stage": "Bunch Maturation & Harvest", "start_day": 241, "end_day": 330, "focus": "Bunch sleeving with blue polybags, retain 8-10 functional green leaves"}
        ],
        "land_prep": {
            "ploughing": "Deep ploughing 4 times to fine tilth. Dig pits of 45 x 45 x 45 cm or form continuous trenches for drip irrigation.",
            "soil_conditioning": "Fill each pit with 10 kg FYM + 250 g Neem cake + 50 g Trichoderma viride mixed in topsoil.",
            "drainage": "Drainage is vital! High water table (<60 cm) causes root asphyxiation. Provide peripheral deep drains 60 cm deep.",
            "levelling": "Pit alignment at 1.8 x 1.8 m (tissue culture G9) or paired row 1.5 x 1.5 x 2.0 m."
        },
        "seeds_sowing": {
            "seed_rate": "3,000 plants/ha for 1.8 x 1.8 m spacing; 3,500 plants/ha in paired row system.",
            "seed_treatment": "Use disease-free primary-hardened tissue culture plants or healthy sword suckers (1.5-2.0 kg) pared and dipped in Carbendazim 2 g/L.",
            "nursery": "Secondary hardening in 50% shade net if sourcing small tissue culture plantlets.",
            "transplanting": "Plant tissue culture plantlets in pits without breaking root ball. Press soil firmly around stem."
        },
        "fertilizer": {
            "basal": "Basal at planting: 50 g DAP + 100 g MOP + 10 g Carbofuran per plant pit.",
            "top_dress_1": "2nd to 4th month: 100 g Urea + 100 g MOP per plant applied in 15 cm ring away from pseudostem.",
            "top_dress_2": "5th to 7th month: 100 g Urea + 150 g MOP per plant with earthing up.",
            "top_dress_3": "Shooting stage: Bunch spray with Potassium Dihydrogen Phosphate (0.5%) + Urea (1%) after removal of male bud."
        },
        "ipm": {
            "pests": [
                {"name": "Pseudostem Weevil & Corm Weevil", "symptom": "Jelly exudation on trunk, pinhead holes with fibrous frass, toppling.", "control": "Inject Monocrotophos (1:4 in water) 4 ml at 30 cm intervals or swab stem with Chlorpyrifos 20 EC @ 2.5 ml/L. Keep banana basin clean."},
                {"name": "Nematodes (Radopholus similis)", "symptom": "Purple-red lesions on corm roots, weak anchorage, unthrifty bunches.", "control": "Apply Neem cake @ 500 g/plant + Paecilomyces lilacinus @ 20 g/plant at planting."}
            ],
            "diseases": [
                {"name": "Sigatoka Leaf Spot (Mycosphaerella musicola)", "symptom": "Spindle-shaped yellow streaks on leaves turning dark brown with grey center, premature leaf drying.", "control": "Spray Propiconazole 25 EC @ 1 ml/L or Mineral oil (Banole) @ 10 ml/L at 20 day intervals."},
                {"name": "Panama Wilt (Fusarium oxysporum f. sp. cubense)", "symptom": "Lower leaves turn bright yellow, buckle at junction, longitudinal split at base of pseudostem.", "control": "Plant resistant Cavendish G9. Drench infected pits with Carbendazim @ 2 g/L + copper oxychloride."}
            ]
        },
        "harvesting": {
            "maturity_signs": "Fingers become round and angles disappear. Dried floral remnants fall off easily with touch. 75-80% maturity for distant transit.",
            "method": "Cut bunch retaining 15-20 cm stalk above first hand. Use cushioned foam trays to transport bunches to packing shed.",
            "threshing_storage": "Wash bunches in alum water (0.1%) to remove latex, dip in Carbendazim (0.1%), dry and pack into corrugated carton boxes. Store at 13.5°C."
        }
    },
    "chilli": {
        "crop_name": "Chilli / Hot Pepper (Capsicum annuum)",
        "tamil_name": "மிளகாய் (Milagai)",
        "duration_days": 150,
        "image": "crop_chilli.webp",
        "varieties": [
            {"name": "Guntur Sannam (S4)", "duration": "140-150 days", "yield": "3.0-3.5 t/ha dry", "desc": "High pungency, thick red skin, export favorite for dry chilli market."},
            {"name": "Teja / US 341", "duration": "150 days", "yield": "4.0-4.5 t/ha dry", "desc": "Very high capsaicin content, bright red gloss, prolific fruit bearing."},
            {"name": "K 2 / PKM 1", "duration": "140 days", "yield": "2.5 t/ha dry", "desc": "TNAU varieties suited for rainfed black and red loamy soils."}
        ],
        "stages": [
            {"stage": "Pro-tray Nursery", "start_day": 0, "end_day": 30, "focus": "Thrips and mite protection in nursery, damping-off prevention"},
            {"stage": "Vegetative & Branching", "start_day": 31, "end_day": 65, "focus": "Inter-cultivation, pinching terminal buds at 40 DAS to promote secondary shoots"},
            {"stage": "Flowering & Early Fruiting", "start_day": 66, "end_day": 95, "focus": "Planofix (NAA) foliar spray to prevent flower drop; micronutrient spray"},
            {"stage": "Peak Harvesting (Green & Red)", "start_day": 96, "end_day": 150, "focus": "Pick green chillies every 10 days; allow full red ripening for dry spice"}
        ],
        "land_prep": {
            "ploughing": "Deep ploughing with mould board plough followed by 2 passes with cultivator. Form ridges and furrows at 60 cm spacing or raised beds.",
            "soil_conditioning": "Apply 25 t/ha FYM + 2 kg Trichoderma viride + 2 kg Pseudomonas fluorescens per ha.",
            "drainage": "Chilli cannot tolerate wet feet; water stagnation leads to root rot within 24 hours.",
            "levelling": "Thorough levelling with slope towards drainage collector."
        },
        "seeds_sowing": {
            "seed_rate": "250-300 g/ha for F1 hybrids; 1.0 kg/ha for varieties.",
            "seed_treatment": "Treat with Trichoderma viride @ 4 g/kg + Imidacloprid 70 WS @ 5 g/kg.",
            "nursery": "Grow in 98-cell protrays in coco-peat medium under 50% shade net.",
            "transplanting": "Transplant 30-35 day old seedlings at 60 x 45 cm spacing (paired row 90 x 45 cm on drip beds)."
        },
        "fertilizer": {
            "basal": "Basal: 30 kg N, 60 kg P2O5, 30 kg K2O/ha + 25 kg Zinc Sulphate.",
            "top_dress_1": "At 30 DAT: Top dress 30 kg N + 15 kg K2O/ha with shallow earthing up.",
            "top_dress_2": "At 60 DAT (Flowering): Top dress 30 kg N + 30 kg K2O/ha.",
            "top_dress_3": "Foliar spray: Planofix @ 0.25 ml/L at peak flowering reduces flower and fruit drop by 40%."
        },
        "ipm": {
            "pests": [
                {"name": "Chilli Thrips (Scirtothrips dorsalis) & Murda disease", "symptom": "Upward curling of leaf margins ('boat shape'), brittle leaves, silvering on underside.", "control": "Install blue sticky traps @ 25/ha. Spray Spinetoram 11.7 SC @ 0.9 ml/L or Fipronil 5 SC @ 1.5 ml/L."},
                {"name": "Yellow Mites (Polyphagotarsonemus latus)", "symptom": "Downward curling of leaf margins ('inverted boat shape'), petiole elongation.", "control": "Spray Diafenthiuron 50 WP @ 1.2 g/L or Spiromesifen 22.9 SC @ 1.0 ml/L."}
            ],
            "diseases": [
                {"name": "Anthracnose / Fruit Rot / Dieback", "symptom": "Circular sunken lesions on ripe fruits with black concentric rings of acervuli.", "control": "Spray Azoxystrobin 23 SC @ 1 ml/L or Difenoconazole 25 EC @ 0.5 ml/L or Copper Oxychloride @ 2.5 g/L."},
                {"name": "Powdery Mildew (Leveillula taurica)", "symptom": "White powdery patches on lower leaf surface with yellow chlorotic spots on upper surface.", "control": "Spray Wettable Sulphur @ 2.5 g/L or Hexaconazole @ 1 ml/L."}
            ]
        },
        "harvesting": {
            "maturity_signs": "For green chilli: Firm green plump fruits; For red dry chilli: Deep bright red uniform color with 90% dry firm pods.",
            "method": "Pick manually with pedicels intact. Never pull without stalks as it damages calyx and causes fungal entry.",
            "threshing_storage": "Dry red chillies on clean cement drying floor or solar polytunnels until moisture drops to 10%. Avoid moisture contact to prevent aflatoxin contamination."
        }
    }
}

def get_supported_crops():
    """Return list of supported crops for cultivation guides."""
    crops = []
    for key, data in CROP_GUIDE_DATA.items():
        crops.append({
            "key": key,
            "name": data["crop_name"],
            "tamil_name": data.get("tamil_name", ""),
            "duration": data["duration_days"],
            "image": data["image"],
            "varieties_count": len(data.get("varieties", []))
        })
    return crops

def get_cultivation_guide(crop_key, variety=None, state=None, district=None, soil_type=None, season=None, sowing_date_str=None):
    """
    Generate complete step-by-step cultivation guide with timeline calendar based on sowing date.
    """
    crop_key = (crop_key or "rice").lower().strip()
    # Normalize common aliases
    if crop_key in ["paddy", "rice"]:
        crop_key = "rice"
    elif crop_key in ["corn"]:
        crop_key = "maize"
    elif crop_key in ["peanut"]:
        crop_key = "groundnut"
    
    if crop_key not in CROP_GUIDE_DATA:
        crop_key = "rice"
        
    base_data = CROP_GUIDE_DATA[crop_key]
    
    # Parse sowing date
    try:
        if sowing_date_str:
            sowing_date = datetime.strptime(sowing_date_str, "%Y-%m-%d").date()
        else:
            sowing_date = datetime.now().date()
    except Exception:
        sowing_date = datetime.now().date()
        
    # Calculate calendar milestones
    timeline = []
    for stg in base_data.get("stages", []):
        start_dt = sowing_date + timedelta(days=stg["start_day"])
        end_dt = sowing_date + timedelta(days=stg["end_day"])
        timeline.append({
            "stage_name": stg["stage"],
            "start_day": stg["start_day"],
            "end_day": stg["end_day"],
            "calendar_start": start_dt.strftime("%d %b %Y"),
            "calendar_end": end_dt.strftime("%d %b %Y"),
            "focus": stg["focus"],
            "is_current": (start_dt <= datetime.now().date() <= end_dt)
        })
        
    # Build complete response package
    guide = {
        "crop_key": crop_key,
        "crop_name": base_data["crop_name"],
        "tamil_name": base_data.get("tamil_name", ""),
        "duration_days": base_data["duration_days"],
        "image": base_data["image"],
        "location": f"{district or 'Coimbatore'}, {state or 'Tamil Nadu'}",
        "soil_type": soil_type or "Clay Loam / Red Soil",
        "season": season or "Kharif / Samba",
        "sowing_date": sowing_date.strftime("%Y-%m-%d"),
        "expected_harvest_date": (sowing_date + timedelta(days=base_data["duration_days"])).strftime("%d %b %Y"),
        "varieties": base_data.get("varieties", []),
        "selected_variety": variety or base_data["varieties"][0]["name"],
        "timeline": timeline,
        "land_prep": base_data["land_prep"],
        "seeds_sowing": base_data["seeds_sowing"],
        "fertilizer": base_data["fertilizer"],
        "ipm": base_data["ipm"],
        "harvesting": base_data["harvesting"]
    }
    
    return guide

def ask_cultivation_assistant(query, crop_key=None, stage=None, language="en"):
    """Gemini agricultural question-answering for crop cultivation."""
    crop_info = ""
    if crop_key and crop_key.lower() in CROP_GUIDE_DATA:
        cd = CROP_GUIDE_DATA[crop_key.lower()]
        crop_info = f"Crop Context: {cd['crop_name']} (Duration: {cd['duration_days']} days)."
    
    prompt = f"""
You are the Senior Agronomist at SmartFarm 360 AI Agricultural Platform.
{crop_info}
Current Growth Stage: {stage or 'All Stages'}.
User Question: "{query}"

Provide clear, scientifically validated agronomic recommendations based on ICAR and TNAU standards:
1. Direct diagnosis or actionable answer.
2. Recommended organic or bio-control practice.
3. Safe chemical intervention with active ingredient dosage (if necessary).
4. Prevention tips for subsequent crop cycles.
Keep your response professional, practical for an Indian farmer, and structured with concise bullet points.
Reply in the requested language: {language}.
"""
    return ask_gemini(prompt)
