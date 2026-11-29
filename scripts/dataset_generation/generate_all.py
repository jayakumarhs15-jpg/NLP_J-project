import os
import random
import numpy as np
import pandas as pd
from datetime import datetime, timedelta

# Set reproducible random seed
RANDOM_SEED = 42
random.seed(RANDOM_SEED)
np.random.seed(RANDOM_SEED)

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
DATA_DIR = os.path.join(BASE_DIR, 'data', 'synthetic')

CROPS = [
    ('Tomato', ['PKM-1', 'Shivam', 'Vaibhav', 'US-440'], 'Perishable Vegetable'),
    ('Paddy', ['CO-51', 'ADT-43', 'BPT-5204', 'Ponni'], 'Cereal Grain'),
    ('Sugarcane', ['CO-86032', 'CO-0212', 'CO-06022'], 'Cash Crop'),
    ('Cotton', ['MCU-5', 'Surabhi', 'Bunny Bt'], 'Fibre Crop'),
    ('Banana', ['Grand Naine', 'Robusta', 'Nendran', 'Poovan'], 'Perishable Fruit'),
    ('Groundnut', ['TMV-7', 'VRI-2', 'Kadiri-6'], 'Oilseed'),
    ('Maize', ['CO-H(M)-8', 'Pioneer 30V92', 'NK-6240'], 'Cereal'),
    ('Turmeric', ['BSR-2', 'PTS-10', 'Prathibha'], 'Spices'),
    ('Chilli', ['K2', 'PKM-1', 'Demon F1'], 'Spices & Vegetable'),
    ('Brinjal', ['PLR-1', 'CO-2', 'Ujala'], 'Vegetable'),
    ('Onion', ['CO-4', 'Bhima Super', 'Arka Kalyan'], 'Semi-Perishable Vegetable')
]

DISTRICTS = ['Coimbatore', 'Thanjavur', 'Madurai', 'Salem', 'Erode', 'Tiruchirappalli', 'Dindigul', 'Tirunelveli', 'Vellore', 'Theni']

VILLAGES = {
    'Coimbatore': ['Pollachi', 'Sulur', 'Kinathukadavu', 'Anamalai', 'Madukkarai'],
    'Thanjavur': ['Kumbakonam', 'Papanasam', 'Orathanadu', 'Budalur', 'Thiruvaiyaru'],
    'Madurai': ['Melur', 'Vadipatti', 'Usilampatti', 'Tirumangalam', 'Alanganallur'],
    'Salem': ['Attur', 'Omalur', 'Mecheri', 'Sankari', 'Valapady'],
    'Erode': ['Gobichettipalayam', 'Bhavani', 'Perundurai', 'Sathyamangalam', 'Modakkurichi'],
    'Tiruchirappalli': ['Manachanallur', 'Lalgudi', 'Musiri', 'Thuraiyur', 'Srirangam'],
    'Dindigul': ['Oddanchatram', 'Palani', 'Natham', 'Vedasandur', 'Nilakottai'],
    'Tirunelveli': ['Ambasamudram', 'Cheranmahadevi', 'Radhapuram', 'Nanguneri', 'Sankarankovil'],
    'Vellore': ['Katpadi', 'Gudiyattam', 'Anaicut', 'Kaniyambadi', 'Pernambut'],
    'Theni': ['Bodinayakanur', 'Periyakulam', 'Uthamapalayam', 'Chinnamanur', 'Andipatti']
}

def get_random_location():
    dist = random.choice(DISTRICTS)
    vil = random.choice(VILLAGES[dist])
    return dist, vil

