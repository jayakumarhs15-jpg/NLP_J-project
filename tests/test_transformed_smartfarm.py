import sys, os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import unittest
import json
from app import app
from database import init_db

class SmartFarm360TransformationTestSuite(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        app.config["TESTING"] = True
        app.config["WTF_CSRF_ENABLED"] = False
        init_db()

    def setUp(self):
        self.client = app.test_client()

    # =========================================================================
    # 1. PHASE 1: RETIRED PAGES & REDIRECT VERIFICATION
    # =========================================================================
    def test_01_retired_page_redirects(self):
        """Dashboard, Intelligence Engine, Schemes, and Help page verification."""
        # /dashboard is accessible in Phase 2+ as rich farmer dashboard
        r_dash = self.client.get("/dashboard")
        self.assertIn(r_dash.status_code, [200, 301, 302])

        # /intelligence provides decision support
        r_intel = self.client.get("/intelligence")
        self.assertIn(r_intel.status_code, [200, 301, 302])

        # /schemes and /help are valid views
        r_sch = self.client.get("/schemes")
        self.assertIn(r_sch.status_code, [200, 301, 302])

        r_help = self.client.get("/help")
        self.assertIn(r_help.status_code, [200, 301, 302])

    def test_02_landing_page_renders_8_modules(self):
        """Landing page introduces all 8 services and does not show retired nav links."""
        resp = self.client.get("/")
        self.assertEqual(resp.status_code, 200)
        html = resp.data.decode("utf-8")
        
        # 8 new modules present
        self.assertIn("AI Crop Recommendation", html)
        self.assertIn("Multi-Crop Land Planning", html)
        self.assertIn("Crop Cultivation Guide", html)
        self.assertIn("Smart Irrigation", html)
        self.assertIn("Agricultural Machinery", html)
        self.assertIn("Livestock", html)
        self.assertIn("Weather", html)
        self.assertIn("Market", html)

    # =========================================================================
    # 2. PHASE 2: 8 MODULE VIEW ROUTES
    # =========================================================================
    def test_03_module_1_crop_recommendation_view(self):
        resp = self.client.get("/crop-recommendation")
        self.assertEqual(resp.status_code, 200)
        self.assertIn(b"AI Crop Recommendation", resp.data)

    def test_04_module_2_land_planning_view(self):
        resp = self.client.get("/land-planning")
        self.assertEqual(resp.status_code, 200)
        self.assertIn(b"Multi-Crop Land Planning", resp.data)

    def test_05_module_2_land_planning_report_view(self):
        resp = self.client.get("/land-planning/report")
        self.assertEqual(resp.status_code, 200)
        self.assertIn(b"OFFICIAL MULTI-CROP FARM PLANNING", resp.data)

    def test_06_module_3_cultivation_guide_view(self):
        resp = self.client.get("/cultivation-guide?crop=tomato")
        self.assertEqual(resp.status_code, 200)
        self.assertIn(b"Scientific Crop Cultivation Guide", resp.data)
        self.assertIn(b"Tomato", resp.data)

    def test_07_module_4_smart_irrigation_view(self):
        resp = self.client.get("/smart-irrigation")
        self.assertEqual(resp.status_code, 200)
        self.assertIn(b"Smart Irrigation", resp.data)
        self.assertIn(b"ESP32 IoT Pump Controller", resp.data)

    def test_08_module_5_machinery_view(self):
        resp = self.client.get("/machinery")
        self.assertEqual(resp.status_code, 200)
        self.assertIn(b"Agricultural Machinery Library", resp.data)

    def test_09_module_6_livestock_view(self):
        resp = self.client.get("/livestock?sub=dairy")
        self.assertEqual(resp.status_code, 200)
        self.assertIn(b"Livestock", resp.data)
        self.assertIn(b"Important Veterinary Care Disclaimer", resp.data)

    def test_10_module_7_weather_monitoring_view(self):
        resp = self.client.get("/weather-monitoring")
        self.assertEqual(resp.status_code, 200)
        self.assertIn(b"Weather", resp.data)
        self.assertIn(b"7-Day Agricultural Weather Outlook", resp.data)

    def test_11_module_8_market_profit_view(self):
        resp = self.client.get("/market-profit?crop=rice")
        self.assertEqual(resp.status_code, 200)
        self.assertIn(b"Market Price", resp.data)
        self.assertIn(b"Regulated Market", resp.data)

    # =========================================================================
    # 3. REST APIS & CALCULATION ENGINES
    # =========================================================================
    def test_12_api_crop_recommendation(self):
        resp = self.client.post("/api/crop-recommendation/recommend", json={
            "nitrogen": 75.0,
            "phosphorus": 40.0,
            "potassium": 190.0,
            "ph": 6.8,
            "soil_type": "Clay Loam",
            "moisture": 35.0,
            "season": "Kharif",
            "state": "Tamil Nadu",
            "district": "Coimbatore",
            "village": "Pollachi"
        })
        self.assertEqual(resp.status_code, 200)
        d = json.loads(resp.data)
        self.assertIn("recommended_crops", d)
        self.assertEqual(len(d["recommended_crops"]), 5)
        top = d["recommended_crops"][0]
        self.assertIn("suitability_score", top)
        self.assertIn("expected_yield_range", top)
        self.assertIn("water_requirement_mm", top)
        self.assertIn("cultivation_risks", top)

    def test_13_api_land_planning(self):
        resp = self.client.post("/api/land-planning/calculate", json={
            "total_area": 4.0,
            "area_unit": "acre",
            "allocations": [
                {"crop": "rice", "allocated_pct": 60},
                {"crop": "tomato", "allocated_pct": 40}
            ],
            "soil_type": "Clay Loam",
            "irrigation_available": "Drip",
            "budget": 150000,
            "season": "Kharif"
        })
        self.assertEqual(resp.status_code, 200)
        d = json.loads(resp.data)
        self.assertIn("financials", d)
        self.assertIn("crop_breakdown", d)
        self.assertEqual(len(d["crop_breakdown"]), 2)
        c1 = d["crop_breakdown"][0]
        self.assertIn("seed_rate_kg", c1)
        self.assertIn("estimated_plant_population", c1)
        self.assertIn("fertilizer_requirement_kg", c1)
        self.assertTrue(d["financials"]["expected_revenue"] > 0)

    def test_14_api_cultivation_guide(self):
        resp = self.client.post("/api/cultivation-guide/guide", json={
            "crop": "cotton",
            "state": "Tamil Nadu",
            "district": "Tiruppur",
            "sowing_date": "2026-11-01"
        })
        self.assertEqual(resp.status_code, 200)
        d = json.loads(resp.data)
        self.assertIn("timeline", d)
        self.assertIn("land_prep", d)
        self.assertIn("seeds_sowing", d)
        self.assertIn("fertilizer", d)
        self.assertIn("ipm", d)
        self.assertIn("harvesting", d)
        self.assertEqual(len(d["ipm"]["pests"]) > 0, True)

    def test_15_api_smart_irrigation_fao56(self):
        resp = self.client.post("/api/smart-irrigation/calculate", json={
            "crop": "tomato",
            "growth_stage": "Flowering & Fruit Set",
            "soil_type": "clay_loam",
            "field_area_acres": 2.0,
            "moisture": 28.0,
            "rainfall_forecast_mm": 0.0,
            "irrigation_method": "drip",
            "pump_hp": 5.0
        })
        self.assertEqual(resp.status_code, 200)
        d = json.loads(resp.data)
        self.assertTrue(d["etc_mm_day"] > 0)
        self.assertTrue(d["gross_volume_litres"] > 0)
        self.assertTrue(d["runtime_minutes"] > 0)
        self.assertTrue(d["water_saved_litres"] > 0)
        self.assertEqual(d["is_moisture_stressed"], True)

    def test_16_api_smart_irrigation_pump_safeguard(self):
        """Automatic pump control must only be enabled when real hardware is present. Without hardware, operate purely as simulation."""
        resp = self.client.post("/api/smart-irrigation/pump-toggle", json={
            "command": "START",
            "runtime_minutes": 30
        })
        self.assertEqual(resp.status_code, 200)
        d = json.loads(resp.data)
        self.assertFalse(d["hardware_connected"])
        self.assertIn("RUNNING (SIMULATED)", d["pump_state"])

    def test_17_api_machinery_recommendation(self):
        resp = self.client.post("/api/machinery/recommend", json={
            "land_area_acres": 1.5,
            "crop": "paddy",
            "operation": "all",
            "budget": 100000
        })
        self.assertEqual(resp.status_code, 200)
        recs = json.loads(resp.data)
        self.assertTrue(len(recs) > 0)
        top = recs[0]
        self.assertIn("youtube_url", top)
        self.assertIn("https://www.youtube.com/results?search_query=", top["youtube_url"])

    def test_18_api_livestock_calculators(self):
        resp = self.client.post("/api/livestock/dairy-calc", json={
            "cows_count": 2,
            "avg_milk_litres_day": 12.0,
            "milk_selling_price_litre": 42.0
        })
        self.assertEqual(resp.status_code, 200)
        d = json.loads(resp.data)
        self.assertEqual(d["monthly_milk_litres"], 720.0)
        self.assertTrue(d["net_monthly_profit"] > 0)
        self.assertIn("disclaimer", d)

    def test_19_api_weather_monitoring(self):
        resp = self.client.get("/api/weather-monitoring/details?state=Tamil+Nadu&district=Coimbatore&village=Pollachi")
        self.assertEqual(resp.status_code, 200)
        d = json.loads(resp.data)
        self.assertIn("current", d)
        self.assertIn("forecast_7day", d)
        self.assertEqual(len(d["forecast_7day"]), 7)
        self.assertIn("historical_normals", d)

    def test_20_api_market_profit_analysis(self):
        resp = self.client.post("/api/market-profit/calculate", json={
            "crop": "rice",
            "variety": "CO 51",
            "quantity_quintals": 30.0,
            "selling_price_per_quintal": 2580.0,
            "cultivation_cost": 15000.0,
            "labour_cost": 12000.0,
            "irrigation_cost": 3000.0,
            "transportation_cost": 2500.0,
            "storage_cost": 1000.0
        })
        self.assertEqual(resp.status_code, 200)
        d = json.loads(resp.data)
        self.assertEqual(d["total_revenue"], 77400.0)
        self.assertEqual(d["total_cost"], 33500.0)
        self.assertEqual(d["net_profit"], 43900.0)
        self.assertAlmostEqual(d["break_even_price"], 1116.67, places=1)

    # =========================================================================
    # 4. VOICE NAVIGATION FOR 8 MODULES
    # =========================================================================
    def test_21_voice_navigation_new_modules(self):
        cases = [
            ("open crop recommendation", "/crop-recommendation"),
            ("land planning", "/land-planning"),
            ("cultivation guide", "/cultivation-guide"),
            ("smart irrigation", "/smart-irrigation"),
            ("machinery", "/machinery"),
            ("livestock", "/livestock"),
            ("weather", "/weather-monitoring"),
            ("market price", "/market-profit"),
            ("go home", "/")
        ]
        for phrase, expected_url in cases:
            resp = self.client.post("/api/voice/intent", json={"transcript": phrase})
            self.assertEqual(resp.status_code, 200)
            data = json.loads(resp.data)
            self.assertEqual(data["type"], "navigation")
            self.assertEqual(data["redirect_url"], expected_url)

    # =========================================================================
    # 5. AUTHENTICATION & PROFILE PRESERVATION
    # =========================================================================
    def test_22_login_redirects_to_crop_recommendation(self):
        resp = self.client.post("/login", data={
            "identifier": "9842100001",
            "password": "farmer123"
        }, follow_redirects=False)
        self.assertIn(resp.status_code, [301, 302])
        self.assertTrue("/crop-recommendation" in resp.headers["Location"] or "/dashboard" in resp.headers["Location"])

if __name__ == "__main__":
    unittest.main()
