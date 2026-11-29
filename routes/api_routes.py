from flask import Blueprint, request, jsonify, session
from datetime import datetime
from database import (
    get_db, Farmer, Farm, CropDamageRecord, Labourer, LabourRequest,
    StorageBatch, InputProduct, InputApplication, AgriculturalResidue,
    Equipment, MaintenanceRecord, Vehicle, TransportationRequest,
    WaterQualityReading, Notification, VoiceInteraction, ChatConversation,
    CropRecommendation, LandPlan, CultivationSchedule, IrrigationLog,
    MachineryInquiry, LivestockRecord, ProfitCalculation,
    FarmerProfile, BenefitApplication, ApplicationDocument,
    ApplicationStatusHistory, get_or_create_farmer_profile
)
from services.weather_service import get_weather
from services.gemini_service import ask_agricultural_assistant
from services.multilingual_chat_service import process_multilingual_chat, detect_language, LANG_CODES
from services.intelligence_engine import evaluate_integrated_intelligence
from services.crop_loss_service import analyze_crop_damage
from services.labour_service import match_labour_requests
from services.storage_service import assess_storage_batch
from services.input_service import verify_product
from services.waste_service import evaluate_waste_valorization
from services.equipment_service import inspect_equipment
from services.logistics_service import allocate_logistics
from services.water_service import assess_water_quality

# 8 New Comprehensive Agricultural Services
from services.crop_recommendation_service import recommend_crops, explain_recommendations_gemini
from services.land_planning_service import calculate_multi_crop_plan, explain_land_plan_gemini
from services.cultivation_guide_service import get_cultivation_guide, ask_cultivation_assistant, get_supported_crops
from services.smart_irrigation_service import calculate_irrigation_requirement, toggle_simulated_pump, get_irrigation_history
from services.machinery_service import get_all_machinery, recommend_machinery, get_machinery_categories
from services.livestock_service import LIVESTOCK_MODULES, calculate_dairy_income, calculate_goat_income, ask_livestock_expert
from services.weather_monitoring_service import get_full_weather_monitoring, ask_weather_advisor
from services.market_profit_service import get_market_prices, calculate_farm_profit, ask_market_analyst

api_bp = Blueprint("api", __name__, url_prefix="/api")

def get_req_data():
    return request.get_json(silent=True) or request.form.to_dict() or {}

# ==============================================================================
# WEATHER & INTELLIGENCE ENGINE
# ==============================================================================
@api_bp.route("/weather", methods=["GET"])
def weather_endpoint():
    lat = request.args.get("lat", type=float)
    lon = request.args.get("lon", type=float)
    return jsonify(get_weather(lat, lon))

@api_bp.route("/intelligence", methods=["GET"])
def intelligence_endpoint():
    farmer_id = session.get("farmer_id", 1)
    db = get_db()
    try:
        res = evaluate_integrated_intelligence(farmer_id, db)
        return jsonify(res)
    finally:
        db.close()

# ==============================================================================
# VOICE ASSISTANT & CHATBOT
# ==============================================================================
VOICE_INTENTS = {
    # 8 Main Agricultural Intelligence Modules
    "crop recommendation": "/crop-recommendation",
    "recommend crop": "/crop-recommendation",
    "suitable crop": "/crop-recommendation",
    "soil test": "/crop-recommendation",
    
    "land planning": "/land-planning",
    "multi crop": "/land-planning",
    "farm planning": "/land-planning",
    "land division": "/land-planning",
    
    "cultivation guide": "/cultivation-guide",
    "crop guide": "/cultivation-guide",
    "how to grow": "/cultivation-guide",
    "farming guide": "/cultivation-guide",
    
    "irrigation": "/smart-irrigation",
    "smart irrigation": "/smart-irrigation",
    "water management": "/smart-irrigation",
    "water pump": "/smart-irrigation",
    "moisture": "/smart-irrigation",
    
    "machinery": "/machinery",
    "tractor": "/machinery",
    "rotavator": "/machinery",
    "harvester": "/machinery",
    "equipment": "/machinery",
    
    "livestock": "/livestock",
    "dairy": "/livestock",
    "cattle": "/livestock",
    "cow": "/livestock",
    "goat": "/livestock",
    "poultry": "/livestock",
    "chicken": "/livestock",
    "fish farming": "/livestock",
    "beekeeping": "/livestock",
    
    "weather": "/weather-monitoring",
    "forecast": "/weather-monitoring",
    "rainfall": "/weather-monitoring",
    "climate": "/weather-monitoring",
    
    "market price": "/market-profit",
    "mandi price": "/market-profit",
    "profit": "/market-profit",
    "crop price": "/market-profit",
    
    # 8 Core Operational Services
    "open crop loss": "/services/crop-loss",
    "crop loss": "/services/crop-loss",
    "open labour": "/services/labour",
    "labour": "/services/labour",
    "open storage": "/services/storage",
    "storage": "/services/storage",
    "open inputs": "/services/inputs",
    "open input": "/services/inputs",
    "inputs": "/services/inputs",
    "input": "/services/inputs",
    "open waste": "/services/waste",
    "waste": "/services/waste",
    "open equipment": "/services/equipment",
    "open logistics": "/services/logistics",
    "logistics": "/services/logistics",
    "open water quality": "/services/water-quality",
    "water quality": "/services/water-quality",
    "open water": "/services/water-quality",
    "water": "/services/water-quality",
    "open dashboard": "/dashboard",
    "dashboard": "/dashboard",

    # Common navigation
    "go home": "/",
    "home": "/",
    "show alerts": "/notifications",
    "read my alerts": "READ_ALERTS",
    "my alerts": "READ_ALERTS",

    # Multilingual Voice Navigation Keywords
    # Tamil
    "பயிர்": "/crop-recommendation",
    "நிலம்": "/land-planning",
    "சாகுபடி": "/cultivation-guide",
    "பாசனம்": "/smart-irrigation",
    "இயந்திரம்": "/machinery",
    "கால்நடை": "/livestock",
    "வானிலை": "/weather-monitoring",
    "சந்தை": "/market-profit",
    "காப்பீடு": "/benefits/insurance-pmfby",
    "சேமிப்பு": "/services/storage",
    "இழப்பீடு": "/services/crop-loss",

    # Hindi
    "फसल": "/crop-recommendation",
    "भूमि": "/land-planning",
    "खेती": "/cultivation-guide",
    "सिंचाई": "/smart-irrigation",
    "मशीनरी": "/machinery",
    "पशुपालन": "/livestock",
    "मौसम": "/weather-monitoring",
    "मंडी": "/market-profit",
    "बाजार": "/market-profit",
    "बीमा": "/benefits/insurance-pmfby",
    "भंडारण": "/services/storage",
    "नुकसान": "/services/crop-loss",

    # Telugu
    "పంట": "/crop-recommendation",
    "భూమి": "/land-planning",
    "సాగు": "/cultivation-guide",
    "నీటిపారుదల": "/smart-irrigation",
    "యంత్రాలు": "/machinery",
    "పశువులు": "/livestock",
    "వాతావరణం": "/weather-monitoring",
    "మార్కెట్": "/market-profit",
    "బీమా": "/benefits/insurance-pmfby",
    "నిల్వ": "/services/storage",
    "నష్టం": "/services/crop-loss"
}