# 1. CROP LOSS
def generate_crop_loss(n=3200):
    print(f"Generating Crop Loss Dataset ({n} records)...")
    out_dir = os.path.join(DATA_DIR, 'crop_loss')
    os.makedirs(out_dir, exist_ok=True)
    damage_types = [
        'Early Blight (Alternaria solani)', 'Late Blight (Phytophthora infestans)',
        'Bacterial Leaf Blight (Xanthomonas)', 'Blast Disease (Magnaporthe oryzae)',
        'Yellow Mosaic Virus', 'Fall Armyworm Infestation',
        'Stem Borer Damage', 'Severe Drought Stress',
        'Hailstorm & Physical Damage', 'Aphid & Whitefly Vector Attack'
    ]
    growth_stages = ['Seedling / Nursery', 'Vegetative Stage', 'Flowering Stage', 'Fruiting / Grain Filling', 'Maturity / Pre-Harvest']
    records = []
    base_date = datetime(2025, 1, 1)

    for i in range(1, n + 1):
        crop, varieties, _ = random.choice(CROPS)
        total_area = round(random.uniform(2000, 25000), 1)
        severity_ratio = np.random.beta(2, 5)
        affected_area = round(total_area * severity_ratio, 1)
        damage_percentage = round((affected_area / total_area) * 100, 2)

        if damage_percentage < 15:
            loss_cat = 'Mild Loss (< $120)'
            risk_level = 'Low'
        elif damage_percentage < 35:
            loss_cat = 'Moderate Loss ($120 - $400)'
            risk_level = 'Medium'
        elif damage_percentage < 60:
            loss_cat = 'Severe Loss ($400 - $900)'
            risk_level = 'High'
        else:
            loss_cat = 'Catastrophic Loss (> $900)'
            risk_level = 'Critical'

        records.append({
            'damage_id': f"DAM-2026-{i:05d}",
            'crop_name': crop,
            'crop_variety': random.choice(varieties),
            'crop_growth_stage': random.choice(growth_stages),
            'damage_type': random.choice(damage_types),
            'affected_area_sqm': affected_area,
            'total_farm_area_sqm': total_area,
            'damage_percentage': damage_percentage,
            'observed_symptoms': f"Visible foliar lesions, leaf margins yellowing, necrosis observed under {crop}.",
            'weather_conditions': random.choice(['Humid 85%, 29C', 'Dry warm spell 35C', 'Moderate rain, 27C']),
            'observation_date': (base_date + timedelta(days=random.randint(0, 400))).strftime('%Y-%m-%d'),
            'previous_damage_status': random.choice(['First Occurrence', 'Recurring', 'Under Treatment']),
            'image_reference': f"img_{crop.lower()}_{i:04d}.jpg",
            'evidence_completeness': round(random.uniform(0.70, 0.98), 2),
            'estimated_loss_category': loss_cat,
            'risk_level': risk_level,
            'data_source': 'synthetic'
        })
    df = pd.DataFrame(records)
    df.to_csv(os.path.join(out_dir, 'crop_loss_dataset.csv'), index=False)
    print(f"Saved {len(df)} records to crop_loss")
    return df

# 2. LABOUR
def generate_labour(n=3200):
    print(f"Generating Labour Dataset ({n} records)...")
    out_dir = os.path.join(DATA_DIR, 'labour')
    os.makedirs(out_dir, exist_ok=True)
    skills = ['Paddy Transplanting & Weeding', 'Vegetable Picking & Sorting', 'Sugarcane Cutting', 'Cotton Hand-Picking', 'Foliar Spraying', 'Tractor Ploughing']
    tasks = ['Transplanting', 'Hand Weeding', 'Harvesting & Grading', 'Field Ploughing', 'Spraying']
    records = []
    base_date = datetime(2025, 2, 1)

    for i in range(1, n + 1):
        dist, vil = get_random_location()
        crop, _, _ = random.choice(CROPS)
        req = random.randint(2, 12)
        avail = max(0, req + random.randint(-3, 3))
        records.append({
            'labour_id': f"LAB-2026-{i:05d}",
            'farmer_id': random.randint(100, 999),
            'village': vil,
            'district': dist,
            'worker_skill': random.choice(skills),
            'available_workers': avail,
            'required_workers': req,
            'agricultural_task': random.choice(tasks),
            'crop_name': crop,
            'task_start_date': (base_date + timedelta(days=random.randint(0, 360))).strftime('%Y-%m-%d'),
            'task_deadline': (base_date + timedelta(days=random.randint(361, 370))).strftime('%Y-%m-%d'),
            'working_hours': 8.0,
            'expected_wage': round(random.uniform(400, 650) / 10) * 10,
            'travel_distance_km': round(random.uniform(2.0, 15.0), 1),
            'availability_status': 'Available' if avail >= req else 'Partially Available',
            'allocation_status': 'Allocated' if avail >= req else 'Pending Pooling',
            'data_source': 'synthetic'
        })
    df = pd.DataFrame(records)
    df.to_csv(os.path.join(out_dir, 'labour_dataset.csv'), index=False)
    print(f"Saved {len(df)} records to labour")
    return df

