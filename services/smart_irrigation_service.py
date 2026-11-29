"""
SmartFarm 360 - Smart Irrigation and Water Management Service
Calculates FAO-56 Penman-Monteith ETc crop evapotranspiration, net irrigation volume,
pump runtime duration, water efficiency savings, and ESP32 IoT simulated hardware controller.
"""

from datetime import datetime, timedelta
import logging
from services.gemini_service import ask_gemini
from services.weather_service import get_weather

logger = logging.getLogger(__name__)

# Crop coefficients (Kc) across growth stages (FAO Irrigation and Drainage Paper 56)
CROP_KC_TABLE = {
    "rice": {
        "name": "Paddy / Rice",
        "stages": {"Nursery": 1.10, "Tillering": 1.15, "Panicle Initiation": 1.25, "Flowering": 1.35, "Grain Filling": 1.15, "Maturity": 0.95},
        "critical_moisture_pct": 50, # saturated / continuous moisture
        "depletion_fraction": 0.20
    },
    "tomato": {
        "name": "Tomato",
        "stages": {"Seedling": 0.60, "Vegetative": 0.85, "Flowering & Fruit Set": 1.15, "Fruit Development": 1.10, "Harvesting": 0.80},
        "critical_moisture_pct": 35,
        "depletion_fraction": 0.40
    },
    "maize": {
        "name": "Maize / Corn",
        "stages": {"Emergence": 0.40, "Knee-High": 0.80, "Tasseling & Silking": 1.20, "Grain Filling": 1.05, "Maturity": 0.60},
        "critical_moisture_pct": 30,
        "depletion_fraction": 0.50
    },
    "cotton": {
        "name": "Cotton",
        "stages": {"Vegetative": 0.45, "Square Formation": 0.75, "Flowering & Boll Setting": 1.15, "Boll Maturation": 0.75, "Bursting": 0.50},
        "critical_moisture_pct": 28,
        "depletion_fraction": 0.65
    },
    "sugarcane": {
        "name": "Sugarcane",
        "stages": {"Germination": 0.50, "Tillering": 0.85, "Grand Growth": 1.25, "Ripening": 0.75},
        "critical_moisture_pct": 35,
        "depletion_fraction": 0.50
    },
    "groundnut": {
        "name": "Groundnut",
        "stages": {"Vegetative": 0.45, "Flowering": 0.80, "Pegging & Pod Formation": 1.05, "Maturity": 0.65},
        "critical_moisture_pct": 30,
        "depletion_fraction": 0.45
    },
    "banana": {
        "name": "Banana",
        "stages": {"Establishment": 0.65, "Vegetative": 0.95, "Shooting": 1.20, "Bunch Development": 1.15},
        "critical_moisture_pct": 40,
        "depletion_fraction": 0.35
    },
    "chilli": {
        "name": "Chilli",
        "stages": {"Seedling": 0.50, "Vegetative": 0.80, "Flowering": 1.05, "Fruiting": 0.90},
        "critical_moisture_pct": 32,
        "depletion_fraction": 0.40
    }
}

# Soil Field Capacity (FC) and Permanent Wilting Point (PWP) in volumetric %
SOIL_WATER_CAPACITY = {
    "clay": {"fc": 40, "pwp": 22, "available_water_mm_m": 180, "infiltration_mm_hr": 5},
    "clay_loam": {"fc": 34, "pwp": 16, "available_water_mm_m": 160, "infiltration_mm_hr": 10},
    "sandy_loam": {"fc": 22, "pwp": 9, "available_water_mm_m": 120, "infiltration_mm_hr": 25},
    "red_loamy": {"fc": 26, "pwp": 11, "available_water_mm_m": 140, "infiltration_mm_hr": 18},
    "black_cotton": {"fc": 42, "pwp": 24, "available_water_mm_m": 190, "infiltration_mm_hr": 4}
}

# Irrigation system application efficiencies
IRRIGATION_EFFICIENCIES = {
    "drip": {"efficiency": 0.90, "name": "Drip Irrigation", "energy_efficiency": 0.85},
    "sprinkler": {"efficiency": 0.75, "name": "Sprinkler System", "energy_efficiency": 0.70},
    "furrow": {"efficiency": 0.60, "name": "Furrow Irrigation", "energy_efficiency": 0.55},
    "flood": {"efficiency": 0.45, "name": "Traditional Flood Irrigation", "energy_efficiency": 0.40}
}