@api_bp.route("/voice/intent", methods=["POST"])
def voice_intent():
    data = get_req_data()
    transcript = data.get("transcript", "").strip().lower()
    
    if not transcript:
        return jsonify({"status": "error", "message": "No spoken transcript provided."}), 400

    req_lang = data.get("language")
    detected_lang = detect_language(transcript, fallback_lang=req_lang or "en")
    active_lang = req_lang if req_lang in ["en", "ta", "hi", "te"] else detected_lang

    # 1. Match voice navigation command (only if not an inquiry/question)
    is_question = any(q in transcript for q in ["?", "what", "which", "how", "why", "when", "எது", "எப்படி", "என்ன", "உரம்", "மருந்து", "என்ன செய்ய", "क्या", "कैसे", "कौन", "खाद", "दवा", "ఏ", "ఎలా", "ఎందుకు", "ఎరువు", "మందు"])
    matched_route = None
    if not is_question:
        for intent_phrase, route in VOICE_INTENTS.items():
            if intent_phrase in transcript:
                matched_route = route
                break

    if matched_route == "READ_ALERTS":
        db = get_db()
        try:
            farmer_id = session.get("farmer_id", 1)
            alerts = db.query(Notification).filter(Notification.farmer_id == farmer_id, Notification.is_read == False).limit(3).all()
            if alerts:
                speech_text = "Here are your urgent alerts: " + " Next alert: ".join([a.message for a in alerts])
            else:
                speech_text = "You have no unread agricultural alerts. All farm modules are operating normally."
            return jsonify({
                "type": "speak",
                "speech_text": speech_text,
                "transcript": transcript,
                "language": active_lang
            })
        finally:
            db.close()

    if matched_route:
        friendly_target = matched_route.replace("/services/", "").replace("-", " ").title()
        nav_messages = {
            "en": f"Navigating to {friendly_target}.",
            "ta": f"{friendly_target} பக்கத்திற்கு செல்கிறது.",
            "hi": f"{friendly_target} पृष्ठ पर जा रहे हैं।",
            "te": f"{friendly_target} పేజీకి వెళ్తున్నారు."
        }
        speech_text = nav_messages.get(active_lang, nav_messages["en"])
        return jsonify({
            "type": "navigation",
            "redirect_url": matched_route,
            "speech_text": speech_text,
            "transcript": transcript,
            "language": active_lang
        })

    # 2. Treat as agricultural question
    context = {
        "name": session.get("farmer_name", "Farmer"),
        "village": session.get("village", "Pollachi"),
        "district": session.get("district", "Coimbatore")
    }

    # If non-English or script detected, use multilingual chat pipeline
    if active_lang != "en" or any(ord(c) > 127 for c in transcript):
        farmer_id = session.get("farmer_id", 1)
        profile = get_or_create_farmer_profile(farmer_id)
        chat_resp = process_multilingual_chat(
            message=transcript,
            farmer_profile=profile,
            requested_lang=active_lang
        )
        speech_text = chat_resp.get("reply", "")
        source = chat_resp.get("source", "SmartFarm AI")
    else:
        ai_resp = ask_agricultural_assistant(transcript, context)
        speech_text = ai_resp.get("reply", "")
        source = ai_resp.get("source", "Google Gemini AI")
    
    # Log voice interaction
    db = get_db()
    try:
        v_log = VoiceInteraction(
            farmer_id=session.get("farmer_id", 1),
            transcribed_text=transcript,
            detected_intent="agricultural_query",
            synthesized_response=speech_text,
            data_source="real"
        )
        db.add(v_log)
        db.commit()
    except Exception:
        db.rollback()
    finally:
        db.close()

    return jsonify({
        "type": "speech_answer",
        "speech_text": speech_text,
        "transcript": transcript,
        "language": active_lang,
        "source": source
    })

@api_bp.route("/chat", methods=["POST"])
def chat_endpoint():
    data = get_req_data()
    msg = data.get("message", "").strip()
    if not msg:
        return jsonify({"status": "error", "message": "Message cannot be empty."}), 400

    requested_lang = data.get("language") # 'en', 'ta', 'hi', 'te' or auto
    farmer_id = session.get("farmer_id", 1)
    profile = get_or_create_farmer_profile(farmer_id)

    # Multi-turn state stored in session
    chat_state = session.get("chat_state", {})
    if data.get("reset_state"):
        chat_state = {}

    resp = process_multilingual_chat(
        message=msg,
        farmer_profile=profile,
        session_state=chat_state,
        requested_lang=requested_lang,
        conversation_history=data.get("conversation_history")
    )

    # Persist updated conversation state
    session["chat_state"] = resp.get("session_state", {})
    session["preferred_language"] = resp.get("language", "en")

    # Save to chat_conversations table for persistent audit
    db = get_db()
    try:
        chat_msg = ChatConversation(
            farmer_id=farmer_id,
            session_id=session.get("session_id", "web-session"),
            sender="user",
            message_text=msg
        )
        db.add(chat_msg)
        bot_msg = ChatConversation(
            farmer_id=farmer_id,
            session_id=session.get("session_id", "web-session"),
            sender="bot",
            message_text=resp.get("reply", "")
        )
        db.add(bot_msg)
        db.commit()
    except Exception as e:
        db.rollback()
    finally:
        db.close()

    return jsonify(resp)

@api_bp.route("/chat/detect-language", methods=["POST"])
def detect_lang_endpoint():
    data = get_req_data()
    text = data.get("text", "")
    code = detect_language(text)
    info = LANG_CODES.get(code, LANG_CODES["en"])
    return jsonify({
        "status": "success",
        "language": code,
        "name": info["name"],
        "native": info["native"],
        "locale": info["locale"]
    })