# 3. STORAGE
def generate_storage(n=3200):
    print(f"Generating Storage Dataset ({n} records)...")
    out_dir = os.path.join(DATA_DIR, 'storage')
    os.makedirs(out_dir, exist_ok=True)
    types = ['Ambient Farm Shed', 'Covered Grain Warehouse', 'Zero-Energy Cool Chamber', 'Cold Storage Room']
    records = []
    base_date = datetime(2025, 1, 10)

    for i in range(1, n + 1):
        crop, varieties, cat = random.choice(CROPS)
        stype = random.choice(types)
        temp = round(random.uniform(4.0, 12.0) if stype == 'Cold Storage Room' else random.uniform(24.0, 38.0), 1)
        hum = round(random.uniform(80.0, 95.0) if stype == 'Cold Storage Room' else random.uniform(45.0, 88.0), 1)
        duration = random.randint(1, 40)
        exposure = round(temp * (hum / 100.0) * (duration / 10.0), 2)

        if 'Perishable' in cat:
            max_days = 14 if stype == 'Cold Storage Room' else 5
            remaining = max(0, int(max_days - (duration * (temp / 22.0))))
        else:
            max_days = 150 if stype != 'Ambient Farm Shed' else 80
            remaining = max(0, int(max_days - duration))

        spoil_risk = 'Critical' if remaining <= 1 else 'High' if remaining <= 3 else 'Medium' if remaining <= 7 else 'Low'

        records.append({
            'batch_id': f"STR-2026-{i:05d}",
            'crop_name': crop,
            'crop_variety': random.choice(varieties),
            'harvest_date': (base_date + timedelta(days=random.randint(0, 360))).strftime('%Y-%m-%d'),
            'storage_date': (base_date + timedelta(days=random.randint(0, 360))).strftime('%Y-%m-%d'),
            'quantity_kg': round(random.uniform(200, 6000), 1),
            'storage_type': stype,
            'temperature_c': temp,
            'humidity_percentage': hum,
            'storage_duration_days': duration,
            'environmental_exposure': exposure,
            'observed_quality': 'Fresh' if remaining > 5 else 'Mild Softening' if remaining > 2 else 'Deteriorating',
            'deterioration_level': 'Low' if remaining > 5 else 'Moderate' if remaining > 2 else 'Severe',
            'spoilage_risk': spoil_risk,
            'estimated_remaining_storage_days': remaining,
            'data_source': 'synthetic'
        })
    df = pd.DataFrame(records)
    df.to_csv(os.path.join(out_dir, 'storage_dataset.csv'), index=False)
    print(f"Saved {len(df)} records to storage")
    return df

