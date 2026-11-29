"""
SmartFarm 360 - Comprehensive Weather and Climate Monitoring Service
Live Open-Meteo integration for agricultural intelligence:
- State, District, and Village geo-location coordinates
- Current live observations
- 7-Day agricultural weather forecast with daily rain sum & precipitation probability
- Extreme weather alerts (heatwave, heavy rainfall, high wind)
- Regional historical climate normals (IMD 30-year climatological norms)
- Actionable agronomic crop advisories
"""

import requests
import time
from datetime import datetime, timedelta
import logging
from services.gemini_service import ask_gemini

logger = logging.getLogger(__name__)

# Agricultural locations database with verified geographic coordinates
AGRI_LOCATIONS = {
    "Tamil Nadu": {
        "Coimbatore": {
            "Pollachi": {"lat": 10.6580, "lon": 77.0086, "zone": "Western Agro-Climatic Zone (TN)"},
            "Thondamuthur": {"lat": 10.9922, "lon": 76.8385, "zone": "Western Agro-Climatic Zone (TN)"},
            "Kinathukadavu": {"lat": 10.8242, "lon": 77.0205, "zone": "Western Agro-Climatic Zone (TN)"},
            "Sulur": {"lat": 11.0267, "lon": 77.1264, "zone": "Western Agro-Climatic Zone (TN)"}
        },
        "Thanjavur": {
            "Kumbakonam": {"lat": 10.9602, "lon": 79.3845, "zone": "Cauvery Delta Zone"},
            "Papanasam": {"lat": 10.9254, "lon": 79.2770, "zone": "Cauvery Delta Zone"},
            "Pattukkottai": {"lat": 10.4287, "lon": 79.3175, "zone": "Cauvery Delta Zone"}
        },
        "Madurai": {
            "Melur": {"lat": 10.0270, "lon": 78.3340, "zone": "Southern Agro-Climatic Zone"},
            "Usilampatti": {"lat": 9.9678, "lon": 77.7956, "zone": "Southern Agro-Climatic Zone"},
            "Vadipatti": {"lat": 10.0768, "lon": 77.9622, "zone": "Southern Agro-Climatic Zone"}
        },
        "Tiruppur": {
            "Udumalaipettai": {"lat": 10.5828, "lon": 77.2486, "zone": "Western Zone"},
            "Dharapuram": {"lat": 10.7303, "lon": 77.5256, "zone": "Western Zone"},
            "Kangeyam": {"lat": 11.0064, "lon": 77.5594, "zone": "Western Zone"}
        },
        "Salem": {
            "Attur": {"lat": 11.5975, "lon": 78.5997, "zone": "North Western Zone"},
            "Mettur": {"lat": 11.7963, "lon": 77.8011, "zone": "North Western Zone"},
            "Omalur": {"lat": 11.7456, "lon": 78.0467, "zone": "North Western Zone"}
        }
    },
    "Karnataka": {
        "Mysuru": {
            "Hunsur": {"lat": 12.3089, "lon": 76.2917, "zone": "Southern Transition Zone"},
            "Nanjangud": {"lat": 12.1189, "lon": 76.6806, "zone": "Southern Dry Zone"}
        },
        "Belagavi": {
            "Gokak": {"lat": 16.1686, "lon": 74.8236, "zone": "Northern Dry Zone"},
            "Bailhongal": {"lat": 15.8167, "lon": 74.8667, "zone": "Northern Transition Zone"}
        }
    },
    "Andhra Pradesh": {
        "Guntur": {
            "Tenali": {"lat": 16.2435, "lon": 80.6402, "zone": "Krishna-Godavari Zone"},
            "Narasaraopet": {"lat": 16.2355, "lon": 80.0487, "zone": "Krishna-Godavari Zone"}
        }
    }
}

# IMD 30-year Climatological Normals for major agro-climatic zones
HISTORICAL_CLIMATE_NORMALS = {
    "Cauvery Delta Zone": {
        "annual_rainfall_mm": 1150,
        "monsoons": "Northeast Monsoon (Oct-Dec) contributes 60% of annual rainfall; Southwest Monsoon (Jun-Sep) contributes 30%.",
        "temp_range": "21°C (Dec/Jan min) to 38.5°C (May max)",
        "seasonal_pattern": "Heavy rainfall during Samba season (Oct-Nov); dry hot summer in Apr-Jun."
    },
    "Western Agro-Climatic Zone (TN)": {
        "annual_rainfall_mm": 730,
        "monsoons": "Bimodal rainfall: Southwest Monsoon (250 mm) and Northeast Monsoon (330 mm).",
        "temp_range": "18.5°C (Jan min) to 35.5°C (Apr max)",
        "seasonal_pattern": "Favorable mild temperatures year round; rain shadow deficit requires efficient drip irrigation."
    },
    "Southern Agro-Climatic Zone": {
        "annual_rainfall_mm": 820,
        "monsoons": "Northeast monsoon dominant (Oct-Dec); intense pre-monsoon summer thunderstorms in May.",
        "temp_range": "22°C (Jan min) to 40°C (May max)",
        "seasonal_pattern": "Semi-arid with high evapotranspiration; tank irrigation and borewells vital."
    },
    "Default": {
        "annual_rainfall_mm": 850,
        "monsoons": "Tropical monsoon regime with peak precipitation between June and November.",
        "temp_range": "20°C to 38°C",
        "seasonal_pattern": "Tropical monsoon climate with distinct dry and wet agricultural cycles."
    }
}

