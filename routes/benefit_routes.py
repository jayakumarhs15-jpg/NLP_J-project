import os
import json
import uuid
from datetime import datetime
from flask import Blueprint, render_template, request, jsonify, session, redirect, url_for, flash, send_file
from werkzeug.utils import secure_filename
from database import (
    get_db, Farmer, FarmerProfile, BenefitApplication, ApplicationDocument,
    ApplicationStatusHistory, get_or_create_farmer_profile
)
from services.pdf_report_service import generate_benefit_application_pdf

benefits_bp = Blueprint("benefits", __name__)

ALLOWED_EXTENSIONS = {
    'photo': {'jpg', 'jpeg', 'png', 'webp'},
    'video': {'mp4', 'webm', 'mov', 'avi'},
    'document': {'pdf', 'doc', 'docx'}
}
MAX_FILE_SIZE = 25 * 1024 * 1024  # 25 MB

def get_upload_folder():
    folder = os.path.join(os.path.abspath(os.path.dirname(os.path.dirname(__file__))), "static", "uploads", "benefits")
    os.makedirs(folder, exist_ok=True)
    return folder

def is_allowed_file(filename, category=None):
    if not filename or '.' not in filename:
        return False
    ext = filename.rsplit('.', 1)[1].lower()
    all_exts = set().union(*ALLOWED_EXTENSIONS.values())
    
    if category:
        cat_lower = str(category).lower()
        if "photo" in cat_lower or "image" in cat_lower:
            return ext in ALLOWED_EXTENSIONS['photo']
        elif "video" in cat_lower:
            return ext in ALLOWED_EXTENSIONS['video']
        elif "doc" in cat_lower or "pdf" in cat_lower or "aadhaar" in cat_lower:
            return ext in ALLOWED_EXTENSIONS['document']
    
    return ext in all_exts

# ==============================================================================
# BENEFIT APPLICATION WEB PAGES
# ==============================================================================

# 1. PMFBY (Pradhan Mantri Fasal Bima Yojana)
@benefits_bp.route("/benefits/insurance-pmfby")
def insurance_pmfby():
    farmer_id = session.get("farmer_id", 1)
    profile = get_or_create_farmer_profile(farmer_id)
    app_id = request.args.get("app_id", type=int)
    
    app_draft = None
    if app_id:
        db = get_db()
        try:
            app_draft = db.query(BenefitApplication).filter(BenefitApplication.application_id == app_id).first()
        finally:
            db.close()

    return render_template("benefits/insurance_pmfby.html", profile=profile, draft=app_draft)

# 2. State Disaster Relief & Input Subsidy
@benefits_bp.route("/benefits/disaster-relief")
def disaster_relief():
    farmer_id = session.get("farmer_id", 1)
    profile = get_or_create_farmer_profile(farmer_id)
    app_id = request.args.get("app_id", type=int)

    app_draft = None
    if app_id:
        db = get_db()
        try:
            app_draft = db.query(BenefitApplication).filter(BenefitApplication.application_id == app_id).first()
        finally:
            db.close()

    return render_template("benefits/disaster_relief.html", profile=profile, draft=app_draft)

# 3. Loan & Income Relief (KCC + PM-KISAN)
@benefits_bp.route("/benefits/loan-income-relief")
def loan_income_relief():
    farmer_id = session.get("farmer_id", 1)
    profile = get_or_create_farmer_profile(farmer_id)
    app_id = request.args.get("app_id", type=int)
    active_sub = request.args.get("sub", "kcc") # 'kcc' or 'pmkisan'

    app_draft = None
    if app_id:
        db = get_db()
        try:
            app_draft = db.query(BenefitApplication).filter(BenefitApplication.application_id == app_id).first()
            if app_draft and app_draft.scheme_type == "pm_kisan":
                active_sub = "pmkisan"
        finally:
            db.close()

    return render_template("benefits/loan_income_relief.html", profile=profile, draft=app_draft, active_sub=active_sub)

# 4. Central Application Tracking Dashboard
@benefits_bp.route("/benefits/tracking")
def tracking():
    farmer_id = session.get("farmer_id", 1)
    db = get_db()
    try:
        applications = db.query(BenefitApplication).filter(BenefitApplication.farmer_id == farmer_id).order_by(BenefitApplication.created_at.desc()).all()
        # Parse documents for each application
        app_list = []
        for a in applications:
            d_dict = a.to_dict()
            try:
                d_dict["docs"] = json.loads(a.documents_json) if a.documents_json else []
            except Exception:
                d_dict["docs"] = []
            app_list.append(d_dict)

        return render_template("benefits/tracking.html", applications=app_list)
    finally:
        db.close()

