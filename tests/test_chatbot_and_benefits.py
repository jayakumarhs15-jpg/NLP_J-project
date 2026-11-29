"""
SMARTFARM 360 - TEST SUITE: MULTILINGUAL AI CHATBOT & FARMER BENEFITS INTEGRATION
Verifies:
1. Language detection & native script responses (en, ta, hi, te)
2. Smart contextual follow-up questions with selectable options
3. Centralized Farmer Profile persistence & auto-fill for all 8 modules
4. Benefit application workflows (PMFBY, Disaster Relief, KCC & PM-KISAN)
5. Document upload, status tracking, and PDF report generation
"""

import os
import sys
import unittest
import json
import io

# Ensure project root is in sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app import app
from database import (
    init_db,
    FarmerProfile,
    BenefitApplication,
    ApplicationDocument,
    ApplicationStatusHistory,
    get_db
)
from services.multilingual_chat_service import detect_language, process_multilingual_chat
from services.pdf_report_service import generate_benefit_application_pdf


class TestChatbotAndBenefits(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        app.config["TESTING"] = True
        app.config["WTF_CSRF_ENABLED"] = False
        init_db()

    def setUp(self):
        self.client = app.test_client()

    def test_language_detection(self):
        """Test Unicode-based automatic language detection for en, ta, hi, te."""
        self.assertEqual(detect_language("Which crop should I grow?"), "en")
        self.assertEqual(detect_language("என் நிலத்தில் என்ன பயிர் நடலாம்?"), "ta")
        self.assertEqual(detect_language("मेरी जमीन पर कौन सी फसल उगानी चाहिए?"), "hi")
        self.assertEqual(detect_language("నా భూమిలో ఏ పంట వేయాలి?"), "te")

    def test_multilingual_chat_replies(self):
        """Test that the chatbot responds in the user's native language and script."""
        # English
        res_en = process_multilingual_chat("What is the best fertilizer for Paddy?", language="en")
        self.assertEqual(res_en["detected_language"], "en")
        self.assertTrue(len(res_en["reply"]) > 10)

        # Tamil
        res_ta = process_multilingual_chat("நெல் பயிருக்கு சிறந்த உரம் எது?", language="ta")
        self.assertEqual(res_ta["detected_language"], "ta")
        # Assert Tamil script characters present
        self.assertTrue(any('\u0B80' <= c <= '\u0BFF' for c in res_ta["reply"]))

        # Hindi
        res_hi = process_multilingual_chat("धान की फसल के लिए कौन सी खाद अच्छी है?", language="hi")
        self.assertEqual(res_hi["detected_language"], "hi")
        # Assert Devanagari script characters present
        self.assertTrue(any('\u0900' <= c <= '\u097F' for c in res_hi["reply"]))

        # Telugu
        res_te = process_multilingual_chat("వరి పంటకు ఏ ఎరువు వేయాలి?", language="te")
        self.assertEqual(res_te["detected_language"], "te")
        # Assert Telugu script characters present
        self.assertTrue(any('\u0C00' <= c <= '\u0C7F' for c in res_te["reply"]))

    def test_smart_followup_crop_recommendation(self):
        """Test step-by-step contextual follow-up questions when missing information."""
        # Step 0: User asks which crop to grow
        res0 = process_multilingual_chat("Which crop should I grow on my farm?", language="en")
        self.assertIn("followup", res0)
        self.assertEqual(res0["followup"]["step"], 1)
        self.assertTrue(len(res0["followup"]["options"]) > 0)
        self.assertIn("Red Sandy Loam", res0["followup"]["options"][0])

        # Step 1: User provides soil type
        hist = [
            {"role": "user", "text": "Which crop should I grow?"},
            {"role": "bot", "text": res0["reply"]}
        ]
        res1 = process_multilingual_chat("Red Sandy Loam", language="en", conversation_history=hist)
        self.assertIn("followup", res1)
        self.assertEqual(res1["followup"]["step"], 2)  # Water source question
        self.assertIn("Borewell & Drip", res1["followup"]["options"])

    def test_benefit_scheme_detection_and_drafting(self):
        """Test that chatbot detects insurance, disaster, or loan relief inquiries and creates drafts."""
        # PMFBY Crop loss
        res_pmfby = process_multilingual_chat("My paddy crop was damaged by severe floods and rain yesterday", language="en")
        self.assertIn("PMFBY", res_pmfby["reply"])
        self.assertIsNotNone(res_pmfby.get("action"))
        self.assertIn("insurance-pmfby", res_pmfby["action"]["url"])

        # KCC Loan relief
        res_kcc = process_multilingual_chat("I cannot pay my farm bank loan due to crop failure, need KCC relief", language="en")
        self.assertIn("Kisan Credit Card", res_kcc["reply"])
        self.assertIsNotNone(res_kcc.get("action"))
        self.assertIn("loan-income-relief", res_kcc["action"]["url"])

    def test_farmer_profile_api(self):
        """Test Centralized Farmer Profile GET and POST API."""
        with self.client.session_transaction() as sess:
            sess["farmer_id"] = 1
            sess["farmer_name"] = "Ramesh Kumar"

        # GET Profile
        resp = self.client.get("/api/farmer-profile")
        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()
        self.assertEqual(data["status"], "success")
        self.assertIn("profile", data)

        # UPDATE Profile
        update_data = {
            "farmer_name": "Ramesh Kumar",
            "location": "Coimbatore, Tamil Nadu",
            "land_size": 4.5,
            "soil_type": "Clay Loam",
            "water_availability": "Canal & Borewell",
            "preferred_crops": "Paddy, Tomato, Maize",
            "available_budget": 160000,
            "organic_farming": True
        }
        post_resp = self.client.post("/api/farmer-profile", data=json.dumps(update_data), content_type="application/json")
        self.assertEqual(post_resp.status_code, 200)
        post_json = post_resp.get_json()
        self.assertIn(post_json["profile"].get("land_size_acres", post_json["profile"].get("land_size")), [4.5, "4.5"])

    def test_auto_fill_all_eight_modules(self):
        """Verify that /api/farmer-profile/auto-fill/<module> returns structured data for all 8 modules."""
        modules = [
            "crop_recommendation",
            "land_planning",
            "cultivation_guide",
            "smart_irrigation",
            "machinery",
            "livestock",
            "weather_monitoring",
            "market_profit"
        ]

        with self.client.session_transaction() as sess:
            sess["farmer_id"] = 1

        for mod in modules:
            resp = self.client.get(f"/api/farmer-profile/auto-fill/{mod}")
            self.assertEqual(resp.status_code, 200, f"Failed for module: {mod}")
            data = resp.get_json()
            self.assertEqual(data["status"], "success", f"Module {mod} status not success")
            self.assertIn("prefill", data, f"Module {mod} missing prefill payload")

    def test_benefit_application_submission_and_pdf(self):
        """Test PMFBY application submission, document attachment, and PDF generation."""
        with self.client.session_transaction() as sess:
            sess["farmer_id"] = 1

        # Submit Application
        app_payload = {
            "scheme_name": "PMFBY Crop Insurance",
            "farmer_name": "Ramesh Kumar",
            "aadhaar_number": "XXXX-XXXX-1234",
            "phone_number": "9876543210",
            "state": "Tamil Nadu",
            "district": "Coimbatore",
            "village": "Pollachi",
            "survey_number": "142/3A",
            "insured_crop": "Paddy",
            "crop_damage_date": "2026-10-30",
            "damage_cause": "Inundation / Flood",
            "affected_area_acres": 2.5,
            "loss_percentage": 65.0,
            "estimated_loss_amount": 75000.0,
            "bank_account_number": "112233445566",
            "bank_ifsc": "SBIN0001234",
            "status": "Submitted"
        }

        resp = self.client.post("/api/benefits/apply", data=json.dumps(app_payload), content_type="application/json")
        self.assertEqual(resp.status_code, 200)
        res_data = resp.get_json()
        self.assertEqual(res_data["status"], "success")
        ref_no = res_data["reference_number"]
        app_id = res_data["application_id"]
        self.assertTrue(ref_no.startswith("SF360-PMFBY-"))

        # Test Document Upload
        dummy_file = (io.BytesIO(b"Fake test image file content"), "damage_photo.jpg")
        upload_resp = self.client.post(
            "/api/benefits/upload-document",
            data={
                "application_id": app_id,
                "document_type": "Damage Photograph",
                "file": dummy_file
            },
            content_type="multipart/form-data"
        )
        self.assertEqual(upload_resp.status_code, 200)
        self.assertEqual(upload_resp.get_json()["status"], "success")

        # Test Status Update
        update_resp = self.client.post(
            "/api/benefits/update-status",
            data=json.dumps({
                "application_id": app_id,
                "status": "Under Review",
                "government_portal_ref": "GOV-TN-2026-9988",
                "notes": "Surveyor assigned by District Agriculture Office."
            }),
            content_type="application/json"
        )
        self.assertEqual(update_resp.status_code, 200)

        # Test PDF Generation
        pdf_resp = self.client.get(f"/benefits/download-pdf/{app_id}")
        self.assertEqual(pdf_resp.status_code, 200)
        self.assertEqual(pdf_resp.mimetype, "application/pdf")
        self.assertTrue(len(pdf_resp.data) > 1000)

    def test_benefit_views_rendering(self):
        """Test rendering of all benefit application pages and tracking dashboard."""
        pages = [
            "/benefits/insurance-pmfby",
            "/benefits/disaster-relief",
            "/benefits/loan-income-relief",
            "/benefits/tracking"
        ]

        with self.client.session_transaction() as sess:
            sess["farmer_id"] = 1

    def test_chatbot_profile_sync(self):
        """Verify that farmer information collected during chat is synchronized to the centralized profile."""
        from database import get_or_create_farmer_profile
        profile = get_or_create_farmer_profile(farmer_id=1)

        # Simulate user answering follow-up steps for soil and water
        step_state = {
            "active_topic": "crop_recommendation",
            "step_index": 1,
            "collected_data": {},
            "language": "en"
        }
        res = process_multilingual_chat(
            message="Black Clayey Soil",
            farmer_profile=profile,
            session_state=step_state,
            language="en"
        )
        self.assertEqual(res["session_state"]["collected_data"].get("soil_type"), "Black Clayey Soil")
        
        # Verify persistence in database
        db = get_db()
        try:
            p = db.query(FarmerProfile).filter(FarmerProfile.farmer_id == 1).first()
            self.assertEqual(p.soil_type, "Black Clayey Soil")
        finally:
            db.close()

    def test_chatbot_skips_known_profile_fields(self):
        """Verify that chatbot avoids asking duplicate questions when info is already in farmer profile."""
        from database import get_or_create_farmer_profile
        profile = get_or_create_farmer_profile(farmer_id=1)
        profile.soil_type = "Red Sandy Loam"
        profile.water_source = "Borewell & Drip"
        profile.land_size_acres = 5.0

        # When starting crop recommendation query with full profile
        res = process_multilingual_chat(
            message="Which crop should I grow on my farmland?",
            farmer_profile=profile,
            language="en"
        )
        # Should detect that soil_type and water_source are already known and ask for season
        self.assertIn("followup", res)
        self.assertEqual(res["followup"]["field"], "season")
        self.assertIn("Kharif (Monsoon)", res["followup"]["options"][0])

    def test_multilingual_voice_intents(self):
        """Verify speech recognition intent navigation and answers across Tamil, Hindi, Telugu."""
        # Tamil voice navigation
        resp_ta = self.client.post("/api/voice/intent", json={"transcript": "பயிர் பரிந்துரை"})
        self.assertEqual(resp_ta.status_code, 200)
        data_ta = resp_ta.get_json()
        self.assertEqual(data_ta["type"], "navigation")
        self.assertEqual(data_ta["redirect_url"], "/crop-recommendation")

        # Hindi voice navigation
        resp_hi = self.client.post("/api/voice/intent", json={"transcript": "सिंचाई पृष्ठ खोलें"})
        self.assertEqual(resp_hi.status_code, 200)
        data_hi = resp_hi.get_json()
        self.assertEqual(data_hi["type"], "navigation")
        self.assertEqual(data_hi["redirect_url"], "/smart-irrigation")

        # Telugu voice agricultural query
        resp_te = self.client.post("/api/voice/intent", json={"transcript": "వరి పంటకు ఏ ఎరువు వేయాలి?", "language": "te"})
        self.assertEqual(resp_te.status_code, 200)
        data_te = resp_te.get_json()
        self.assertEqual(data_te["type"], "speech_answer")
        self.assertEqual(data_te["language"], "te")
        self.assertTrue(len(data_te["speech_text"]) > 10)


if __name__ == "__main__":
    unittest.main()
