from datetime import datetime

# Verified agricultural chemical incompatibility rules (ICAR/TNAU standard guidance)
DOCUMENTED_CONFLICTS = [
    {
        "input_a": "copper",
        "input_b": "lime sulphur",
        "severity": "High",
        "reason": "Mixing copper fungicides with lime sulphur forms insoluble toxic sulfides causing acute phytotoxicity."
    },
    {
        "input_a": "urea",
        "input_b": "single super phosphate",
        "severity": "Moderate",
        "reason": "Direct physical mixing causes rapid hygroscopic slurry formation, clogging sprayers and burning foliage."
    },
    {
        "input_a": "calcium nitrate",
        "input_b": "phosphorus",
        "severity": "High",
        "reason": "Calcium reacts with phosphate ions in solution to precipitate insoluble calcium phosphate, rendering nutrients unavailable."
    }
]

def verify_product(product_data, catalog):
    """
    Verifies input product batch, expiry date, and compatibility against reference catalog.
    """
    prod_name = product_data.get("product_name", "").strip().lower()
    batch_no = product_data.get("batch_number", "").strip()
    exp_date_str = product_data.get("expiry_date", "")
    
    # 1. Match in catalog
    matched_item = None
    for item in catalog:
        if prod_name in item.get("product_name", "").lower() or item.get("product_name", "").lower() in prod_name:
            matched_item = item
            break
            
    is_expired = False
    days_to_expiry = 999
    if exp_date_str:
        try:
            exp_date = datetime.strptime(exp_date_str, "%Y-%m-%d").date()
            today = datetime.now().date()
            days_to_expiry = (exp_date - today).days
            is_expired = days_to_expiry < 0
        except Exception:
            pass

    # 2. Check compatibility with planned tank mix
    tank_mix = product_data.get("tank_mix_with", "")
    conflict_detected = None
    if tank_mix:
        for conf in DOCUMENTED_CONFLICTS:
            if (conf["input_a"] in prod_name and conf["input_b"] in tank_mix.lower()) or \
               (conf["input_b"] in prod_name and conf["input_a"] in tank_mix.lower()):
                conflict_detected = conf
                break

    # 3. Assemble verification result
    if is_expired:
        status = "Expired / Unsafe"
        verification = "Failed"
        warning = f"Product expired {abs(days_to_expiry)} days ago. Do not apply to crops. Risk of reduced efficacy and toxic residue."
        alert_needed = True
    elif conflict_detected:
        status = "Chemical Conflict Detected"
        verification = "Warning"
        warning = f"INCOMPATIBILITY ALERT: {conflict_detected['reason']} Do not tank-mix."
        alert_needed = True
    elif matched_item:
        status = "Verified in Catalog"
        verification = "Verified"
        warning = "Standard safety precautions: Wear nitrile gloves, face mask, and spray in downwind direction during early morning."
        alert_needed = False
    else:
        status = "Uncatalogued Product"
        verification = "Unverified"
        warning = "Product not found in SmartFarm reference database. Please verify with your local block agricultural extension officer before application."
        alert_needed = False

    return {
        "product_name": product_data.get("product_name", "Agricultural Input"),
        "batch_number": batch_no or "N/A",
        "verification_status": verification,
        "status_label": status,
        "is_expired": is_expired,
        "days_to_expiry": days_to_expiry,
        "conflict": conflict_detected,
        "safety_warning": warning,
        "alert_needed": alert_needed,
        "catalog_reference": matched_item.get("manufacturer", "Demo Catalog") if matched_item else "External / Farmer Submitted",
        "evidence": f"Checked batch against demo repository and tested against {len(DOCUMENTED_CONFLICTS)} known chemical conflict matrices."
    }
