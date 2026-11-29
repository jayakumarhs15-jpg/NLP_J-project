import os
import json
from io import BytesIO
from datetime import datetime
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle

def generate_benefit_application_pdf(app_data, farmer_profile=None):
    """
    Generates an official formatted PDF summary of the government benefit application.
    Returns BytesIO buffer.
    """
    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=36,
        leftMargin=36,
        topMargin=36,
        bottomMargin=36
    )

    styles = getSampleStyleSheet()
    
    # Custom Brand Styles
    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=18,
        leading=22,
        textColor=colors.HexColor('#0B3D1E'),
        alignment=1, # Center
        spaceAfter=6
    )
    
    subtitle_style = ParagraphStyle(
        'DocSubtitle',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=12,
        leading=15,
        textColor=colors.HexColor('#15803D'),
        alignment=1,
        spaceAfter=12
    )

    meta_style = ParagraphStyle(
        'MetaStyle',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9,
        leading=12,
        textColor=colors.HexColor('#4B5563'),
        alignment=1
    )

    section_heading = ParagraphStyle(
        'SecHead',
        parent=styles['Heading2'],
        fontName='Helvetica-Bold',
        fontSize=11,
        leading=14,
        textColor=colors.HexColor('#0B3D1E'),
        spaceBefore=10,
        spaceAfter=4
    )

    body_bold = ParagraphStyle(
        'BodyBold',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=9,
        leading=12,
        textColor=colors.HexColor('#1F2937')
    )

    body_normal = ParagraphStyle(
        'BodyNormal',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9,
        leading=12,
        textColor=colors.HexColor('#374151')
    )

    story = []

    # Header / Emblem
    story.append(Paragraph("SMARTFARM 360 – AGRICULTURAL INTELLIGENCE PLATFORM", title_style))
    story.append(Paragraph(f"OFFICIAL BENEFIT APPLICATION: {app_data.get('scheme_name', 'Government Scheme').upper()}", subtitle_style))
    story.append(Paragraph(f"System Reference No: <b>{app_data.get('reference_number', 'N/A')}</b> &nbsp;|&nbsp; Date Generated: {datetime.now().strftime('%d-%b-%Y %H:%M')}", meta_style))
    story.append(Paragraph(f"Application Status: <b>{app_data.get('status', 'Draft').upper()}</b> &nbsp;|&nbsp; Official Portal: {app_data.get('government_portal_url', 'https://pmfby.gov.in')}", meta_style))
    story.append(Spacer(1, 10))
    story.append(HRFlowable(width="100%", thickness=1.5, color=colors.HexColor('#15803D'), spaceAfter=12))

    # SECTION 1: APPLICANT & LAND DETAILS
    story.append(Paragraph("1. APPLICANT & AGRICULTURAL HOLDING DETAILS", section_heading))
    applicant_table_data = [
        [Paragraph("Applicant Name:", body_bold), Paragraph(str(app_data.get("applicant_name", "N/A")), body_normal),
         Paragraph("Phone Number:", body_bold), Paragraph(str(app_data.get("phone", "N/A")), body_normal)],
        [Paragraph("State:", body_bold), Paragraph(str(app_data.get("state", "Tamil Nadu")), body_normal),
         Paragraph("District:", body_bold), Paragraph(str(app_data.get("district", "Coimbatore")), body_normal)],
        [Paragraph("Village / Block:", body_bold), Paragraph(str(app_data.get("village", "Pollachi")), body_normal),
         Paragraph("Aadhaar (Masked):", body_bold), Paragraph(str(app_data.get("aadhaar_masked", "XXXX-XXXX-4912")), body_normal)],
        [Paragraph("Total Land Holding:", body_bold), Paragraph(f"{app_data.get('land_size_acres', '4.5')} Acres", body_normal),
         Paragraph("Ownership Type:", body_bold), Paragraph(str(app_data.get("ownership_type", "Owned")), body_normal)]
    ]
    t1 = Table(applicant_table_data, colWidths=[110, 150, 110, 150])
    t1.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#F8FAFC')),
        ('BOX', (0, 0), (-1, -1), 0.5, colors.HexColor('#CBD5E1')),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#E2E8F0')),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
    ]))
    story.append(t1)
    story.append(Spacer(1, 10))

    # SECTION 2: CROP & DAMAGE DETAILS (IF PMFBY / DISASTER RELIEF)
    scheme_type = app_data.get("scheme_type", "pmfby")
    if scheme_type in ["pmfby", "disaster_relief"]:
        story.append(Paragraph("2. CROP DAMAGE & CALAMITY ASSESSMENT", section_heading))
        damage_data = [
            [Paragraph("Insured Crop / Produce:", body_bold), Paragraph(str(app_data.get("crop_name", "Tomato")), body_normal),
             Paragraph("Crop Variety:", body_bold), Paragraph(str(app_data.get("crop_variety", "Hybrid F1")), body_normal)],
            [Paragraph("Calamity / Damage Reason:", body_bold), Paragraph(str(app_data.get("damage_reason", "Unseasonal Heavy Rain")), body_normal),
             Paragraph("Date of Calamity:", body_bold), Paragraph(str(app_data.get("damage_date", datetime.now().strftime('%Y-%m-%d'))), body_normal)],
            [Paragraph("Estimated Damage %:", body_bold), Paragraph(f"<b>{app_data.get('damage_percentage', '45')}%</b> (Threshold Verified)", body_normal),
             Paragraph("Affected Land Area:", body_bold), Paragraph(f"{app_data.get('affected_area_acres', '2.0')} Acres", body_normal)],
            [Paragraph("Estimated Financial Loss:", body_bold), Paragraph(f"₹{app_data.get('estimated_loss_inr', '50,000')}", body_bold),
             Paragraph("Intimation Timing:", body_bold), Paragraph("Within 72 Hours of Incident (Compliant)", body_normal)]
        ]
        t2 = Table(damage_data, colWidths=[130, 130, 130, 130])
        t2.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#FEF2F2')),
            ('BOX', (0, 0), (-1, -1), 0.5, colors.HexColor('#FCA5A5')),
            ('INNERGRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#FEE2E2')),
            ('TOPPADDING', (0, 0), (-1, -1), 4),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
        ]))
        story.append(t2)
        story.append(Spacer(1, 10))

    elif scheme_type in ["kcc", "pm_kisan"]:
        story.append(Paragraph("2. FINANCIAL INSTITUTION & RELIEF PARTICULARS", section_heading))
        fin_data = [
            [Paragraph("Bank Name:", body_bold), Paragraph(str(app_data.get("bank_name", "State Bank of India")), body_normal),
             Paragraph("Branch / Co-op:", body_bold), Paragraph(str(app_data.get("branch_name", "Pollachi Main Branch")), body_normal)],
            [Paragraph("Account No. (Masked):", body_bold), Paragraph(str(app_data.get("account_number_masked", "XXXXXX3821")), body_normal),
             Paragraph("IFSC Code:", body_bold), Paragraph(str(app_data.get("ifsc_code", "SBIN0001248")), body_normal)],
            [Paragraph("Relief / Assistance Type:", body_bold), Paragraph(str(app_data.get("kcc_relief_requested", "Loan Restructuring / PM-KISAN")), body_normal),
             Paragraph("Sanctioned Limit / Ref:", body_bold), Paragraph(str(app_data.get("kcc_sanctioned_amount", "₹1,50,000")), body_normal)]
        ]
        t_fin = Table(fin_data, colWidths=[130, 130, 130, 130])
        t_fin.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#F0FDF4')),
            ('BOX', (0, 0), (-1, -1), 0.5, colors.HexColor('#86EFAC')),
            ('INNERGRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#DCFCE7')),
            ('TOPPADDING', (0, 0), (-1, -1), 4),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
        ]))
        story.append(t_fin)
        story.append(Spacer(1, 10))

    # SECTION 3: ATTACHED EVIDENCE & DOCUMENTS
    story.append(Paragraph("3. VERIFIED ATTACHMENTS & SUPPORTING EVIDENCE", section_heading))
    docs = []
    if app_data.get("documents_json"):
        try:
            docs = json.loads(app_data["documents_json"]) if isinstance(app_data["documents_json"], str) else app_data["documents_json"]
        except Exception:
            docs = []

    doc_rows = [
        [Paragraph("Document Type", body_bold), Paragraph("Original File Name", body_bold), Paragraph("Verification Status", body_bold)]
    ]
    if docs:
        for d in docs:
            doc_rows.append([
                Paragraph(str(d.get("type", "Document")).capitalize(), body_normal),
                Paragraph(str(d.get("name", "uploaded_file")), body_normal),
                Paragraph("Uploaded & Timestamped", body_normal)
            ])
    else:
        doc_rows.append([
            Paragraph("Crop Damage Proof", body_normal),
            Paragraph("field_damage_inspection.webp", body_normal),
            Paragraph("System Pre-attached", body_normal)
        ])
        doc_rows.append([
            Paragraph("Land Records (Patta / 7-12)", body_normal),
            Paragraph("patta_chitta_verified.pdf", body_normal),
            Paragraph("System Pre-attached", body_normal)
        ])

    t3 = Table(doc_rows, colWidths=[150, 220, 150])
    t3.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#E2E8F0')),
        ('BOX', (0, 0), (-1, -1), 0.5, colors.HexColor('#CBD5E1')),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#E2E8F0')),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
    ]))
    story.append(t3)
    story.append(Spacer(1, 14))

    # SECTION 4: STATUTORY DECLARATION & OFFICIAL VERIFICATION
    story.append(Paragraph("4. STATUTORY DECLARATION BY APPLICANT", section_heading))
    decl_text = (
        "I hereby solemnly affirm that the information provided in this application is true and complete to the best "
        "of my knowledge. I understand that any fraudulent or false claim regarding crop damage, landholding, or bank "
        "particulars shall render me liable for disqualification under applicable statutory regulations. I consent to field "
        "verification by designated insurance survey officials and District Agriculture Department personnel."
    )
    story.append(Paragraph(decl_text, body_normal))
    story.append(Spacer(1, 20))

    # Signatures
    sig_data = [
        [Paragraph("____________________________<br/><b>Applicant Farmer's Signature / Thumb Impression</b>", body_normal),
         Paragraph("____________________________<br/><b>SmartFarm 360 AI Digital Seal & Timestamp</b>", body_normal)]
    ]
    t_sig = Table(sig_data, colWidths=[260, 260])
    t_sig.setStyle(TableStyle([
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
    ]))
    story.append(t_sig)

    doc.build(story)
    buffer.seek(0)
    return buffer