# 5. Download Official PDF Application Summary
@benefits_bp.route("/benefits/download-pdf/<int:app_id>")
def download_pdf(app_id):
    db = get_db()
    try:
        app = db.query(BenefitApplication).filter(BenefitApplication.application_id == app_id).first()
        if not app:
            flash("Benefit application not found.", "danger")
            return redirect(url_for("benefits.tracking"))

        profile = db.query(FarmerProfile).filter(FarmerProfile.farmer_id == app.farmer_id).first()
        app_dict = app.to_dict()
        pdf_buffer = generate_benefit_application_pdf(app_dict, profile)

        filename = f"{app.reference_number}_Application.pdf"
        return send_file(
            pdf_buffer,
            mimetype="application/pdf",
            as_attachment=True,
            download_name=filename
        )
    finally:
        db.close()

# ==============================================================================
# BENEFIT SUBMISSION & UPLOAD APIS
# ==============================================================================

@benefits_bp.route("/api/benefits/apply", methods=["POST"])
def apply_benefit_api():
    """Saves a draft or submits a full government benefit application."""
    data = request.form.to_dict() if request.form else (request.get_json(silent=True) or {})
    farmer_id = session.get("farmer_id", 1)
    
    scheme_type = data.get("scheme_type", "pmfby")
    action_type = data.get("action_type", "submit") # 'draft' or 'submit'
    status = "Submitted" if action_type == "submit" else "Draft"

    db = get_db()
    try:
        app_id = data.get("application_id")
        existing_app = None
        if app_id:
            try:
                existing_app = db.query(BenefitApplication).filter(BenefitApplication.application_id == int(app_id)).first()
            except Exception:
                pass

        if not existing_app:
            import random
            ref_prefix = {
                "pmfby": "PMFBY",
                "disaster_relief": "DRF",
                "kcc": "KCC",
                "pm_kisan": "PMK"
            }.get(scheme_type, "BEN")
            year = datetime.now().year
            rnd = random.randint(1000, 9999)
            ref_num = f"SF360-{ref_prefix}-{year}-{rnd}"
            
            app = BenefitApplication(
                reference_number=ref_num,
                farmer_id=farmer_id,
                scheme_type=scheme_type,
                scheme_name=data.get("scheme_name", "Government Agricultural Benefit Scheme"),
                created_at=datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            )
            db.add(app)
        else:
            app = existing_app

        # Map form fields
        app.applicant_name = data.get("applicant_name", "Farmer")
        app.phone = data.get("phone", "")
        app.aadhaar_masked = data.get("aadhaar_masked", "XXXX-XXXX-4912")
        app.state = data.get("state", "Tamil Nadu")
        app.district = data.get("district", "Coimbatore")
        app.village = data.get("village", "Pollachi")
        app.land_size_acres = float(data.get("land_size_acres") or 4.5)
        app.ownership_type = data.get("ownership_type", "Owned")
        app.crop_name = data.get("crop_name", "")
        app.crop_variety = data.get("crop_variety", "")
        app.damage_date = data.get("damage_date", datetime.now().strftime("%Y-%m-%d"))
        app.damage_reason = data.get("damage_reason", "")
        app.damage_percentage = float(data.get("damage_percentage") or 0.0)
        app.affected_area_acres = float(data.get("affected_area_acres") or 0.0)
        app.estimated_loss_inr = float(data.get("estimated_loss_inr") or 0.0)
        
        app.bank_name = data.get("bank_name", "")
        app.account_number_masked = data.get("account_number_masked", "")
        app.ifsc_code = data.get("ifsc_code", "")
        app.branch_name = data.get("branch_name", "")

        app.kcc_loan_account = data.get("kcc_loan_account", "")
        app.kcc_sanctioned_amount = float(data.get("kcc_sanctioned_amount") or 0.0)
        app.kcc_relief_requested = data.get("kcc_relief_requested", "")
        app.pmkisan_registration_no = data.get("pmkisan_registration_no", "")

        app.status = status
        app.government_portal_url = data.get("government_portal_url", "https://pmfby.gov.in")
        app.official_remarks = "Application submitted via SmartFarm 360 Benefit Portal. Pending field officer survey." if status == "Submitted" else "Draft saved by farmer."
        app.submission_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        app.updated_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        # Handle attached documents list if provided as JSON string
        if "documents_json" in data:
            app.documents_json = data["documents_json"]

        app.form_data_json = json.dumps(data)
        db.commit()

        # Audit history entry
        hist = ApplicationStatusHistory(
            application_id=app.application_id,
            previous_status="Draft" if existing_app else "None",
            new_status=status,
            notes=f"Application {status.lower()} by farmer.",
            changed_by="Farmer"
        )
        db.add(hist)
        db.commit()

        return jsonify({
            "status": "success",
            "message": f"Application {status.lower()} successfully! Reference: {app.reference_number}",
            "application_id": app.application_id,
            "reference_number": app.reference_number,
            "status_label": app.status,
            "redirect_url": url_for("benefits.tracking")
        })
    except Exception as e:
        db.rollback()
        return jsonify({"status": "error", "message": str(e)}), 500
    finally:
        db.close()