# 4. INPUTS
def generate_inputs(n=3200):
    print(f"Generating Inputs Dataset ({n} records)...")
    out_dir = os.path.join(DATA_DIR, 'inputs')
    os.makedirs(out_dir, exist_ok=True)
    products = [
        ('Neem Baan 10000 ppm', 'Bio-Pesticide', 'TNAU Organic Centre', 'Azadirachtin 1%', 'Verified'),
        ('Pseudomonas fluorescens 1% WP', 'Bio-Fungicide', 'TNAU Bio-Control Lab', 'Bacteria 1x10^8 CFU', 'Verified'),
        ('Urea (Prilled 46% N)', 'Chemical Fertilizer', 'IFFCO Corp', 'Nitrogen 46%', 'Verified'),
        ('DAP (Di-Ammonium Phosphate)', 'Chemical Fertilizer', 'Coromandel International', '18% N, 46% P2O5', 'Verified'),
        ('Mancozeb 75% WP', 'Chemical Fungicide', 'Indofil Industries', 'Mancozeb 75%', 'Verified'),
        ('Synthetic Unlabeled Crop Tonic', 'Growth Booster', 'Unregistered Local Vendor', 'Unknown Hormonal Mix', 'Unverified')
    ]
    records = []
    base_date = datetime(2025, 1, 1)

    for i in range(1, n + 1):
        name, cat, mfg, active, ver = random.choice(products)
        crop, _, _ = random.choice(CROPS)
        m_date = (base_date + timedelta(days=random.randint(0, 300))).strftime('%Y-%m-%d')
        records.append({
            'input_id': f"INP-2026-{i:05d}",
            'product_name': name,
            'input_category': cat,
            'manufacturer': mfg,
            'product_type': active,
            'batch_number': f"SYN-BN-{random.randint(10000, 99999)}",
            'manufacturing_date': m_date,
            'expiry_date': (datetime.strptime(m_date, '%Y-%m-%d') + timedelta(days=730)).strftime('%Y-%m-%d'),
            'crop_name': crop,
            'crop_growth_stage': random.choice(['Basal', 'Vegetative', 'Flowering', 'Fruiting']),
            'application_date': (datetime.strptime(m_date, '%Y-%m-%d') + timedelta(days=random.randint(20, 180))).strftime('%Y-%m-%d'),
            'application_quantity': round(random.uniform(1.0, 40.0), 2),
            'application_unit': random.choice(['kg/acre', 'litres/acre', 'g/L water', 'ml/L water']),
            'compatibility_status': 'Compatible' if ver == 'Verified' else 'Unverified / Unknown Safety',
            'verification_status': ver,
            'safety_warning': 'Standard safety gloves and mask advised.' if ver == 'Verified' else 'CAUTION: Unverified chemical composition.',
            'data_source': 'synthetic'
        })
    df = pd.DataFrame(records)
    df.to_csv(os.path.join(out_dir, 'inputs_dataset.csv'), index=False)
    print(f"Saved {len(df)} records to inputs")
    return df

# 5. WASTE
def generate_waste(n=3200):
    print(f"Generating Waste Dataset ({n} records)...")
    out_dir = os.path.join(DATA_DIR, 'waste')
    os.makedirs(out_dir, exist_ok=True)
    residues = [
        ('Paddy', 'Paddy Straw', ['Mushroom Cultivation', 'Vermicompost', 'Mulching']),
        ('Sugarcane', 'Bagasse & Trash', ['Briquettes Fuel', 'Biochar', 'Compost']),
        ('Cotton', 'Cotton Stalks', ['Biomass Briquettes', 'Biochar']),
        ('Coconut', 'Coir Pith & Fronds', ['Coir Pith Compost', 'Biochar', 'Moisture Mulch'])
    ]
    records = []

    for i in range(1, n + 1):
        crop, res_type, methods = random.choice(residues)
        dist, vil = get_random_location()
        qty = round(random.uniform(500, 12000), 1)
        proc_cost = round(qty * random.uniform(0.3, 0.6), 1)
        trans_cost = round(qty * random.uniform(0.15, 0.35), 1)
        out_qty = round(qty * random.uniform(0.4, 0.8), 1)
        val = round(out_qty * random.uniform(2.5, 6.0), 1)
        profit = val - (proc_cost + trans_cost)

        records.append({
            'residue_id': f"RES-2026-{i:05d}",
            'crop_name': crop,
            'residue_type': res_type,
            'residue_quantity_kg': qty,
            'moisture_percentage': round(random.uniform(12.0, 35.0), 1),
            'location': f"{vil}, {dist}",
            'utilization_method': random.choice(methods),
            'processing_cost': proc_cost,
            'transportation_cost': trans_cost,
            'estimated_output_quantity': out_qty,
            'estimated_market_value': val,
            'environmental_score': round(random.uniform(7.8, 9.8), 1),
            'profitability_category': 'High Profit' if profit > 8000 else 'Moderate Profit' if profit > 2000 else 'Low Margin',
            'recommended_utilization': f"Convert {res_type} into value-added compost/biochar.",
            'data_source': 'synthetic'
        })
    df = pd.DataFrame(records)
    df.to_csv(os.path.join(out_dir, 'waste_dataset.csv'), index=False)
    print(f"Saved {len(df)} records to waste")
    return df