# ==============================================================================
# CENTRALIZED FARMER PROFILE & MODULE AUTO-FILL APIS
# ==============================================================================
@api_bp.route("/farmer-profile", methods=["GET", "POST"])
def farmer_profile_api():
    farmer_id = session.get("farmer_id", 1)
    db = get_db()
    try:
        profile = db.query(FarmerProfile).filter(FarmerProfile.farmer_id == farmer_id).first()
        if not profile:
            profile = get_or_create_farmer_profile(farmer_id)

        if request.method == "POST":
            data = get_req_data()
            if "farmer_name" in data and "full_name" not in data:
                data["full_name"] = data["farmer_name"]
            if "land_size" in data and "land_size_acres" not in data:
                data["land_size_acres"] = data["land_size"]
            if "water_availability" in data and "water_source" not in data:
                data["water_source"] = data["water_availability"]

            for field in [
                "full_name", "phone", "email", "state", "district", "village",
                "land_size_acres", "ownership_type", "soil_type", "soil_condition",
                "soil_ph", "soil_n", "soil_p", "soil_k", "water_source",
                "irrigation_facilities", "previous_crops", "preferred_crops",
                "farming_experience_years", "available_budget", "available_machinery",
                "livestock_details", "farming_preferences"
            ]:
                if field in data and data[field] is not None:
                    val = data[field]
                    if field in ["land_size_acres", "soil_ph", "soil_n", "soil_p", "soil_k", "available_budget"]:
                        try:
                            val = float(val)
                        except (ValueError, TypeError):
                            pass
                    elif field == "farming_experience_years":
                        try:
                            val = int(val)
                        except (ValueError, TypeError):
                            pass
                    setattr(profile, field, val)

            profile.updated_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            db.add(profile)
            db.commit()

            # Keep core Farmer record synchronized
            farmer = db.query(Farmer).filter(Farmer.farmer_id == farmer_id).first()
            if farmer:
                farmer.name = profile.full_name
                farmer.phone = profile.phone
                farmer.village = profile.village
                farmer.district = profile.district
                farmer.state = profile.state
                farmer.farm_area_acres = profile.land_size_acres
                farmer.soil_type = profile.soil_type
                farmer.main_crops = profile.preferred_crops
                farmer.irrigation_source = profile.water_source
                db.add(farmer)
                db.commit()

            return jsonify({"status": "success", "message": "Farmer profile updated successfully.", "profile": profile.to_dict()})

        return jsonify({"status": "success", "profile": profile.to_dict()})
    finally:
        db.close()

@api_bp.route("/farmer-profile/auto-fill/<module_name>", methods=["GET"])
def module_auto_fill_api(module_name):
    """
    Returns verified centralized farmer profile fields structured specifically
    for automatically pre-populating each of the 8 modules without redundant entry.
    """
    farmer_id = session.get("farmer_id", 1)
    profile = get_or_create_farmer_profile(farmer_id)
    p = profile.to_dict()

    auto_fill_data = {}
    mod_clean = (module_name or "").replace("-", "_").lower()
    
    if mod_clean == "crop_recommendation":
        auto_fill_data = {
            "state": p.get("state", "Tamil Nadu"),
            "district": p.get("district", "Coimbatore"),
            "village": p.get("village", "Pollachi North"),
            "soil_type": p.get("soil_type", "Red Sandy Loam"),
            "soil_n": p.get("soil_n", 240.0),
            "soil_p": p.get("soil_p", 22.0),
            "soil_k": p.get("soil_k", 180.0),
            "soil_ph": p.get("soil_ph", 6.8),
            "nitrogen": p.get("soil_n", 240.0),
            "phosphorus": p.get("soil_p", 22.0),
            "potassium": p.get("soil_k", 180.0),
            "ph_level": p.get("soil_ph", 6.8),
            "soil_moisture": 35.0,
            "temperature_c": 28.5,
            "humidity": 65.0,
            "rainfall_mm": 18.0,
            "season": "kharif",
            "farmer_name": p.get("full_name")
        }
    elif mod_clean == "land_planning":
        crops = [c.strip() for c in p.get("preferred_crops", "Tomato, Paddy").split(",") if c.strip()]
        auto_fill_data = {
            "total_area": p.get("land_size_acres", 4.5),
            "total_acres": p.get("land_size_acres", 4.5),
            "budget": p.get("available_budget", 75000.0),
            "soil_type": p.get("soil_type", "Red Sandy Loam"),
            "water_availability": p.get("water_source", "Borewell & Canal Drip"),
            "preferred_crops": crops,
            "season": "kharif",
            "farmer_name": p.get("full_name")
        }
    elif mod_clean == "cultivation_guide":
        crops = [c.strip() for c in p.get("preferred_crops", "Tomato, Paddy").split(",") if c.strip()]
        auto_fill_data = {
            "crop": crops[0].lower() if crops else "tomato",
            "crop_name": crops[0] if crops else "Tomato",
            "variety": "hybrid",
            "farmer_name": p.get("full_name")
        }
    elif mod_clean == "smart_irrigation":
        crops = [c.strip() for c in p.get("preferred_crops", "Tomato, Paddy").split(",") if c.strip()]
        auto_fill_data = {
            "crop": crops[0].lower() if crops else "rice",
            "crop_name": crops[0] if crops else "Tomato",
            "field_area_acres": p.get("land_size_acres", 4.5),
            "farm_area": p.get("land_size_acres", 4.5),
            "soil_type": p.get("soil_type", "Red Sandy Loam"),
            "water_source": p.get("water_source", "Borewell & Canal Drip"),
            "irrigation_type": p.get("irrigation_facilities", "Drip Irrigation"),
            "farmer_name": p.get("full_name")
        }
    elif mod_clean == "machinery":
        crops = [c.strip() for c in p.get("preferred_crops", "Tomato, Paddy").split(",") if c.strip()]
        auto_fill_data = {
            "crop": crops[0] if crops else "Tomato",
            "crop_name": crops[0] if crops else "Tomato",
            "land_area_acres": p.get("land_size_acres", 4.5),
            "farm_area": p.get("land_size_acres", 4.5),
            "soil_type": p.get("soil_type", "Red Sandy Loam"),
            "budget": p.get("available_budget", 75000.0),
            "farmer_name": p.get("full_name")
        }
    elif mod_clean == "livestock":
        auto_fill_data = {
            "livestock_details": p.get("livestock_details", "2 Dairy Cows, 10 Country Chickens"),
            "cattle_count": 2,
            "goat_count": 10,
            "preferred_sub": "dairy" if "cow" in p.get("livestock_details", "").lower() or "buffalo" in p.get("livestock_details", "").lower() else "poultry",
            "farmer_name": p.get("full_name")
        }
    elif mod_clean == "weather_monitoring":
        auto_fill_data = {
            "state": p.get("state", "Tamil Nadu"),
            "district": p.get("district", "Coimbatore"),
            "village": p.get("village", "Pollachi North"),
            "farmer_name": p.get("full_name")
        }
    elif mod_clean == "market_profit":
        crops = [c.strip() for c in p.get("preferred_crops", "Tomato, Paddy").split(",") if c.strip()]
        auto_fill_data = {
            "crop": crops[0].lower() if crops else "rice",
            "crop_name": crops[0] if crops else "Tomato",
            "expected_quantity": round(float(p.get("land_size_acres", 4.5)) * 12.0, 1),
            "quantity_quintals": round(float(p.get("land_size_acres", 4.5)) * 12.0, 1),
            "market_target": "Pollachi Regulated Market",
            "farmer_name": p.get("full_name")
        }
    else:
        auto_fill_data = p

    return jsonify({
        "status": "success",
        "module": module_name,
        "auto_fill_data": auto_fill_data,
        "prefill": auto_fill_data,
        "farmer_name": p.get("full_name")
    })