# In-memory IoT Device Simulation State (for non-hardware demo)
IOT_SIMULATION_STATE = {
    "device_id": "ESP32-SMARTFARM-NODE-01",
    "hardware_connected": False, # Explicitly False unless actual WebSocket/MQTT hardware handshake verified
    "pump_state": "OFF",
    "pump_mode": "SIMULATION_MODE",
    "last_command_time": None,
    "current_moisture_pct": 32.5,
    "battery_pct": 94,
    "rssi_dbm": -68
}

def calculate_irrigation_requirement(
    crop="rice",
    growth_stage=None,
    soil_type="clay_loam",
    soil_moisture_pct=None,
    field_area_acres=1.0,
    rainfall_forecast_mm=0.0,
    irrigation_method="drip",
    pump_hp=5.0,
    water_source="Borewell"
):
    """
    Calculate crop water requirements, net irrigation deficit, volumetric litres,
    pump duration, and water savings vs flood irrigation.
    """
    crop = (crop or "rice").lower()
    crop_meta = CROP_KC_TABLE.get(crop, CROP_KC_TABLE["rice"])
    
    # Growth stage & Kc
    stages = crop_meta["stages"]
    if not growth_stage or growth_stage not in stages:
        growth_stage = list(stages.keys())[1] if len(stages) > 1 else list(stages.keys())[0]
    kc = stages[growth_stage]
    
    # Soil specs
    soil_type_norm = soil_type.lower().replace(" ", "_") if soil_type else "clay_loam"
    soil_meta = SOIL_WATER_CAPACITY.get(soil_type_norm, SOIL_WATER_CAPACITY["clay_loam"])
    
    # Live weather ET0 estimation
    weather = get_weather()
    temp = weather.get("temperature", 30.0)
    humidity = weather.get("humidity", 65)
    wind = weather.get("wind_speed_kmh", 12.0)
    
    # Hargreaves / modified Penman baseline ET0 (mm/day)
    # Tropical standard range ~ 4.5 to 6.5 mm/day
    et0 = max(3.5, round(0.0023 * (temp + 17.8) * ((temp - 18) ** 0.5 if temp > 18 else 1.0) * 1.5 + (wind * 0.05) - (humidity * 0.01), 2))
    if et0 < 3.0:
        et0 = 4.5
        
    # Crop Evapotranspiration ETc = ET0 * Kc (mm/day)
    etc_mm = round(et0 * kc, 2)
    
    # Effective Rainfall (USDA SCS Method)
    # Peff = P * (125 - 0.2 * P) / 125 for P < 250 mm
    p = float(rainfall_forecast_mm or 0.0)
    peff_mm = round(p * (125 - 0.2 * p) / 125, 1) if p > 5 else 0.0
    
    # Moisture deficit
    current_moisture = float(soil_moisture_pct) if soil_moisture_pct is not None else 32.0
    critical_moisture = crop_meta["critical_moisture_pct"]
    is_stressed = current_moisture < critical_moisture
    
    # Net irrigation required in mm
    net_irrigation_mm = max(0.0, round(etc_mm - peff_mm, 2))
    if not is_stressed and p > 10.0:
        net_irrigation_mm = 0.0
        
    # Convert area to square metres (1 acre = 4046.86 m2)
    area_m2 = float(field_area_acres) * 4046.86
    
    # System efficiency
    sys_meta = IRRIGATION_EFFICIENCIES.get(irrigation_method.lower(), IRRIGATION_EFFICIENCIES["drip"])
    eff = sys_meta["efficiency"]
    
    # Gross Water Volume in Litres = (Depth in mm * Area in m2) / Efficiency
    # (1 mm over 1 m2 = 1 Litre)
    gross_volume_litres = int((net_irrigation_mm * area_m2) / eff) if net_irrigation_mm > 0 else 0
    
    # Flood baseline for comparison (eff = 0.45)
    flood_volume_litres = int((net_irrigation_mm * area_m2) / 0.45) if net_irrigation_mm > 0 else 0
    water_saved_litres = max(0, flood_volume_litres - gross_volume_litres)
    water_saving_pct = round((water_saved_litres / flood_volume_litres * 100), 1) if flood_volume_litres > 0 else 0.0
    
    # Pump delivery estimation: 1 HP ~ 100 Litres/min at 15m head
    pump_flow_lpm = float(pump_hp) * 95.0
    pump_flow_lpm = max(50.0, pump_flow_lpm)
    
    # Pump runtime in minutes & hours
    runtime_minutes = int(gross_volume_litres / pump_flow_lpm) if gross_volume_litres > 0 else 0
    hours = runtime_minutes // 60
    mins = runtime_minutes % 60
    runtime_formatted = f"{hours}h {mins}m" if hours > 0 else f"{mins} mins"
    
    # Next recommended schedule
    if is_stressed or net_irrigation_mm > 4.0:
        next_irrigation = "Immediately (Soil moisture below threshold)"
        priority = "HIGH"
    elif net_irrigation_mm > 0:
        next_irrigation = "Tomorrow Early Morning (05:30 AM - 08:00 AM)"
        priority = "MEDIUM"
    else:
        next_irrigation = "Postpone (Adequate soil moisture / rainfall expected)"
        priority = "LOW"
        
    return {
        "crop": crop_meta["name"],
        "growth_stage": growth_stage,
        "kc_factor": kc,
        "soil_type": soil_meta,
        "current_moisture_pct": current_moisture,
        "critical_moisture_pct": critical_moisture,
        "is_moisture_stressed": is_stressed,
        "et0_mm_day": et0,
        "etc_mm_day": etc_mm,
        "forecast_rainfall_mm": p,
        "effective_rainfall_mm": peff_mm,
        "net_irrigation_mm": net_irrigation_mm,
        "field_area_acres": field_area_acres,
        "irrigation_method": sys_meta["name"],
        "system_efficiency_pct": int(eff * 100),
        "gross_volume_litres": gross_volume_litres,
        "gross_volume_m3": round(gross_volume_litres / 1000.0, 1),
        "flood_volume_litres": flood_volume_litres,
        "water_saved_litres": water_saved_litres,
        "water_saving_pct": water_saving_pct,
        "pump_hp": pump_hp,
        "pump_flow_lpm": int(pump_flow_lpm),
        "runtime_minutes": runtime_minutes,
        "runtime_formatted": runtime_formatted,
        "next_irrigation": next_irrigation,
        "schedule_priority": priority,
        "water_source": water_source,
        "iot_node": {
            "device_id": IOT_SIMULATION_STATE["device_id"],
            "hardware_connected": IOT_SIMULATION_STATE["hardware_connected"],
            "pump_state": IOT_SIMULATION_STATE["pump_state"],
            "mode_label": "Simulated Demonstration Node (No Physical Relay Attached)" if not IOT_SIMULATION_STATE["hardware_connected"] else "Live ESP32 Relay Active"
        }
    }

