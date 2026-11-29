from flask import Blueprint, render_template, session, redirect, url_for, request
from database import (
    get_db, Farmer, Farm, CropDamageRecord, LabourRequest, Labourer,
    StorageBatch, InputApplication, InputProduct, AgriculturalResidue,
    Equipment, Vehicle, TransportationRequest, WaterQualityReading,
    Notification, CropRecommendation, LandPlan, CultivationSchedule,
    IrrigationLog, MachineryInquiry, LivestockRecord, ProfitCalculation
)
from services.weather_service import get_weather
from services.crop_recommendation_service import recommend_crops, SOIL_NUTRIENTS_REFERENCE
from services.land_planning_service import calculate_multi_crop_plan, SUPPORTED_CROPS as LAND_PLAN_CROPS
from services.cultivation_guide_service import get_cultivation_guide, get_supported_crops
from services.smart_irrigation_service import calculate_irrigation_requirement, get_irrigation_history, CROP_KC_TABLE, SOIL_WATER_CAPACITY
from services.machinery_service import get_all_machinery, get_machinery_categories
from services.livestock_service import LIVESTOCK_MODULES, VETERINARY_DISCLAIMER
from services.weather_monitoring_service import get_full_weather_monitoring, AGRI_LOCATIONS
from services.market_profit_service import MANDI_PRICE_DATABASE, calculate_farm_profit

from services.intelligence_engine import evaluate_integrated_intelligence

views_bp = Blueprint("views", __name__)

# ==============================================================================
# LANDING PAGE (REDESIGNED FOR 8 AGRICULTURAL SERVICES)
# ==============================================================================
@views_bp.route("/")
def landing():
    weather = get_weather()
    farmer_id = session.get("farmer_id")
    farmer = None
    if farmer_id:
        db = get_db()
        try:
            farmer = db.query(Farmer).filter(Farmer.farmer_id == farmer_id).first()
        finally:
            db.close()
    return render_template("landing.html", weather=weather, farmer=farmer)

# ==============================================================================
# DASHBOARD, INTELLIGENCE, SCHEMES, HELP
# ==============================================================================
@views_bp.route("/dashboard")
def dashboard():
    weather = get_weather()
    farmer_id = session.get("farmer_id")
    farmer = None
    if farmer_id:
        db = get_db()
        try:
            farmer = db.query(Farmer).filter(Farmer.farmer_id == farmer_id).first()
        finally:
            db.close()
    intelligence = evaluate_integrated_intelligence(farmer_id=farmer_id or 1)
    return render_template("dashboard.html", weather=weather, farmer=farmer, intelligence=intelligence)

@views_bp.route("/intelligence")
def intelligence_page():
    farmer_id = session.get("farmer_id", 1)
    intelligence = evaluate_integrated_intelligence(farmer_id=farmer_id)
    return render_template("intelligence.html", intel=intelligence, intelligence=intelligence)

@views_bp.route("/schemes")
def schemes_page():
    return render_template("schemes.html")

@views_bp.route("/help")
def help_page():
    return render_template("help.html")

# ==============================================================================
# 8 CORE OPERATIONAL SERVICES
# ==============================================================================
@views_bp.route("/services/crop-loss")
def service_crop_loss():
    return render_template("services/crop_loss.html")

@views_bp.route("/services/labour")
def service_labour():
    return render_template("services/labour.html")

@views_bp.route("/services/storage")
def service_storage():
    return render_template("services/storage.html")

@views_bp.route("/services/inputs")
def service_inputs():
    return render_template("services/inputs.html")

@views_bp.route("/services/waste")
def service_waste():
    return render_template("services/waste.html")

@views_bp.route("/services/equipment")
def service_equipment():
    return render_template("services/equipment.html")

@views_bp.route("/services/logistics")
def service_logistics():
    return render_template("services/logistics.html")

@views_bp.route("/services/water-quality")
def service_water_quality():
    return render_template("services/water_quality.html")

# ==============================================================================
# 8 COMPREHENSIVE AGRICULTURAL MODULES
# ==============================================================================

# 1. AI Crop Recommendation
@views_bp.route("/crop-recommendation")
def crop_recommendation():
    farmer_id = session.get("farmer_id", 1)
    db = get_db()
    farmer = None
    history = []
    try:
        farmer = db.query(Farmer).filter(Farmer.farmer_id == farmer_id).first()
        history = db.query(CropRecommendation).filter(CropRecommendation.farmer_id == farmer_id).order_by(CropRecommendation.created_at.desc()).limit(5).all()
    finally:
        db.close()
    return render_template("modules/crop_recommendation.html", farmer=farmer, history=history, soil_refs=SOIL_NUTRIENTS_REFERENCE)