# ==============================================================================
# 8 CORE SERVICES REST APIS
# ==============================================================================

# 1. CROP LOSS
@api_bp.route("/crop-loss", methods=["GET", "POST"])
def crop_loss_api():
    db = get_db()
    farmer_id = session.get("farmer_id", 1)
    try:
        if request.method == "POST":
            data = get_req_data()
            analysis = analyze_crop_damage(data)
            
            rec = CropDamageRecord(
                farmer_id=farmer_id,
                farm_id=1,
                crop_name=analysis["crop_name"],
                crop_growth_stage=analysis["crop_growth_stage"],
                damage_type=analysis["damage_type"],
                affected_area_sqm=analysis["affected_area_sqm"],
                total_farm_area_sqm=analysis["total_farm_area_sqm"],
                damage_percentage=analysis["damage_percentage"],
                risk_level=analysis["risk_level"],
                action_advice=analysis["action_advice"],
                data_source="real"
            )
            db.add(rec)
            
            if analysis["alert_needed"]:
                notif = Notification(
                    farmer_id=farmer_id,
                    module_name="crop_loss",
                    severity="high",
                    title=f"Severe Damage Warning on {analysis['crop_name']}",
                    message=f"{analysis['damage_percentage']}% area affected by {analysis['damage_type']}. Quarantine plot section.",
                    data_source="real"
                )
                db.add(notif)
                
            db.commit()
            return jsonify({"status": "success", "analysis": analysis, "record_id": rec.record_id})

        records = db.query(CropDamageRecord).filter(CropDamageRecord.farmer_id == farmer_id).order_by(CropDamageRecord.created_at.desc()).all()
        return jsonify([r.to_dict() for r in records])
    except Exception as e:
        db.rollback()
        return jsonify({"status": "error", "message": str(e)}), 500
    finally:
        db.close()

@api_bp.route("/crop-loss/<int:rec_id>", methods=["DELETE"])
def delete_crop_loss(rec_id):
    db = get_db()
    try:
        rec = db.query(CropDamageRecord).filter(CropDamageRecord.record_id == rec_id).first()
        if rec:
            db.delete(rec)
            db.commit()
            return jsonify({"status": "success", "message": "Record deleted"})
        return jsonify({"status": "error", "message": "Record not found"}), 404
    finally:
        db.close()

# 2. LABOUR
@api_bp.route("/labour", methods=["GET", "POST"])
def labour_api():
    db = get_db()
    farmer_id = session.get("farmer_id", 1)
    try:
        if request.method == "POST":
            data = get_req_data()
            workers = [w.to_dict() for w in db.query(Labourer).all()]
            match_res = match_labour_requests(data, workers)
            
            req = LabourRequest(
                farmer_id=farmer_id,
                agricultural_task=data.get("agricultural_task", "Harvesting"),
                crop_name=data.get("crop_name", "Tomato"),
                required_workers=int(data.get("required_workers", 4)),
                task_deadline=data.get("task_deadline", "2026-11-05"),
                max_daily_wage=float(data.get("expected_wage", 450)),
                allocation_status=match_res["status"],
                data_source="real"
            )
            db.add(req)
            db.commit()
            return jsonify({"status": "success", "matching": match_res, "request_id": req.request_id})

        reqs = db.query(LabourRequest).filter(LabourRequest.farmer_id == farmer_id).all()
        workers = db.query(Labourer).limit(15).all()
        return jsonify({
            "requests": [r.to_dict() for r in reqs],
            "workers": [w.to_dict() for w in workers]
        })
    finally:
        db.close()

@api_bp.route("/labour/<int:req_id>", methods=["DELETE"])
def delete_labour_request(req_id):
    db = get_db()
    try:
        r = db.query(LabourRequest).filter(LabourRequest.request_id == req_id).first()
        if r:
            db.delete(r)
            db.commit()
            return jsonify({"status": "success"})
        return jsonify({"status": "error"}), 404
    finally:
        db.close()

# 3. STORAGE
@api_bp.route("/storage", methods=["GET", "POST"])
def storage_api():
    db = get_db()
    farmer_id = session.get("farmer_id", 1)
    try:
        if request.method == "POST":
            data = get_req_data()
            assessment = assess_storage_batch(data)
            
            batch = StorageBatch(
                farmer_id=farmer_id,
                crop_name=assessment["crop_name"],
                quantity_kg=assessment["quantity_kg"],
                storage_type=data.get("storage_type", "Dry Warehouse"),
                temperature_c=assessment["temperature_c"],
                humidity_percentage=assessment["humidity_percentage"],
                storage_duration_days=assessment["duration_days"],
                spoilage_risk=assessment["spoilage_risk"],
                estimated_remaining_days=assessment["estimated_remaining_days"],
                data_source="real"
            )
            db.add(batch)
            
            if assessment["alert_triggered"]:
                notif = Notification(
                    farmer_id=farmer_id,
                    module_name="storage",
                    severity="high" if assessment["spoilage_risk"] == "Critical" else "medium",
                    title=f"Storage Warning for {assessment['crop_name']}",
                    message=assessment["advice"],
                    data_source="real"
                )
                db.add(notif)
                
            db.commit()
            return jsonify({"status": "success", "assessment": assessment, "batch_id": batch.batch_id})

        batches = db.query(StorageBatch).filter(StorageBatch.farmer_id == farmer_id).all()
        return jsonify([b.to_dict() for b in batches])
    finally:
        db.close()