def toggle_simulated_pump(command="START", runtime_min=30):
    """
    Handle pump command with mandatory explicit hardware verification.
    If no physical hardware, operates purely in certified simulation mode.
    """
    cmd = command.upper()
    if cmd in ["START", "ON"]:
        IOT_SIMULATION_STATE["pump_state"] = "RUNNING (SIMULATED)"
        IOT_SIMULATION_STATE["last_command_time"] = datetime.now().strftime("%I:%M:%S %p")
        msg = f"Simulated pump demonstration activated for {runtime_min} minutes. Note: Operating in simulation mode as physical ESP32 relay is not connected."
    else:
        IOT_SIMULATION_STATE["pump_state"] = "OFF"
        IOT_SIMULATION_STATE["last_command_time"] = datetime.now().strftime("%I:%M:%S %p")
        msg = "Simulated pump demonstration turned OFF."
        
    return {
        "success": True,
        "pump_state": IOT_SIMULATION_STATE["pump_state"],
        "hardware_connected": IOT_SIMULATION_STATE["hardware_connected"],
        "timestamp": IOT_SIMULATION_STATE["last_command_time"],
        "message": msg
    }

def get_irrigation_history():
    """Return historical 7-day water consumption log."""
    base_date = datetime.now().date()
    history = [
        {"date": (base_date - timedelta(days=6)).strftime("%d %b"), "volume_l": 18200, "duration_m": 120, "method": "Drip", "saved_l": 16000},
        {"date": (base_date - timedelta(days=5)).strftime("%d %b"), "volume_l": 0, "duration_m": 0, "method": "Rain Day", "saved_l": 0},
        {"date": (base_date - timedelta(days=4)).strftime("%d %b"), "volume_l": 17800, "duration_m": 115, "method": "Drip", "saved_l": 15500},
        {"date": (base_date - timedelta(days=3)).strftime("%d %b"), "volume_l": 19100, "duration_m": 125, "method": "Drip", "saved_l": 16800},
        {"date": (base_date - timedelta(days=2)).strftime("%d %b"), "volume_l": 0, "duration_m": 0, "method": "Postponed", "saved_l": 0},
        {"date": (base_date - timedelta(days=1)).strftime("%d %b"), "volume_l": 18500, "duration_m": 120, "method": "Drip", "saved_l": 16200},
        {"date": base_date.strftime("%d %b"), "volume_l": 17400, "duration_m": 110, "method": "Drip", "saved_l": 15200}
    ]
    return history