# 6. EQUIPMENT
def generate_equipment(n=3200):
    print(f"Generating Equipment Dataset ({n} records)...")
    out_dir = os.path.join(DATA_DIR, 'equipment')
    os.makedirs(out_dir, exist_ok=True)
    catalog = [
        ('Tractor (45-55 HP)', ['Mahindra 575 DI', 'Swaraj 744 FE', 'Tafe MF 241']),
        ('Borewell Submersible Pump', ['CRI 5HP', 'Texmo Aqua 7.5HP']),
        ('Power Tiller', ['VST Shakti 130 DI']),
        ('Power Sprayer', ['Aspee HTP Sprayer'])
    ]
    records = []

    for i in range(1, n + 1):
        eq_type, models = random.choice(catalog)
        hours = round(random.uniform(100.0, 3200.0), 1)
        age = round(random.uniform(0.5, 9.0), 1)
        vib = round(random.uniform(1.2, 5.8), 2)
        temp = round(random.uniform(68.0, 98.0), 1)

        if vib > 4.2 or temp > 90.0 or hours > 2200:
            fail_label = 'High Failure Risk'
            prio = 'Immediate Inspection Needed'
            cost = round(random.uniform(3500, 15000), 0)
            status = 'Warning - Immediate Service Required'
        elif vib > 2.8 or temp > 82.0:
            fail_label = 'Moderate Failure Risk'
            prio = 'Schedule Service within 14 Days'
            cost = round(random.uniform(1200, 4500), 0)
            status = 'Attention Needed'
        else:
            fail_label = 'Low Risk'
            prio = 'Routine Maintenance'
            cost = round(random.uniform(500, 1500), 0)
            status = 'Normal'

        records.append({
            'equipment_id': f"EQP-2026-{i:05d}",
            'equipment_type': eq_type,
            'equipment_model': random.choice(models),
            'operating_hours': hours,
            'equipment_age_years': age,
            'maintenance_history': random.choice(['Regular (within 90 days)', 'Delayed (6-12 months)', 'Overdue (> 1 year)']),
            'vibration_level': vib,
            'operating_temperature': temp,
            'engine_condition': status,
            'observed_symptoms': 'Rattling and belt noise' if vib > 3.5 else 'Normal smooth running',
            'fault_category': 'Bearing / Clutch Wear' if vib > 3.5 else 'None',
            'failure_probability_label': fail_label,
            'maintenance_priority': prio,
            'estimated_repair_cost': cost,
            'maintenance_status': status,
            'data_source': 'synthetic'
        })
    df = pd.DataFrame(records)
    df.to_csv(os.path.join(out_dir, 'equipment_dataset.csv'), index=False)
    print(f"Saved {len(df)} records to equipment")
    return df

# 7. LOGISTICS
def generate_logistics(n=3200):
    print(f"Generating Logistics Dataset ({n} records)...")
    out_dir = os.path.join(DATA_DIR, 'logistics')
    os.makedirs(out_dir, exist_ok=True)
    vehicles = [('Tata Ace (Mini Truck)', 1200.0, 18.0), ('Mahindra Bolero Truck', 1700.0, 22.0), ('Eicher 4-Ton Truck', 4200.0, 35.0)]
    mandis = ['Oddanchatram Market', 'Coimbatore MGR Market', 'Madurai Mattuthavani', 'Salem Agro Mandi']
    records = []

    for i in range(1, n + 1):
        crop, _, cat = random.choice(CROPS)
        v_type, cap, rate = random.choice(vehicles)
        dist, vil = get_random_location()
        km = round(random.uniform(15.0, 120.0), 1)
        travel_hrs = round(km / 35.0, 1)

        records.append({
            'transport_id': f"TRN-2026-{i:05d}",
            'farmer_id': random.randint(100, 999),
            'crop_name': crop,
            'produce_quantity_kg': round(random.uniform(200, cap * 0.95), 1),
            'harvest_readiness_time': random.choice(['Ready Now', 'Ready Tomorrow Morning']),
            'collection_location': f"{vil}, {dist}",
            'destination_location': random.choice(mandis),
            'vehicle_type': v_type,
            'vehicle_capacity_kg': cap,
            'travel_distance_km': km,
            'estimated_travel_time': f"{travel_hrs} hrs",
            'produce_perishability': 'High' if 'Perishable' in cat else 'Medium',
            'storage_temperature': 28.5,
            'delivery_deadline': '2026-11-05',
            'transportation_cost': round(km * rate + 250, 0),
            'quality_loss_estimate': round(min(0.12, 0.012 * travel_hrs), 3),
            'allocation_status': 'Cooperative Matched',
            'farmer_priority': 'High Priority (Perishable)' if 'Perishable' in cat else 'Standard',
            'delivery_status': random.choice(['Scheduled', 'In-Transit', 'Delivered']),
            'data_source': 'synthetic'
        })
    df = pd.DataFrame(records)
    df.to_csv(os.path.join(out_dir, 'logistics_dataset.csv'), index=False)
    print(f"Saved {len(df)} records to logistics")
    return df