@api_bp.route("/storage/<int:batch_id>", methods=["DELETE"])
def delete_storage_batch(batch_id):
    db = get_db()
    try:
        b = db.query(StorageBatch).filter(StorageBatch.batch_id == batch_id).first()
        if b:
            db.delete(b)
            db.commit()
            return jsonify({"status": "success"})
        return jsonify({"status": "error"}), 404
    finally:
        db.close()

# 4. INPUTS
@api_bp.route("/inputs", methods=["GET", "POST"])
def inputs_api():
    db = get_db()
    farmer_id = session.get("farmer_id", 1)
    try:
        if request.method == "POST":
            data = get_req_data()
            catalog = [p.to_dict() for p in db.query(InputProduct).all()]
            verification = verify_product(data, catalog)
            
            app = InputApplication(
                farmer_id=farmer_id,
                product_name=verification["product_name"],
                batch_number=verification["batch_number"],
                crop_name=data.get("crop_name", "Tomato"),
                application_date=data.get("application_date", datetime.now().strftime("%Y-%m-%d")),
                quantity=float(data.get("quantity", 2.0)),
                unit=data.get("unit", "Liters"),
                verification_status=verification["verification_status"],
                safety_notes=verification["safety_warning"],
                data_source="real"
            )
            db.add(app)
            
            if verification["alert_needed"]:
                notif = Notification(
                    farmer_id=farmer_id,
                    module_name="inputs",
                    severity="high",
                    title="Input Chemical Warning",
                    message=verification["safety_warning"],
                    data_source="real"
                )
                db.add(notif)
                
            db.commit()
            return jsonify({"status": "success", "verification": verification, "app_id": app.application_id})

        apps = db.query(InputApplication).filter(InputApplication.farmer_id == farmer_id).all()
        prods = db.query(InputProduct).limit(10).all()
        return jsonify({
            "applications": [a.to_dict() for a in apps],
            "catalog": [p.to_dict() for p in prods]
        })
    finally:
        db.close()

@api_bp.route("/inputs/<int:app_id>", methods=["DELETE"])
def delete_input_app(app_id):
    db = get_db()
    try:
        a = db.query(InputApplication).filter(InputApplication.application_id == app_id).first()
        if a:
            db.delete(a)
            db.commit()
            return jsonify({"status": "success"})
        return jsonify({"status": "error"}), 404
    finally:
        db.close()

# 5. WASTE
@api_bp.route("/waste", methods=["GET", "POST"])
def waste_api():
    db = get_db()
    farmer_id = session.get("farmer_id", 1)
    try:
        if request.method == "POST":
            data = get_req_data()
            eval_res = evaluate_waste_valorization(data)
            
            res = AgriculturalResidue(
                farmer_id=farmer_id,
                crop_name=eval_res["crop_name"],
                residue_type=eval_res["residue_type"],
                quantity_kg=float(data.get("residue_quantity_kg", 2000)),
                moisture_percentage=eval_res["moisture_percentage"],
                recommended_utilization=eval_res["recommended_method"],
                estimated_market_value=float(data.get("residue_quantity_kg", 2000)) * 2.2,
                profitability_category="High" if eval_res["recommendation_score"] > 75 else "Medium",
                data_source="real"
            )
            db.add(res)
            db.commit()
            return jsonify({"status": "success", "evaluation": eval_res, "residue_id": res.residue_id})

        residues = db.query(AgriculturalResidue).filter(AgriculturalResidue.farmer_id == farmer_id).all()
        return jsonify([r.to_dict() for r in residues])
    finally:
        db.close()

@api_bp.route("/waste/<int:res_id>", methods=["DELETE"])
def delete_waste(res_id):
    db = get_db()
    try:
        r = db.query(AgriculturalResidue).filter(AgriculturalResidue.residue_id == res_id).first()
        if r:
            db.delete(r)
            db.commit()
            return jsonify({"status": "success"})
        return jsonify({"status": "error"}), 404
    finally:
        db.close()

# 6. EQUIPMENT
@api_bp.route("/equipment", methods=["GET", "POST"])
def equipment_api():
    db = get_db()
    farmer_id = session.get("farmer_id", 1)
    try:
        if request.method == "POST":
            data = get_req_data()
            diag = inspect_equipment(data)
            
            eq = Equipment(
                farmer_id=farmer_id,
                equipment_type=diag["equipment_type"],
                equipment_model=data.get("equipment_model", "Mahindra 575 DI"),
                operating_hours=diag["operating_hours"],
                vibration_level=diag["vibration_level"],
                operating_temperature=diag["operating_temperature"],
                failure_risk=diag["failure_risk"],
                maintenance_status=diag["maintenance_priority"],
                data_source="real"
            )
            db.add(eq)
            
            if diag["alert_needed"]:
                notif = Notification(
                    farmer_id=farmer_id,
                    module_name="equipment",
                    severity="high",
                    title=f"Equipment Breakdown Risk: {diag['equipment_type']}",
                    message=diag["action_advice"],
                    data_source="real"
                )
                db.add(notif)
                
            db.commit()
            return jsonify({"status": "success", "diagnostics": diag, "equipment_id": eq.equipment_id})

        eqs = db.query(Equipment).filter(Equipment.farmer_id == farmer_id).all()
        return jsonify([e.to_dict() for e in eqs])
    finally:
        db.close()

@api_bp.route("/equipment/<int:eq_id>", methods=["DELETE"])
def delete_equipment(eq_id):
    db = get_db()
    try:
        e = db.query(Equipment).filter(Equipment.equipment_id == eq_id).first()
        if e:
            db.delete(e)
            db.commit()
            return jsonify({"status": "success"})
        return jsonify({"status": "error"}), 404
    finally:
        db.close()

