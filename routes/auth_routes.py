from flask import Blueprint, render_template, request, redirect, url_for, session, flash, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
from database import get_db, Farmer

auth_bp = Blueprint("auth", __name__)

@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        phone = request.form.get("phone", "").strip()
        email = request.form.get("email", "").strip() or None
        password = request.form.get("password", "")
        village = request.form.get("village", "").strip()
        district = request.form.get("district", "Coimbatore").strip()
        state = request.form.get("state", "Tamil Nadu").strip()
        crops = request.form.get("main_crops", "Tomato, Coconut").strip()
        soil = request.form.get("soil_type", "Red Loam").strip()
        area = float(request.form.get("farm_area_acres", 4.5) or 4.5)

        if not name or not phone or not password:
            flash("Please enter your name, phone number, and a secure password.", "danger")
            return render_template("register.html")

        db = get_db()
        try:
            # Check existing
            existing = db.query(Farmer).filter((Farmer.phone == phone) | ((Farmer.email == email) & (Farmer.email != None))).first()
            if existing:
                flash("An account with this phone number or email already exists. Please login.", "warning")
                return redirect(url_for("auth.login"))

            hashed_pw = generate_password_hash(password)
            new_farmer = Farmer(
                name=name,
                phone=phone,
                email=email,
                password_hash=hashed_pw,
                village=village,
                district=district,
                state=state,
                farm_area_acres=area,
                main_crops=crops,
                soil_type=soil,
                preferred_language="en",
                data_source="real"
            )
            db.add(new_farmer)
            db.commit()

            session["farmer_id"] = new_farmer.farmer_id
            session["farmer_name"] = new_farmer.name
            session["village"] = new_farmer.village
            session["district"] = new_farmer.district

            flash(f"Welcome to SmartFarm 360, {name}! Your farm profile is ready.", "success")
            return redirect(url_for("views.dashboard"))
        except Exception as e:
            db.rollback()
            flash("Registration error. Please check your details and try again.", "danger")
        finally:
            db.close()

    return render_template("register.html")

@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        identifier = request.form.get("identifier", "").strip()
        password = request.form.get("password", "")

        db = get_db()
        try:
            farmer = db.query(Farmer).filter((Farmer.phone == identifier) | (Farmer.email == identifier)).first()
            if farmer and check_password_hash(farmer.password_hash, password):
                session["farmer_id"] = farmer.farmer_id
                session["farmer_name"] = farmer.name
                session["village"] = farmer.village
                session["district"] = farmer.district
                session["state"] = farmer.state
                session["main_crops"] = farmer.main_crops
                flash(f"Good day, {farmer.name}! Welcome back to SmartFarm 360.", "success")
                return redirect(url_for("views.dashboard"))
            else:
                flash("Invalid phone number or password. Please verify your credentials.", "danger")
        finally:
            db.close()

    return render_template("login.html")

@auth_bp.route("/logout")
def logout():
    session.clear()
    flash("You have been securely signed out. Have a productive farming day!", "info")
    return redirect(url_for("views.landing"))

@auth_bp.route("/profile", methods=["GET", "POST"])
def profile():
    from database import FarmerProfile, get_or_create_farmer_profile
    farmer_id = session.get("farmer_id", 1)
    db = get_db()
    try:
        farmer = db.query(Farmer).filter(Farmer.farmer_id == farmer_id).first()
        profile_obj = get_or_create_farmer_profile(farmer_id)

        if request.method == "POST":
            # Centralized profile fields
            profile_obj.full_name = request.form.get("full_name", profile_obj.full_name).strip()
            profile_obj.phone = request.form.get("phone", profile_obj.phone).strip()
            profile_obj.email = request.form.get("email", profile_obj.email).strip()
            profile_obj.state = request.form.get("state", profile_obj.state).strip()
            profile_obj.district = request.form.get("district", profile_obj.district).strip()
            profile_obj.village = request.form.get("village", profile_obj.village).strip()
            
            try:
                profile_obj.land_size_acres = float(request.form.get("land_size_acres", profile_obj.land_size_acres) or 4.5)
            except (ValueError, TypeError):
                pass

            profile_obj.ownership_type = request.form.get("ownership_type", profile_obj.ownership_type)
            profile_obj.soil_type = request.form.get("soil_type", profile_obj.soil_type)
            profile_obj.soil_condition = request.form.get("soil_condition", profile_obj.soil_condition)

            try:
                profile_obj.soil_ph = float(request.form.get("soil_ph", profile_obj.soil_ph) or 6.8)
                profile_obj.soil_n = float(request.form.get("soil_n", profile_obj.soil_n) or 240.0)
                profile_obj.soil_p = float(request.form.get("soil_p", profile_obj.soil_p) or 22.0)
                profile_obj.soil_k = float(request.form.get("soil_k", profile_obj.soil_k) or 180.0)
                profile_obj.farming_experience_years = int(request.form.get("farming_experience_years", profile_obj.farming_experience_years) or 10)
                profile_obj.available_budget = float(request.form.get("available_budget", profile_obj.available_budget) or 75000.0)
            except (ValueError, TypeError):
                pass

            profile_obj.water_source = request.form.get("water_source", profile_obj.water_source)
            profile_obj.irrigation_facilities = request.form.get("irrigation_facilities", profile_obj.irrigation_facilities)
            profile_obj.previous_crops = request.form.get("previous_crops", profile_obj.previous_crops)
            profile_obj.preferred_crops = request.form.get("preferred_crops", profile_obj.preferred_crops)
            profile_obj.available_machinery = request.form.get("available_machinery", profile_obj.available_machinery)
            profile_obj.livestock_details = request.form.get("livestock_details", profile_obj.livestock_details)
            profile_obj.farming_preferences = request.form.get("farming_preferences", profile_obj.farming_preferences)

            # Keep core Farmer record in sync
            if farmer:
                farmer.name = profile_obj.full_name
                farmer.phone = profile_obj.phone
                farmer.village = profile_obj.village
                farmer.district = profile_obj.district
                farmer.state = profile_obj.state
                farmer.farm_area_acres = profile_obj.land_size_acres
                farmer.soil_type = profile_obj.soil_type
                farmer.main_crops = profile_obj.preferred_crops
                farmer.irrigation_source = profile_obj.water_source

            db.commit()

            session["farmer_name"] = profile_obj.full_name
            session["village"] = profile_obj.village
            session["district"] = profile_obj.district
            session["state"] = profile_obj.state
            flash("Your centralized farm profile and preferences have been updated successfully.", "success")
            return redirect(url_for("auth.profile"))

        return render_template("profile.html", farmer=farmer, profile=profile_obj)
    finally:
        db.close()