# 8. WATER QUALITY
def generate_water_quality(n=3200):
    print(f"Generating Water Quality Dataset ({n} records)...")
    out_dir = os.path.join(DATA_DIR, 'water_quality')
    os.makedirs(out_dir, exist_ok=True)
    sources = ['Deep Borewell (> 500 ft)', 'Open Farm Well', 'Canal Water (PAP/Bhavani)', 'Farm Pond']
    records = []

    for i in range(1, n + 1):
        crop, _, _ = random.choice(CROPS)
        ph = round(max(5.5, min(9.3, float(np.random.normal(7.35, 0.45)))), 2)
        ec = round(max(0.3, min(4.5, float(np.random.gamma(2.4, 0.45)))), 2)

        if ph > 8.5 or ec > 2.8:
            cat = 'Severe Restriction (Alkaline/Saline Hazard)'
            risk = 'High Risk - Osmotic stress and leaf burn'
        elif (ph > 8.0 and ec > 1.8) or ec > 2.0:
            cat = 'Moderate Restriction'
            risk = 'Moderate Risk - Apply Gypsum and flush root zone'
        else:
            cat = 'Safe for Irrigation'
            risk = 'Low Risk - Optimal for Field Crops'

        records.append({
            'water_reading_id': f"WTR-2026-{i:05d}",
            'farm_id': random.randint(100, 999),
            'water_source': random.choice(sources),
            'crop_name': crop,
            'crop_growth_stage': random.choice(['Seedling', 'Vegetative', 'Flowering', 'Fruiting']),
            'water_ph': ph,
            'electrical_conductivity': ec,
            'temperature_c': round(random.uniform(22.0, 31.0), 1),
            'turbidity': round(random.uniform(1.5, 20.0), 1),
            'total_dissolved_solids': round(ec * 640.0, 1),
            'sodium_level': round(random.uniform(15.0, 95.0), 1),
            'observation_date': '2026-11-01',
            'historical_variation': 'Stable',
            'water_quality_category': cat,
            'crop_specific_risk': risk,
            'laboratory_verification_status': 'Periodic Testing Advised' if 'Restriction' in cat else 'Field Test Safe',
            'data_source': 'synthetic'
        })
    df = pd.DataFrame(records)
    df.to_csv(os.path.join(out_dir, 'water_quality_dataset.csv'), index=False)
    print(f"Saved {len(df)} records to water_quality")
    return df

def generate_all():
    print("=" * 60)
    print("SMARTFARM 360 - SYNTHETIC DATASET GENERATION (ENGLISH v2)")
    print("Generating 3,200 records for each of the 8 core modules...")
    print("=" * 60)
    d1 = generate_crop_loss(3200)
    d2 = generate_labour(3200)
    d3 = generate_storage(3200)
    d4 = generate_inputs(3200)
    d5 = generate_waste(3200)
    d6 = generate_equipment(3200)
    d7 = generate_logistics(3200)
    d8 = generate_water_quality(3200)
    total = len(d1) + len(d2) + len(d3) + len(d4) + len(d5) + len(d6) + len(d7) + len(d8)
    print(f"SUCCESS: Generated {total} total records across 8 modules.")

if __name__ == '__main__':
    generate_all()