# 7. LOGISTICS
@api_bp.route("/logistics", methods=["GET", "POST"])
def logistics_api():
    db = get_db()
    farmer_id = session.get("farmer_id", 1)
    try:
        if request.method == "POST":
            data = get_req_data()
            batches = [t.to_dict() for t in db.query(TransportationRequest).all()]
            vehicles = [v.to_dict() for v in db.query(Vehicle).all()]
            
            # Add current user's request
            user_b = {
                "transport_id": 9999,
                "crop_name": data.get("crop_name", "Tomato"),
                "produce_quantity_kg": float(data.get("produce_quantity_kg", 500)),
                "produce_perishability": data.get("produce_perishability", "High"),
                "collection_location": data.get("collection_location", "Pollachi Central"),
                "destination_location": data.get("destination_location", "Coimbatore Uzhavar Sandhai")
            }
            batches.append(user_b)
            
            allocation = allocate_logistics(batches, vehicles)
            
            treq = TransportationRequest(
                farmer_id=farmer_id,
                crop_name=user_b["crop_name"],
                produce_quantity_kg=user_b["produce_quantity_kg"],
                collection_location=user_b["collection_location"],
                destination_location=user_b["destination_location"],
                produce_perishability=user_b["produce_perishability"],
                allocation_status="Cooperative Allocated",
                data_source="real"
            )
            db.add(treq)
            db.commit()
            return jsonify({"status": "success", "allocation": allocation, "transport_id": treq.transport_id})

        treqs = db.query(TransportationRequest).filter(TransportationRequest.farmer_id == farmer_id).all()
        vehs = db.query(Vehicle).all()
        return jsonify({
            "requests": [t.to_dict() for t in treqs],
            "vehicles": [v.to_dict() for v in vehs]
        })
    finally:
        db.close()

@api_bp.route("/logistics/<int:t_id>", methods=["DELETE"])
def delete_logistics(t_id):
    db = get_db()
    try:
        t = db.query(TransportationRequest).filter(TransportationRequest.transport_id == t_id).first()
        if t:
            db.delete(t)
            db.commit()
            return jsonify({"status": "success"})
        return jsonify({"status": "error"}), 404
    finally:
        db.close()

# 8. WATER QUALITY
@api_bp.route("/water", methods=["GET", "POST"])
def water_api():
    db = get_db()
    farmer_id = session.get("farmer_id", 1)
    try:
        if request.method == "POST":
            data = get_req_data()
            assessment = assess_water_quality(data)
            
            reading = WaterQualityReading(
                farmer_id=farmer_id,
                farm_id=1,
                water_source=assessment["water_source"],
                water_ph=assessment["water_ph"],
                electrical_conductivity=assessment["electrical_conductivity"],
                total_dissolved_solids=assessment["total_dissolved_solids"],
                sodium_level=assessment["sodium_level"],
                water_quality_category=assessment["water_quality_category"],
                crop_specific_risk=assessment["crop_specific_risk"],
                data_source="real"
            )
            db.add(reading)
            
            if assessment["alert_needed"]:
                notif = Notification(
                    farmer_id=farmer_id,
                    module_name="water_quality",
                    severity="high",
                    title=f"Water Salinity / Quality Alert ({assessment['water_source']})",
                    message=assessment["action_advice"],
                    data_source="real"
                )
                db.add(notif)
                
            db.commit()
            return jsonify({"status": "success", "assessment": assessment, "reading_id": reading.reading_id})

        readings = db.query(WaterQualityReading).filter(WaterQualityReading.farmer_id == farmer_id).all()
        return jsonify([r.to_dict() for r in readings])
    finally:
        db.close()

@api_bp.route("/water/<int:reading_id>", methods=["DELETE"])
def delete_water(reading_id):
    db = get_db()
    try:
        r = db.query(WaterQualityReading).filter(WaterQualityReading.reading_id == reading_id).first()
        if r:
            db.delete(r)
            db.commit()
            return jsonify({"status": "success"})
        return jsonify({"status": "error"}), 404
    finally:
        db.close()

# ==============================================================================
# NOTIFICATIONS
# ==============================================================================
@api_bp.route("/notifications", methods=["GET"])
def get_notifications():
    db = get_db()
    farmer_id = session.get("farmer_id", 1)
    try:
        notifs = db.query(Notification).filter(Notification.farmer_id == farmer_id).order_by(Notification.created_at.desc()).all()
        return jsonify([n.to_dict() for n in notifs])
    finally:
        db.close()

@api_bp.route("/notifications/read-all", methods=["POST"])
def mark_read():
    db = get_db()
    farmer_id = session.get("farmer_id", 1)
    try:
        db.query(Notification).filter(Notification.farmer_id == farmer_id).update({Notification.is_read: True})
        db.commit()
        return jsonify({"status": "success"})
    finally:
        db.close()

# ==============================================================================
# MODULE 1: AI CROP RECOMMENDATION ENDPOINTS
# ==============================================================================
@api_bp.route("/crop-recommendation/recommend", methods=["POST"])
def api_crop_recommendation():
    data = get_req_data()
    farmer_id = session.get("farmer_id", 1)
    
    n = float(data.get("nitrogen", 70.0) or 70.0)
    p = float(data.get("phosphorus", 35.0) or 35.0)
    k = float(data.get("potassium", 180.0) or 180.0)
    ph = float(data.get("ph", 6.8) or 6.8)
    soil_type = data.get("soil_type", "Clay Loam")
    moisture = float(data.get("moisture", 35.0) or 35.0)
    organic_carbon = float(data.get("organic_carbon", 0.65) or 0.65)
    season = data.get("season", "Kharif")
    state = data.get("state", "Tamil Nadu")
    district = data.get("district", "Coimbatore")
    village = data.get("village", "Pollachi")
    
    result = recommend_crops(
        n=n, p=p, k=k, ph=ph, soil_type=soil_type, soil_moisture=moisture,
        organic_carbon=organic_carbon, season=season, state=state, district=district, village=village
    )
    
    # Save record to database
    db = get_db()
    try:
        top_crop = result["recommended_crops"][0] if result["recommended_crops"] else {}
        rec = CropRecommendation(
            farmer_id=farmer_id,
            nitrogen=n,
            phosphorus=p,
            potassium=k,
            soil_ph=ph,
            soil_type=soil_type,
            soil_moisture=moisture,
            season=season,
            state=state,
            district=district,
            top_crop=top_crop.get("crop", "Paddy"),
            suitability_score=top_crop.get("suitability_score", 90.0),
            data_source="real"
        )
        db.add(rec)
        db.commit()
        result["recommendation_id"] = rec.recommendation_id
    except Exception as e:
        db.rollback()
    finally:
        db.close()
        
    return jsonify(result)

@api_bp.route("/crop-recommendation/explain", methods=["POST"])
def api_crop_recommendation_explain():
    data = get_req_data()
    recommendation_data = data.get("recommendation_data", {})
    farmer_context = data.get("farmer_context") or session.get("farmer_name", "Farmer")
    explanation = explain_recommendations_gemini(recommendation_data, farmer_context=farmer_context)
    return jsonify({"explanation": explanation})