@benefits_bp.route("/api/benefits/upload-document", methods=["POST"])
def upload_document_api():
    """Uploads photographs, video clips, or PDF documents supporting the claim."""
    if 'file' not in request.files:
        return jsonify({"status": "error", "message": "No file part in upload request."}), 400

    file = request.files['file']
    if file.filename == '':
        return jsonify({"status": "error", "message": "No selected file."}), 400

    doc_type = request.form.get("doc_type") or request.form.get("document_type") or "document"
    if not is_allowed_file(file.filename, doc_type):
        return jsonify({"status": "error", "message": f"File type not permitted for category '{doc_type}'."}), 400

    # Ensure upload folder
    upload_folder = get_upload_folder()
    original_name = secure_filename(file.filename)
    unique_name = f"{uuid.uuid4().hex[:10]}_{original_name}"
    save_path = os.path.join(upload_folder, unique_name)
    file.save(save_path)

    size_kb = os.path.getsize(save_path) / 1024.0
    rel_url = f"/static/uploads/benefits/{unique_name}"

    app_id = request.form.get("application_id", type=int)
    farmer_id = session.get("farmer_id", 1)

    db = get_db()
    try:
        doc_record = ApplicationDocument(
            application_id=app_id,
            farmer_id=farmer_id,
            doc_type=doc_type,
            original_name=original_name,
            file_path=rel_url,
            file_size_kb=round(size_kb, 1),
            mime_type=file.content_type
        )
        db.add(doc_record)
        db.commit()

        # If application_id provided, update documents_json
        if app_id:
            app = db.query(BenefitApplication).filter(BenefitApplication.application_id == app_id).first()
            if app:
                current_docs = []
                try:
                    current_docs = json.loads(app.documents_json) if app.documents_json else []
                except Exception:
                    current_docs = []
                current_docs.append({
                    "name": original_name,
                    "url": rel_url,
                    "type": doc_type,
                    "size_kb": round(size_kb, 1)
                })
                app.documents_json = json.dumps(current_docs)
                db.commit()

        return jsonify({
            "status": "success",
            "message": "File uploaded and verified successfully.",
            "file_name": original_name,
            "file_url": rel_url,
            "doc_type": doc_type,
            "size_kb": round(size_kb, 1)
        })
    finally:
        db.close()

@benefits_bp.route("/api/benefits/update-status", methods=["POST"])
def update_status_api():
    """Allows farmer to record official government acknowledgement number or status update."""
    data = request.get_json(silent=True) or request.form.to_dict()
    try:
        app_id = int(data.get("application_id"))
    except (ValueError, TypeError):
        app_id = None
    new_status = data.get("status")
    official_no = (data.get("official_application_number") or data.get("government_portal_ref") or "").strip()
    remarks = (data.get("official_remarks") or data.get("notes") or "").strip()

    if not app_id or not new_status:
        return jsonify({"status": "error", "message": "Application ID and new status are required."}), 400

    valid_statuses = ["Draft", "Submitted", "Under Review", "Approved", "Rejected", "Additional Information Required"]
    if new_status not in valid_statuses:
        return jsonify({"status": "error", "message": f"Invalid status '{new_status}'."}), 400

    db = get_db()
    try:
        app = db.query(BenefitApplication).filter(BenefitApplication.application_id == app_id).first()
        if not app:
            return jsonify({"status": "error", "message": "Application not found."}), 404

        prev_status = app.status
        app.status = new_status
        if official_no:
            app.official_application_number = official_no
        if remarks:
            app.official_remarks = remarks
        app.updated_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        db.commit()

        hist = ApplicationStatusHistory(
            application_id=app.application_id,
            previous_status=prev_status,
            new_status=new_status,
            notes=remarks or f"Status updated to {new_status} with official ack: {official_no or 'N/A'}",
            changed_by="Farmer"
        )
        db.add(hist)
        db.commit()

        return jsonify({
            "status": "success",
            "message": f"Application {app.reference_number} updated to {new_status}.",
            "status_label": new_status,
            "official_ack": app.official_application_number
        })
    finally:
        db.close()