# Cache to avoid hammering Open-Meteo
_WEATHER_DETAILED_CACHE = {}

def get_location_coordinates(state="Tamil Nadu", district="Coimbatore", village="Pollachi"):
    """Resolve coordinates and agro-climatic zone for given location."""
    st = AGRI_LOCATIONS.get(state)
    if st:
        dist = st.get(district)
        if dist:
            vil = dist.get(village)
            if vil:
                return {"lat": vil["lat"], "lon": vil["lon"], "zone": vil["zone"], "found": True}
            # Fallback to first village in district
            first_v = next(iter(dist.values()))
            return {"lat": first_v["lat"], "lon": first_v["lon"], "zone": first_v["zone"], "found": True}
    # Default Pollachi, TN
    return {"lat": 10.6580, "lon": 77.0086, "zone": "Western Agro-Climatic Zone (TN)", "found": False}

def get_full_weather_monitoring(state="Tamil Nadu", district="Coimbatore", village="Pollachi"):
    """
    Fetch live current conditions + 7-day daily forecast from Open-Meteo API.
    Computes agricultural alerts, irrigation advice, and historical context.
    """
    loc_meta = get_location_coordinates(state, district, village)
    lat = loc_meta["lat"]
    lon = loc_meta["lon"]
    zone_name = loc_meta["zone"]
    
    cache_key = f"{lat:.4f}_{lon:.4f}"
    now = time.time()
    if cache_key in _WEATHER_DETAILED_CACHE:
        entry = _WEATHER_DETAILED_CACHE[cache_key]
        if now - entry["timestamp"] < 900: # 15 min cache
            return entry["data"]
            
    try:
        url = (
            f"https://api.open-meteo.com/v1/forecast?"
            f"latitude={lat}&longitude={lon}&"
            f"current=temperature_2m,relative_humidity_2m,apparent_temperature,precipitation,weather_code,wind_speed_10m,wind_direction_10m&"
            f"daily=weather_code,temperature_2m_max,temperature_2m_min,precipitation_sum,precipitation_probability_max,wind_speed_10m_max&"
            f"timezone=auto"
        )
        resp = requests.get(url, timeout=5)
        if resp.status_code == 200:
            raw = resp.json()
            curr = raw.get("current", {})
            daily = raw.get("daily", {})
            
            temp = curr.get("temperature_2m", 30.0)
            feels_like = curr.get("apparent_temperature", temp)
            humidity = curr.get("relative_humidity_2m", 65)
            precip = curr.get("precipitation", 0.0)
            wind_speed = curr.get("wind_speed_10m", 12.0)
            wind_dir = curr.get("wind_direction_10m", 180)
            code = curr.get("weather_code", 0)
            
            # 7-day forecast formatting
            forecast_days = []
            dates = daily.get("time", [])
            max_temps = daily.get("temperature_2m_max", [])
            min_temps = daily.get("temperature_2m_min", [])
            precip_sums = daily.get("precipitation_sum", [])
            precip_probs = daily.get("precipitation_probability_max", [])
            codes = daily.get("weather_code", [])
            
            total_7day_rain = 0.0
            for i in range(min(7, len(dates))):
                dt_obj = datetime.strptime(dates[i], "%Y-%m-%d")
                d_code = codes[i] if i < len(codes) else 0
                r_sum = precip_sums[i] if i < len(precip_sums) else 0.0
                total_7day_rain += r_sum
                
                # Condition label
                if d_code in [0, 1]:
                    cond = "Sunny"
                    icon = "fa-sun text-warning"
                elif d_code in [2, 3]:
                    cond = "Partly Cloudy"
                    icon = "fa-cloud-sun text-secondary"
                elif d_code in [51, 53, 55, 61, 63, 65, 80, 81]:
                    cond = "Showers" if r_sum < 15 else "Heavy Rain"
                    icon = "fa-cloud-rain text-primary"
                elif d_code in [95, 96, 99]:
                    cond = "Thunderstorm"
                    icon = "fa-bolt text-danger"
                else:
                    cond = "Clear"
                    icon = "fa-sun text-warning"
                    
                forecast_days.append({
                    "date": dt_obj.strftime("%a, %d %b"),
                    "day_name": "Today" if i == 0 else dt_obj.strftime("%A"),
                    "max_temp": round(max_temps[i], 1) if i < len(max_temps) else 32.0,
                    "min_temp": round(min_temps[i], 1) if i < len(min_temps) else 22.0,
                    "rain_mm": round(r_sum, 1),
                    "rain_probability": precip_probs[i] if i < len(precip_probs) else 10,
                    "condition": cond,
                    "icon": icon
                })
                
            # Compute agricultural alerts
            alerts = []
            if total_7day_rain > 50.0:
                alerts.append({
                    "severity": "WARNING",
                    "title": "High Rainfall Advisory",
                    "message": f"Expected 7-day cumulative rainfall is {round(total_7day_rain, 1)} mm. Clear farm drainage channels, avoid basal fertilizer application, and check bund stability."
                })
            elif total_7day_rain < 3.0 and temp > 34.0:
                alerts.append({
                    "severity": "ALERT",
                    "title": "Dry Spell & Heat Advisory",
                    "message": f"Extended dry conditions with maximum temperatures around {round(temp, 1)}°C. Schedule drip irrigation early morning to prevent blossom drop."
                })
            if wind_speed > 30.0:
                alerts.append({
                    "severity": "CAUTION",
                    "title": "High Wind Warning",
                    "message": f"Wind gusts up to {round(wind_speed, 1)} km/h. Provide bamboo propping for standing banana bunches and tall sugarcane crops."
                })
            if not alerts:
                alerts.append({
                    "severity": "NORMAL",
                    "title": "Favorable Agricultural Weather",
                    "message": "Weather conditions are optimal for general crop operations, weeding, and pest scouting."
                })
                
            # Historical climate context
            hist_norm = HISTORICAL_CLIMATE_NORMALS.get(zone_name, HISTORICAL_CLIMATE_NORMALS["Default"])
            
            result = {
                "location": {
                    "state": state,
                    "district": district,
                    "village": village,
                    "latitude": lat,
                    "longitude": lon,
                    "agro_climatic_zone": zone_name
                },
                "current": {
                    "temperature": round(temp, 1),
                    "apparent_temperature": round(feels_like, 1),
                    "humidity": int(humidity),
                    "precipitation_mm": round(precip, 1),
                    "wind_speed_kmh": round(wind_speed, 1),
                    "wind_direction_deg": wind_dir,
                    "is_live": True,
                    "last_updated": datetime.now().strftime("%I:%M %p")
                },
                "forecast_7day": forecast_days,
                "total_7day_rainfall_mm": round(total_7day_rain, 1),
                "alerts": alerts,
                "historical_normals": hist_norm
            }
            
            _WEATHER_DETAILED_CACHE[cache_key] = {"data": result, "timestamp": now}
            return result
    except Exception as e:
        logger.error(f"Error fetching live Open-Meteo weather: {e}")
        
    # Valid fallback if network offline
    fallback_hist = HISTORICAL_CLIMATE_NORMALS.get(zone_name, HISTORICAL_CLIMATE_NORMALS["Default"])
    base_dt = datetime.now()
    days = []
    for i in range(7):
        d_obj = base_dt + timedelta(days=i)
        days.append({
            "date": d_obj.strftime("%a, %d %b"),
            "day_name": "Today" if i == 0 else d_obj.strftime("%A"),
            "max_temp": 32.5,
            "min_temp": 22.0,
            "rain_mm": 0.0,
            "rain_probability": 15,
            "condition": "Clear and Sunny",
            "icon": "fa-sun text-warning"
        })
        
    return {
        "location": {"state": state, "district": district, "village": village, "latitude": lat, "longitude": lon, "agro_climatic_zone": zone_name},
        "current": {"temperature": 31.0, "apparent_temperature": 32.5, "humidity": 62, "precipitation_mm": 0.0, "wind_speed_kmh": 11.5, "wind_direction_deg": 190, "is_live": False, "last_updated": datetime.now().strftime("%I:%M %p")},
        "forecast_7day": days,
        "total_7day_rainfall_mm": 0.0,
        "alerts": [{"severity": "NORMAL", "title": "Clear Weather", "message": "Dry conditions favorable for field operations."}],
        "historical_normals": fallback_hist
    }

def ask_weather_advisor(query, weather_context=None, language="en"):
    """Gemini agricultural meteorology advisor."""
    ctx_str = ""
    if weather_context:
        ctx_str = f"Current Weather in {weather_context.get('location', {}).get('district', 'Farm')}: Temp {weather_context.get('current', {}).get('temperature')}°C, Humidity {weather_context.get('current', {}).get('humidity')}%, 7-Day Rainfall Forecast {weather_context.get('total_7day_rainfall_mm')} mm."
        
    prompt = f"""
You are the Chief Agricultural Meteorologist at SmartFarm 360.
{ctx_str}
Farmer Query: "{query}"

Provide practical agronomic advice based on current atmospheric conditions and weather forecasts:
1. Impact on crops (moisture stress, disease vulnerability like fungal leaf spot, or pest emergence).
2. Actionable advice (irrigation timing, spray window, field drainage, or harvesting precautions).
3. Forecast outlook implications for the upcoming 7 days.
Be concise, clear, and farmer-focused.
Respond in language: {language}.
"""
    return ask_gemini(prompt)