# 2. Multi-Crop Land Planning
@views_bp.route("/land-planning")
def land_planning():
    farmer_id = session.get("farmer_id", 1)
    db = get_db()
    farmer = None
    try:
        farmer = db.query(Farmer).filter(Farmer.farmer_id == farmer_id).first()
    finally:
        db.close()
    return render_template("modules/land_planning.html", farmer=farmer, crops=LAND_PLAN_CROPS)

@views_bp.route("/land-planning/report")
def land_planning_report():
    """Printable / Downloadable Farm Plan Report view."""
    plan_id = request.args.get("plan_id", type=int)
    db = get_db()
    try:
        plan = None
        if plan_id:
            plan = db.query(LandPlan).filter(LandPlan.plan_id == plan_id).first()
        farmer = db.query(Farmer).filter(Farmer.farmer_id == (plan.farmer_id if plan else session.get("farmer_id", 1))).first()
        return render_template("modules/land_planning_report.html", plan=plan, farmer=farmer)
    finally:
        db.close()

# 3. Crop Cultivation Guide
@views_bp.route("/cultivation-guide")
def cultivation_guide():
    crop = request.args.get("crop", "rice")
    variety = request.args.get("variety")
    guide = get_cultivation_guide(crop, variety=variety)
    supported_crops = get_supported_crops()
    return render_template("modules/cultivation_guide.html", guide=guide, supported_crops=supported_crops)

# 4. Smart Irrigation and Water Management
@views_bp.route("/smart-irrigation")
def smart_irrigation():
    farmer_id = session.get("farmer_id", 1)
    db = get_db()
    farmer = None
    try:
        farmer = db.query(Farmer).filter(Farmer.farmer_id == farmer_id).first()
    finally:
        db.close()
    initial_calc = calculate_irrigation_requirement(crop="rice", field_area_acres=farmer.farm_area_acres if farmer else 2.5)
    history = get_irrigation_history()
    return render_template("modules/smart_irrigation.html", farmer=farmer, initial=initial_calc, history=history, crops=CROP_KC_TABLE)

# 5. Agricultural Machinery Recommendation
@views_bp.route("/machinery")
def machinery():
    categories = get_machinery_categories()
    all_machines = get_all_machinery()
    return render_template("modules/machinery.html", categories=categories, machines=all_machines)

# 6. Livestock and Allied Farming
@views_bp.route("/livestock")
def livestock():
    sub = request.args.get("sub", "dairy")
    active_module = LIVESTOCK_MODULES.get(sub, LIVESTOCK_MODULES["dairy"])
    return render_template("modules/livestock.html", active_sub=sub, module=active_module, all_modules=LIVESTOCK_MODULES, disclaimer=VETERINARY_DISCLAIMER)

# 7. Weather and Climate Monitoring (Appears only once in nav)
@views_bp.route("/weather-monitoring")
def weather_monitoring():
    farmer_id = session.get("farmer_id", 1)
    db = get_db()
    farmer = None
    try:
        farmer = db.query(Farmer).filter(Farmer.farmer_id == farmer_id).first()
    finally:
        db.close()
    
    state = request.args.get("state", farmer.state if farmer and farmer.state else "Tamil Nadu")
    district = request.args.get("district", farmer.district if farmer and farmer.district else "Coimbatore")
    village = request.args.get("village", farmer.village if farmer and farmer.village else "Pollachi")
    
    weather_data = get_full_weather_monitoring(state, district, village)
    return render_template("modules/weather_monitoring.html", weather=weather_data, locations=AGRI_LOCATIONS, farmer=farmer)

# 8. Market Price and Profit Analysis
@views_bp.route("/market-profit")
def market_profit():
    crop = request.args.get("crop", "rice")
    mandi_data = MANDI_PRICE_DATABASE.get(crop.lower(), MANDI_PRICE_DATABASE["rice"])
    initial_profit = calculate_farm_profit(crop=crop, quantity_quintals=30.0, expected_selling_price_per_quintal=mandi_data["markets"][0]["modal_price"] if mandi_data["markets"] else 2500.0)
    return render_template("modules/market_profit.html", mandi=mandi_data, selected_crop=crop, initial_profit=initial_profit, all_crops=list(MANDI_PRICE_DATABASE.keys()))

# Notifications
@views_bp.route("/notifications")
def notifications_page():
    farmer_id = session.get("farmer_id", 1)
    db = get_db()
    try:
        notifs = db.query(Notification).filter(Notification.farmer_id == farmer_id).order_by(Notification.created_at.desc()).all()
        return render_template("notifications.html", notifications=notifs)
    finally:
        db.close()
