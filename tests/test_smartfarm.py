import sys, os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import unittest
import json
from app import app
from database import init_db

class SmartFarm360TestSuite(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        app.config["TESTING"] = True
        app.config["WTF_CSRF_ENABLED"] = False
        init_db()

    def setUp(self):
        self.client = app.test_client()

    # 1. CORE VIEWS & NAVIGATION
    def test_01_landing_page(self):
        resp = self.client.get("/")
        self.assertEqual(resp.status_code, 200)
        self.assertIn(b"SmartFarm 360", resp.data)
        self.assertIn(b"Explore 8 Services", resp.data)

    def test_02_dashboard(self):
        resp = self.client.get("/dashboard")
        self.assertEqual(resp.status_code, 200)
        self.assertIn(b"Farmer Dashboard", resp.data)
        self.assertIn(b"What Agricultural Service Do You Need Today?", resp.data)

    # 2. AUTHENTICATION
    def test_03_login(self):
        resp = self.client.post("/login", data={
            "identifier": "9842100001",
            "password": "farmer123"
        }, follow_redirects=True)
        self.assertEqual(resp.status_code, 200)
        self.assertIn(b"Farmer Dashboard", resp.data)

    # 3. WEATHER SERVICE API
    def test_04_weather_api(self):
        resp = self.client.get("/api/weather")
        self.assertEqual(resp.status_code, 200)
        data = json.loads(resp.data)
        self.assertIn("temperature", data)
        self.assertIn("humidity", data)
        self.assertIn("farming_tip", data)

    # 4. VOICE INTENT NAVIGATION & Q&A
    def test_05_voice_navigation_intent(self):
        # Spoken "open storage" -> navigates to /services/storage
        resp = self.client.post("/api/voice/intent", json={"transcript": "open storage"})
        self.assertEqual(resp.status_code, 200)
        data = json.loads(resp.data)
        self.assertEqual(data["type"], "navigation")
        self.assertEqual(data["redirect_url"], "/services/storage")

    def test_06_voice_question_intent(self):
        # Spoken "my tomato plants are wilting, what should I do" -> returns spoken advice
        resp = self.client.post("/api/voice/intent", json={"transcript": "my tomato plants are wilting, what should I do"})
        self.assertEqual(resp.status_code, 200)
        data = json.loads(resp.data)
        self.assertEqual(data["type"], "speech_answer")
        self.assertIn("wilt", data["speech_text"].lower())

    # 5. CHATBOT API
    def test_07_chatbot_advisory(self):
        resp = self.client.post("/api/chat", json={"message": "What is the safe humidity for onion storage?"})
        self.assertEqual(resp.status_code, 200)
        data = json.loads(resp.data)
        self.assertIn("reply", data)
        self.assertIn("storage", data["reply"].lower())

    # 6. CENTRALIZED INTELLIGENCE ENGINE
    def test_08_intelligence_engine(self):
        resp = self.client.get("/api/intelligence")
        self.assertEqual(resp.status_code, 200)
        data = json.loads(resp.data)
        self.assertEqual(data["status"], "success")
        self.assertIn("ranked_actions", data)
        self.assertGreaterEqual(len(data["ranked_actions"]), 1)

    # 7. SERVICE 1: CROP LOSS (CRUD + ML)
    def test_09_crop_loss_service(self):
        # Create & Analyze
        payload = {
            "crop_name": "Tomato",
            "crop_growth_stage": "Vegetative",
            "affected_area_sqm": 450,
            "total_farm_area_sqm": 4000,
            "damage_type": "Pest Infestation",
            "has_image": True,
            "has_gps": True,
            "has_wide_shot": False
        }
        resp = self.client.post("/api/crop-loss", json=payload)
        self.assertEqual(resp.status_code, 200)
        data = json.loads(resp.data)
        self.assertEqual(data["status"], "success")
        self.assertIn("risk_level", data["analysis"])
        rec_id = data["record_id"]

        # View List
        list_resp = self.client.get("/api/crop-loss")
        self.assertEqual(list_resp.status_code, 200)

        # Delete
        del_resp = self.client.delete(f"/api/crop-loss/{rec_id}")
        self.assertEqual(del_resp.status_code, 200)

    # 8. SERVICE 2: LABOUR (Matching algorithm)
    def test_10_labour_service(self):
        payload = {
            "agricultural_task": "Harvesting",
            "crop_name": "Tomato",
            "required_workers": 3,
            "expected_wage": 450,
            "task_deadline": "2026-11-06"
        }
        resp = self.client.post("/api/labour", json=payload)
        self.assertEqual(resp.status_code, 200)
        data = json.loads(resp.data)
        self.assertEqual(data["status"], "success")
        req_id = data["request_id"]

        del_resp = self.client.delete(f"/api/labour/{req_id}")
        self.assertEqual(del_resp.status_code, 200)

    # 9. SERVICE 3: STORAGE (Exposure & days)
    def test_11_storage_service(self):
        payload = {
            "crop_name": "Tomato",
            "quantity_kg": 500,
            "storage_type": "Dry Warehouse",
            "temperature_c": 29.0,
            "humidity_percentage": 82.0,
            "storage_duration_days": 5
        }
        resp = self.client.post("/api/storage", json=payload)
        self.assertEqual(resp.status_code, 200)
        data = json.loads(resp.data)
        self.assertEqual(data["status"], "success")
        batch_id = data["batch_id"]

        del_resp = self.client.delete(f"/api/storage/{batch_id}")
        self.assertEqual(del_resp.status_code, 200)

    # 10. SERVICE 4: INPUTS (Authenticity & Conflict)
    def test_12_inputs_service(self):
        payload = {
            "product_name": "Copper Oxychloride",
            "batch_number": "COC-99",
            "expiry_date": "2027-10-01",
            "tank_mix_with": "Lime Sulphur",
            "quantity": 2.0,
            "unit": "Liters"
        }
        resp = self.client.post("/api/inputs", json=payload)
        self.assertEqual(resp.status_code, 200)
        data = json.loads(resp.data)
        self.assertEqual(data["status"], "success")
        # Should detect chemical incompatibility conflict
        self.assertEqual(data["verification"]["verification_status"], "Warning")
        app_id = data["app_id"]

        del_resp = self.client.delete(f"/api/inputs/{app_id}")
        self.assertEqual(del_resp.status_code, 200)

    # 11. SERVICE 5: WASTE (Multi-objective)
    def test_13_waste_service(self):
        payload = {
            "crop_name": "Paddy",
            "residue_type": "Paddy Straw",
            "residue_quantity_kg": 3000,
            "moisture_percentage": 22.0
        }
        resp = self.client.post("/api/waste", json=payload)
        self.assertEqual(resp.status_code, 200)
        data = json.loads(resp.data)
        self.assertEqual(data["status"], "success")
        res_id = data["residue_id"]

        del_resp = self.client.delete(f"/api/waste/{res_id}")
        self.assertEqual(del_resp.status_code, 200)

    # 12. SERVICE 6: EQUIPMENT (Isolation Forest & breakdown risk)
    def test_14_equipment_service(self):
        payload = {
            "equipment_type": "Tractor",
            "operating_hours": 950,
            "equipment_age_years": 4.0,
            "maintenance_history": "Regular",
            "vibration_level": 3.1,
            "operating_temperature": 86.5
        }
        resp = self.client.post("/api/equipment", json=payload)
        self.assertEqual(resp.status_code, 200)
        data = json.loads(resp.data)
        self.assertEqual(data["status"], "success")
        eq_id = data["equipment_id"]

        del_resp = self.client.delete(f"/api/equipment/{eq_id}")
        self.assertEqual(del_resp.status_code, 200)

    # 13. SERVICE 7: LOGISTICS (Cooperative allocation vs baseline)
    def test_15_logistics_service(self):
        payload = {
            "crop_name": "Tomato",
            "produce_quantity_kg": 600,
            "produce_perishability": "High",
            "collection_location": "Pollachi Central",
            "destination_location": "Coimbatore Uzhavar Sandhai"
        }
        resp = self.client.post("/api/logistics", json=payload)
        self.assertEqual(resp.status_code, 200)
        data = json.loads(resp.data)
        self.assertEqual(data["status"], "success")
        self.assertIn("savings_percentage", data["allocation"])
        t_id = data["transport_id"]

        del_resp = self.client.delete(f"/api/logistics/{t_id}")
        self.assertEqual(del_resp.status_code, 200)

    # 14. SERVICE 8: WATER QUALITY (pH, EC, salinity)
    def test_16_water_quality_service(self):
        payload = {
            "water_source": "Borewell",
            "crop_name": "Tomato",
            "water_ph": 7.3,
            "electrical_conductivity": 1.5,
            "total_dissolved_solids": 720,
            "sodium_level": 80
        }
        resp = self.client.post("/api/water", json=payload)
        self.assertEqual(resp.status_code, 200)
        data = json.loads(resp.data)
        self.assertEqual(data["status"], "success")
        reading_id = data["reading_id"]

        del_resp = self.client.delete(f"/api/water/{reading_id}")
        self.assertEqual(del_resp.status_code, 200)

    # 15. NOTIFICATIONS
    def test_17_notifications_api(self):
        resp = self.client.get("/api/notifications")
        self.assertEqual(resp.status_code, 200)
        data = json.loads(resp.data)
        self.assertIsInstance(data, list)

if __name__ == "__main__":
    unittest.main()