# ==============================================================================
# MODULE 2: MULTI-CROP LAND PLANNING ENDPOINTS
# ==============================================================================
@api_bp.route("/land-planning/calculate", methods=["POST"])
def api_land_planning_calculate():
    data = get_req_data()
    farmer_id = session.get("farmer_id", 1)
    
    total_area = float(data.get("total_area", 4.0) or 4.0)
    area_unit = data.get("area_unit", "acre")
    allocations = data.get("allocations", []) # list of {"crop": "rice", "allocated_pct": 50}
    soil_type = data.get("soil_type", "Clay Loam")
    irrigation_available = data.get("irrigation_available", "Drip / Borewell")
    budget = float(data.get("budget", 150000.0) or 150000.0)
    season = data.get("season", "Kharif")
    
    if not allocations:
        allocations = [{"crop": "rice", "allocated_pct": 50}, {"crop": "tomato", "allocated_pct": 50}]
        
    plan = calculate_multi_crop_plan(
        total_area=total_area,
        area_unit=area_unit,
        allocations=allocations,
        soil_type=soil_type,
        irrigation_available=irrigation_available,
        budget=budget,
        season=season
    )
    
    # Save plan to DB
    db = get_db()
    try:
        new_plan = LandPlan(
            farmer_id=farmer_id,
            plan_name=f"{season} Multi-Crop Plan ({total_area} {area_unit})",
            total_land_area=total_area,
            land_unit=area_unit,
            soil_type=soil_type,
            irrigation_availability=irrigation_available,
            budget=budget,
            season=season,
            total_estimated_cost=plan["financials"]["total_expenditure"],
            total_expected_revenue=plan["financials"]["expected_revenue"],
            total_estimated_profit=plan["financials"]["estimated_profit"],
            data_source="real"
        )
        db.add(new_plan)
        db.commit()
        plan["plan_id"] = new_plan.plan_id
    except Exception as e:
        db.rollback()
    finally:
        db.close()
        
    return jsonify(plan)

@api_bp.route("/land-planning/explain", methods=["POST"])
def api_land_planning_explain():
    data = get_req_data()
    plan_data = data.get("plan_data", {})
    explanation = explain_land_plan_gemini(plan_data)
    return jsonify({"explanation": explanation})

# ==============================================================================
# MODULE 3: CROP CULTIVATION GUIDE ENDPOINTS
# ==============================================================================
@api_bp.route("/cultivation-guide/guide", methods=["GET", "POST"])
def api_cultivation_guide():
    data = get_req_data()
    crop_key = data.get("crop", request.args.get("crop", "rice"))
    variety = data.get("variety", request.args.get("variety"))
    state = data.get("state", request.args.get("state", "Tamil Nadu"))
    district = data.get("district", request.args.get("district", "Coimbatore"))
    soil = data.get("soil_type", request.args.get("soil_type", "Clay Loam"))
    season = data.get("season", request.args.get("season", "Kharif"))
    sowing_date = data.get("sowing_date", request.args.get("sowing_date"))
    
    guide = get_cultivation_guide(
        crop_key=crop_key, variety=variety, state=state, district=district,
        soil_type=soil, season=season, sowing_date_str=sowing_date
    )
    return jsonify(guide)

@api_bp.route("/cultivation-guide/ask", methods=["POST"])
def api_cultivation_ask():
    data = get_req_data()
    query = data.get("query", "").strip()
    crop = data.get("crop", "rice")
    stage = data.get("stage", "Vegetative")
    lang = data.get("language", "en")
    
    if not query:
        return jsonify({"status": "error", "message": "Query required."}), 400
        
    answer = ask_cultivation_assistant(query, crop_key=crop, stage=stage, language=lang)
    return jsonify({"answer": answer})

# ==============================================================================
# MODULE 4: SMART IRRIGATION ENDPOINTS
# ==============================================================================
@api_bp.route("/smart-irrigation/calculate", methods=["POST"])
def api_smart_irrigation_calculate():
    data = get_req_data()
    farmer_id = session.get("farmer_id", 1)
    
    crop = data.get("crop", "rice")
    stage = data.get("growth_stage")
    soil = data.get("soil_type", "clay_loam")
    moisture = float(data.get("moisture", 32.0) or 32.0)
    area = float(data.get("field_area_acres", 2.0) or 2.0)
    rain = float(data.get("rainfall_forecast_mm", 0.0) or 0.0)
    method = data.get("irrigation_method", "drip")
    hp = float(data.get("pump_hp", 5.0) or 5.0)
    source = data.get("water_source", "Borewell")
    
    calc = calculate_irrigation_requirement(
        crop=crop, growth_stage=stage, soil_type=soil, soil_moisture_pct=moisture,
        field_area_acres=area, rainfall_forecast_mm=rain, irrigation_method=method,
        pump_hp=hp, water_source=source
    )
    
    # Save log
    db = get_db()
    try:
        log = IrrigationLog(
            farmer_id=farmer_id,
            crop_name=calc["crop"],
            growth_stage=calc["growth_stage"],
            soil_moisture_pct=calc["current_moisture_pct"],
            net_irrigation_mm=calc["net_irrigation_mm"],
            water_volume_litres=calc["gross_volume_litres"],
            water_saved_litres=calc["water_saved_litres"],
            pump_duration_minutes=calc["runtime_minutes"],
            pump_state="SIMULATED_STANDBY",
            data_source="real"
        )
        db.add(log)
        db.commit()
    except Exception as e:
        db.rollback()
    finally:
        db.close()
        
    return jsonify(calc)

@api_bp.route("/smart-irrigation/pump-toggle", methods=["POST"])
def api_smart_irrigation_toggle():
    data = get_req_data()
    command = data.get("command", "START")
    runtime = int(data.get("runtime_minutes", 30) or 30)
    res = toggle_simulated_pump(command, runtime)
    return jsonify(res)

@api_bp.route("/smart-irrigation/history", methods=["GET"])
def api_smart_irrigation_history():
    return jsonify(get_irrigation_history())

# ==============================================================================
# MODULE 5: AGRICULTURAL MACHINERY ENDPOINTS
# ==============================================================================
@api_bp.route("/machinery/list", methods=["GET"])
def api_machinery_list():
    return jsonify(get_all_machinery())

