import requests
import time

# Cache to avoid hammering Open-Meteo API
_WEATHER_CACHE = {
    "data": None,
    "timestamp": 0
}

DEFAULT_COORDINATES = {
    "lat": 10.6580,
    "lon": 77.0086,
    "location": "Pollachi, Coimbatore, Tamil Nadu"
}

def get_weather(lat=None, lon=None):
    now = time.time()
    lat = lat or DEFAULT_COORDINATES["lat"]
    lon = lon or DEFAULT_COORDINATES["lon"]

    # Use cache if less than 15 minutes old
    if _WEATHER_CACHE["data"] and (now - _WEATHER_CACHE["timestamp"] < 900):
        return _WEATHER_CACHE["data"]

    try:
        url = (
            f"https://api.open-meteo.com/v1/forecast?"
            f"latitude={lat}&longitude={lon}&current=temperature_2m,relative_humidity_2m,"
            f"precipitation,weather_code,wind_speed_10m&timezone=auto"
        )
        resp = requests.get(url, timeout=4)
        if resp.status_code == 200:
            raw = resp.json().get("current", {})
            temp = raw.get("temperature_2m", 29.5)
            humidity = raw.get("relative_humidity_2m", 68)
            rain = raw.get("precipitation", 0.0)
            wind = raw.get("wind_speed_10m", 12.0)
            code = raw.get("weather_code", 0)

            # Categorize weather
            if code in [0, 1]:
                category = "sunny"
                desc = "Clear and Sunny"
            elif code in [2, 3]:
                category = "cloudy"
                desc = "Partly Cloudy"
            elif code in [51, 53, 55, 61, 63, 65, 80, 81]:
                category = "rainy"
                desc = "Moderate Rain Showers"
            elif code in [95, 96, 99]:
                category = "stormy"
                desc = "Thunderstorm Alert"
            else:
                category = "dry_hot" if temp > 34 else "sunny"
                desc = "Warm and Dry"

            # Farmer tip
            if rain > 1.0:
                tip = "Rain showers expected today. Postpone pesticide sprays and inspect soil drainage."
            elif temp > 33.0 and humidity < 50:
                tip = "Hot and dry conditions. Provide early morning or drip irrigation to avoid crop stress."
            elif humidity > 80:
                tip = "High humidity detected. Watch for fungal leaf spot on vegetables and ensure grain storage ventilation."
            else:
                tip = "Favorable agricultural weather. Good window for farm operations and harvest drying."

            weather_data = {
                "temperature": round(temp, 1),
                "humidity": int(humidity),
                "precipitation_mm": round(rain, 1),
                "wind_speed_kmh": round(wind, 1),
                "weather_code": code,
                "category": category,
                "description": desc,
                "farming_tip": tip,
                "location": DEFAULT_COORDINATES["location"],
                "last_updated": time.strftime("%I:%M %p"),
                "is_live": True
            }
            _WEATHER_CACHE["data"] = weather_data
            _WEATHER_CACHE["timestamp"] = now
            return weather_data
    except Exception as e:
        pass

    # Fallback offline weather
    fallback = {
        "temperature": 30.5,
        "humidity": 64,
        "precipitation_mm": 0.0,
        "wind_speed_kmh": 11.2,
        "weather_code": 1,
        "category": "sunny",
        "description": "Clear and Sunny",
        "farming_tip": "Good dry weather for field operations, pest scouting, and produce sun drying.",
        "location": DEFAULT_COORDINATES["location"],
        "last_updated": time.strftime("%I:%M %p"),
        "is_live": False
    }
    return fallback