@api_bp.route("/machinery/recommend", methods=["POST"])
def api_machinery_recommend():
    data = get_req_data()
    farmer_id = session.get("farmer_id", 1)
    
    area = float(data.get("land_area_acres", 2.5) or 2.5)
    crop = data.get("crop", "paddy")
    soil = data.get("soil_type", "loam")
    budget = float(data.get("budget", 200000.0) or 200000.0)
    operation = data.get("operation", "all")
    
    recs = recommend_machinery(area, crop, soil, budget, operation)
    
    # Save inquiry
    db = get_db()
    try:
        top_mach = recs[0]["machine"]["name"] if recs else "Tractor"
        inq = MachineryInquiry(
            farmer_id=farmer_id,
            land_area_acres=area,
            crop_name=crop,
            operation_required=operation,
            budget=budget,
            recommended_machine=top_mach,
            data_source="real"
        )
        db.add(inq)
        db.commit()
    except Exception as e:
        db.rollback()
    finally:
        db.close()
        
    return jsonify(recs)

# ==============================================================================
# MODULE 6: LIVESTOCK AND ALLIED FARMING ENDPOINTS
# ==============================================================================
@api_bp.route("/livestock/info", methods=["GET"])
def api_livestock_info():
    sub = request.args.get("sub", "dairy")
    mod = LIVESTOCK_MODULES.get(sub, LIVESTOCK_MODULES["dairy"])
    return jsonify(mod)

@api_bp.route("/livestock/dairy-calc", methods=["POST"])
def api_livestock_dairy_calc():
    data = get_req_data()
    cows = int(data.get("cows_count", 2) or 2)
    milk = float(data.get("avg_milk_litres_day", 12.0) or 12.0)
    price = float(data.get("milk_selling_price_litre", 42.0) or 42.0)
    res = calculate_dairy_income(cows, milk, price)
    return jsonify(res)

@api_bp.route("/livestock/goat-calc", methods=["POST"])
def api_livestock_goat_calc():
    data = get_req_data()
    does = int(data.get("adult_does", 10) or 10)
    kids = int(data.get("kids_per_year", 18) or 18)
    weight = float(data.get("avg_market_weight_kg", 25.0) or 25.0)
    price = float(data.get("meat_price_kg", 650.0) or 650.0)
    res = calculate_goat_income(does, kids, weight, price)
    return jsonify(res)

@api_bp.route("/livestock/ask", methods=["POST"])
def api_livestock_ask():
    data = get_req_data()
    query = data.get("query", "").strip()
    sub = data.get("subsection", "dairy")
    lang = data.get("language", "en")
    
    if not query:
        return jsonify({"status": "error", "message": "Query required."}), 400
        
    ans = ask_livestock_expert(query, sub, lang)
    return jsonify({"answer": ans})

# ==============================================================================
# MODULE 7: WEATHER & CLIMATE MONITORING ENDPOINTS
# ==============================================================================
@api_bp.route("/weather-monitoring/details", methods=["GET", "POST"])
def api_weather_monitoring_details():
    data = get_req_data()
    state = data.get("state") or request.args.get("state", "Tamil Nadu")
    district = data.get("district") or request.args.get("district", "Coimbatore")
    village = data.get("village") or request.args.get("village", "Pollachi")
    
    res = get_full_weather_monitoring(state, district, village)
    return jsonify(res)

@api_bp.route("/weather-monitoring/ask", methods=["POST"])
def api_weather_monitoring_ask():
    data = get_req_data()
    query = data.get("query", "").strip()
    ctx = data.get("weather_context")
    lang = data.get("language", "en")
    
    if not query:
        return jsonify({"status": "error", "message": "Query required."}), 400
        
    ans = ask_weather_advisor(query, weather_context=ctx, language=lang)
    return jsonify({"answer": ans})

# ==============================================================================
# MODULE 8: MARKET PRICE AND PROFIT ANALYSIS ENDPOINTS
# ==============================================================================
@api_bp.route("/market-profit/prices", methods=["GET"])
def api_market_prices():
    crop = request.args.get("crop", "rice")
    prices = get_market_prices(crop)
    return jsonify(prices)

@api_bp.route("/market-profit/calculate", methods=["POST"])
def api_market_profit_calculate():
    data = get_req_data()
    farmer_id = session.get("farmer_id", 1)
    
    crop = data.get("crop", "rice")
    variety = data.get("variety", "Standard")
    qty = float(data.get("quantity_quintals", 30.0) or 30.0)
    price = float(data.get("selling_price_per_quintal", 2580.0) or 2580.0)
    cult_cost = float(data.get("cultivation_cost", 15000.0) or 15000.0)
    lab_cost = float(data.get("labour_cost", 12000.0) or 12000.0)
    irr_cost = float(data.get("irrigation_cost", 3000.0) or 3000.0)
    trans_cost = float(data.get("transportation_cost", 2500.0) or 2500.0)
    stor_cost = float(data.get("storage_cost", 1000.0) or 1000.0)
    market = data.get("market_selected", "Regulated Market")
    
    res = calculate_farm_profit(
        crop=crop, variety=variety, quantity_quintals=qty,
        expected_selling_price_per_quintal=price, cultivation_cost=cult_cost,
        labour_cost=lab_cost, irrigation_cost=irr_cost, transportation_cost=trans_cost,
        storage_cost=stor_cost, market_selected=market
    )
    
    # Save calculation
    db = get_db()
    try:
        p_calc = ProfitCalculation(
            farmer_id=farmer_id,
            crop_name=crop,
            variety=variety,
            quantity_sold_quintals=qty,
            selling_price_per_quintal=price,
            market_name=market,
            total_cultivation_cost=cult_cost,
            total_labour_cost=lab_cost,
            total_irrigation_cost=irr_cost,
            total_transportation_cost=trans_cost,
            total_storage_cost=stor_cost,
            total_expenditure=res["total_cost"],
            total_revenue=res["total_revenue"],
            net_profit_or_loss=res["net_profit"],
            break_even_price=res["break_even_price"],
            data_source="real"
        )
        db.add(p_calc)
        db.commit()
        res["calculation_id"] = p_calc.calculation_id
    except Exception as e:
        db.rollback()
    finally:
        db.close()
        
    return jsonify(res)

@api_bp.route("/market-profit/ask", methods=["POST"])
def api_market_profit_ask():
    data = get_req_data()
    query = data.get("query", "").strip()
    crop = data.get("crop", "rice")
    ctx = data.get("profit_context")
    lang = data.get("language", "en")
    
    if not query:
        return jsonify({"status": "error", "message": "Query required."}), 400
        
    ans = ask_market_analyst(query, crop=crop, profit_context=ctx, language=lang)
    return jsonify({"answer": ans})

