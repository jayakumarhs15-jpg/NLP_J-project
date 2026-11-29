import os
import json
import re
from datetime import datetime

# ==============================================================================
# LANGUAGE CONSTANTS & DETECTION
# ==============================================================================
LANG_CODES = {
    "en": {"code": "en", "locale": "en-IN", "name": "English", "native": "English"},
    "ta": {"code": "ta", "locale": "ta-IN", "name": "Tamil", "native": "தமிழ்"},
    "hi": {"code": "hi", "locale": "hi-IN", "name": "Hindi", "native": "हिन्दी"},
    "te": {"code": "te", "locale": "te-IN", "name": "Telugu", "native": "తెలుగు"}
}

def detect_language(text, fallback_lang="en"):
    """
    Detects language based on Unicode character blocks:
    - Tamil: \u0B80 - \u0BFF
    - Devanagari (Hindi): \u0900 - \u097F
    - Telugu: \u0C00 - \u0C7F
    - English / Latin: default
    """
    if not text:
        return fallback_lang

    tamil_count = len(re.findall(r'[\u0B80-\u0BFF]', text))
    hindi_count = len(re.findall(r'[\u0900-\u097F]', text))
    telugu_count = len(re.findall(r'[\u0C00-\u0C7F]', text))

    max_count = max(tamil_count, hindi_count, telugu_count)
    if max_count == 0:
        return fallback_lang or "en"
    if max_count == tamil_count:
        return "ta"
    if max_count == hindi_count:
        return "hi"
    if max_count == telugu_count:
        return "te"
    return fallback_lang or "en"

# ==============================================================================
# MULTILINGUAL SMART FOLLOW-UP QUESTIONS & QUICK CHIPS
# ==============================================================================
FOLLOW_UP_DEFINITIONS = {
    "crop_recommendation": {
        "steps": ["soil_type", "water_source", "season", "land_size"],
        "questions": {
            "soil_type": {
                "en": "What type of soil do you have on your farmland?",
                "ta": "உங்கள் விளைநிலத்தின் மண் வகை என்ன?",
                "hi": "आपके खेत की मिट्टी का प्रकार क्या है?",
                "te": "మీ వ్యవసాయ భూమిలో నేల రకం ఏమిటి?"
            },
            "water_source": {
                "en": "What is your primary irrigation / water source?",
                "ta": "உங்கள் முதன்மையான பாசன / நீர் ஆதாரம் எது?",
                "hi": "आपकी प्राथमिक सिंचाई / जल का स्रोत क्या है?",
                "te": "మీ ప్రాథమిక నీటిపారుదల / నీటి వనరు ఏమిటి?"
            },
            "season": {
                "en": "Which cropping season are you planning for?",
                "ta": "நீங்கள் எந்த பருவத்தில் பயிரிட திட்டமிடுகிறீர்கள்?",
                "hi": "आप किस फसल के मौसम की योजना बना रहे हैं?",
                "te": "మీరు ఏ పంట కాలం కోసం ప్రణాళిక వేస్తున్నారు?"
            },
            "land_size": {
                "en": "What is your total cultivable land area?",
                "ta": "உங்கள் மொத்த சாகுபடி நிலத்தின் பரப்பளவு என்ன?",
                "hi": "आपकी कुल कृषि योग्य भूमि का क्षेत्रफल कितना है?",
                "te": "మీ మొత్తం సాగు భూమి విస్తీర్ణం ఎంత?"
            }
        },
        "options": {
            "soil_type": {
                "en": ["Red Sandy Loam", "Black Clayey Soil", "Alluvial Loam", "Laterite Soil"],
                "ta": ["செம்மண் (Red Loam)", "கரிசல் மண் (Black Soil)", "வண்டல் மண் (Alluvial)", "சரளை மண் (Laterite)"],
                "hi": ["लाल दोमट (Red Loam)", "काली मिट्टी (Black Clay)", "जलोढ़ मिट्टी (Alluvial)", "बलुई मिट्टी (Sandy)"],
                "te": ["ఎర్ర నేల (Red Loam)", "నల్ల నేల (Black Clay)", "ఒండ్రు నేల (Alluvial)", "ఇసుక నేల (Sandy)"]
            },
            "water_source": {
                "en": ["Borewell & Drip", "Canal Water", "Open Well", "Rainfed (Monsoon)"],
                "ta": ["ஆழ்துளை & சொட்டுநீர்", "கால்வாய் பாசனம்", "கிணற்று பாசனம்", "மானாவாரி (மழை)"],
                "hi": ["बोरवेल और ड्रिप", "नहर सिंचाई", "खुला कुआं", "वर्षा आधारित (बारानी)"],
                "te": ["బోర్‌వెల్ & డ్రిప్", "కాలువ నీరు", "బావి నీరు", "వర్షాధార పంట"]
            },
            "season": {
                "en": ["Kharif (Monsoon)", "Rabi (Winter)", "Zaid (Summer)"],
                "ta": ["காரிஃப் (மழைக்காலம்)", "ரபி (குளிர்காலம்)", "சையத் (கோடைகாலம்)"],
                "hi": ["खरीफ (मानसून)", "रबी (सर्दियां)", "जायद (गर्मी)"],
                "te": ["ఖరీఫ్ (వర్షాకాలం)", "రబీ (శీతాకాలం)", "జైద్ (వేసవి)"]
            },
            "land_size": {
                "en": ["1 to 2 Acres", "2.5 to 5 Acres", "5 to 10 Acres", "More than 10 Acres"],
                "ta": ["1 முதல் 2 ஏக்கர்", "2.5 முதல் 5 ஏக்கர்", "5 முதல் 10 ஏக்கர்", "10 ஏக்கருக்கு மேல்"],
                "hi": ["1 से 2 एकड़", "2.5 से 5 एकड़", "5 से 10 एकड़", "10 एकड़ से अधिक"],
                "te": ["1 నుండి 2 ఎకరాలు", "2.5 నుండి 5 ఎకరాలు", "5 నుండి 10 ఎకరాలు", "10 ఎకరాలకు పైగా"]
            }
        }
    },
    "crop_loss_benefit": {
        "steps": ["calamity_type", "crop_name", "damage_percentage", "claim_action"],
        "questions": {
            "calamity_type": {
                "en": "Under PMFBY (Pradhan Mantri Fasal Bima Yojana), what caused the crop damage on your farm?",
                "ta": "உங்கள் பயிர் சேதத்திற்கு என்ன காரணம்?",
                "hi": "आपकी फसल के नुकसान का मुख्य कारण क्या है?",
                "te": "మీ పంట నష్టానికి ప్రధాన కారణం ఏమిటి?"
            },
            "crop_name": {
                "en": "Which crop has been affected?",
                "ta": "பாதிக்கப்பட்ட பயிர் எது?",
                "hi": "कौन सी फसल प्रभावित हुई है?",
                "te": "ఏ పంట నష్టపోయింది?"
            },
            "damage_percentage": {
                "en": "What is the estimated crop loss or damage percentage?",
                "ta": "தோராயமான பயிர் சேத சதவீதம் எவ்வளவு?",
                "hi": "अनुमानित फसल क्षति का प्रतिशत कितना है?",
                "te": "అంచనా వేసిన పంట నష్టం శాతం ఎంత?"
            },
            "claim_action": {
                "en": "Would you like me to prepare an official government benefit application?",
                "ta": "அரசு இழப்பீட்டு உதவி விண்ணப்பத்தை நான் தயார் செய்யட்டுமா?",
                "hi": "क्या आप चाहते हैं कि मैं सरकारी राहत आवेदन पत्र तैयार करूं?",
                "te": "నేను ప్రభుత్వ సహాయ దరఖాస్తును సిద్ధం చేయాలా?"
            }
        },
        "options": {
            "calamity_type": {
                "en": ["Flood / Waterlogging", "Severe Drought", "Pest / Disease Epidemic", "Hailstorm / Cyclone"],
                "ta": ["வெள்ளம் / நீர் தேக்கம்", "கடுமையான வறட்சி", "பூச்சி / நோய் தாக்குதல்", "ஆலங்கட்டி மழை / புயல்"],
                "hi": ["बाढ़ / जलभराव", "गंभीर सूखा", "कीट / रोग का प्रकोप", "ओलावृष्टि / चक्रवात"],
                "te": ["వరద / నీరు నిలవడం", "తీవ్ర కరువు", "తెగుళ్లు / పురుగుల దాడి", "వడగళ్ల వాన / తుఫాను"]
            },
            "crop_name": {
                "en": ["Paddy / Rice", "Tomato", "Cotton", "Sugarcane", "Chilli"],
                "ta": ["நெல் (Paddy)", "தக்காளி (Tomato)", "பருத்தி (Cotton)", "கரும்பு (Sugarcane)", "மிளகாய் (Chilli)"],
                "hi": ["धान / चावल", "टमाटर", "कपास", "गन्ना", "मिर्च"],
                "te": ["వరి / వరిధాన్యం", "టమోటా", "పత్తి", "చెరకు", "మిరప"]
            },
            "damage_percentage": {
                "en": ["20% to 33% (Minor)", "33% to 50% (State Subsidy Eligible)", "50% to 75% (Severe)", "Above 75% (Total Loss)"],
                "ta": ["20% முதல் 33% (குறைவு)", "33% முதல் 50% (இழப்பீடு தகுதி)", "50% முதல் 75% (கடுமையானது)", "75% க்கு மேல் (முழு சேதம்)"],
                "hi": ["20% से 33% (मामूली)", "33% से 50% (राहत पात्र)", "50% से 75% (गंभीर)", "75% से अधिक (कुल हानि)"],
                "te": ["20% నుండి 33% (స్వల్పం)", "33% నుండి 50% (సహాయ అర్హత)", "50% నుండి 75% (తీవ్రమైన)", "75% పైగా (పూర్తి నష్టం)"]
            },
            "claim_action": {
                "en": ["Apply for PMFBY Insurance Claim", "Apply for State Disaster Relief", "Check Guidelines First"],
                "ta": ["PMFBY காப்பீட்டுக்கு விண்ணப்பிக்கவும்", "மாநில பேரிடர் நிவாரணத்துக்கு விண்ணப்பிக்கவும்", "விதிமுறைகளை பார்க்கவும்"],
                "hi": ["PMFBY फसल बीमा दावा करें", "राज्य आपदा राहत हेतु आवेदन करें", "पहले दिशानिर्देश देखें"],
                "te": ["PMFBY పంట బీమా క్లెయిమ్ చేయండి", "రాష్ట్ర విపత్తు సహాయం కోసం దరఖాస్తు చేయండి", "ముందుగా నిబంధనలు చూడండి"]
            }
        }
    },
    "kcc_loan_relief": {
        "steps": ["loan_status", "bank_name", "relief_type"],
        "questions": {
            "loan_status": {
                "en": "Do you have an active Kisan Credit Card (KCC) agricultural loan?",
                "ta": "உங்களிடம் செயலில் உள்ள கிசான் கிரெடிட் கார்டு (KCC) கடன் உள்ளதா?",
                "hi": "क्या आपके पास सक्रिय किसान क्रेडिट कार्ड (KCC) ऋण है?",
                "te": "మీకు యాక్టివ్ కిసాన్ క్రెడిట్ కార్డ్ (KCC) రుణం ఉందా?"
            },
            "bank_name": {
                "en": "Which bank or cooperative issued your KCC loan?",
                "ta": "எந்த வங்கி அல்லது கூட்டுறவு சங்கம் உங்களுக்கு KCC கடன் வழங்கியது?",
                "hi": "किस बैंक या सहकारी संस्था ने आपका KCC ऋण जारी किया है?",
                "te": "మీకు KCC రుణం ఇచ్చిన బ్యాంకు లేదా సహకార సంఘం ఏది?"
            },
            "relief_type": {
                "en": "What assistance do you require for your KCC loan?",
                "ta": "உங்கள் KCC கடனுக்கு என்ன வகையான உதவி தேவைப்படுகிறது?",
                "hi": "आपको अपने KCC ऋण के लिए किस प्रकार की राहत चाहिए?",
                "te": "మీ KCC రుణానికి ఎలాంటి సహాయం కావాలి?"
            }
        },
        "options": {
            "loan_status": {
                "en": ["Yes, Active KCC Loan", "Loan Under Repayment Pressure", "Applying for New KCC"],
                "ta": ["ஆம், நடப்பு KCC கடன் உள்ளது", "திருப்பியடைப்பதில் சிரமம் உள்ளது", "புதிய KCC விண்ணப்பிக்க விரும்புகிறேன்"],
                "hi": ["हां, सक्रिय KCC ऋण है", "ऋण चुकाने में कठिनाई है", "नया KCC आवेदन करना है"],
                "te": ["అవును, KCC రుణం ఉంది", "తిరిగి చెల్లించడంలో ఇబ్బంది ఉంది", "కొత్త KCC కోసం దరఖాస్తు చేస్తాను"]
            },
            "bank_name": {
                "en": ["State Bank of India (SBI)", "Canara Bank", "Primary Agri Co-op (PACCS)", "Indian Overseas Bank"],
                "ta": ["ஸ்டேட் பாங்க் ஆஃப் இந்தியா (SBI)", "கனரா வங்கி", "தொடக்க வேளாண் கூட்டுறவு சங்கம்", "இந்தியன் ஓவர்சீஸ் வங்கி"],
                "hi": ["भारतीय स्टेट बैंक (SBI)", "केनरा बैंक", "प्राथमिक कृषि सहकारी बैंक (PACCS)", "इंडियन ओवरसीज बैंक"],
                "te": ["స్టేట్ బ్యాంక్ ఆఫ్ ఇండియా (SBI)", "కెనరా బ్యాంక్", "వ్యవసాయ సహకార సంఘం (PACCS)", "ఇండియన్ ఓవర్సీస్ బ్యాంక్"]
            },
            "relief_type": {
                "en": ["Loan Restructuring (Disaster Clause)", "Tenure Extension (Moratorium)", "Interest Subvention (3% Incentive)"],
                "ta": ["கடன் மறுசீரமைப்பு (பேரிடர் பிரிவு)", "தவணைக்கால நீட்டிப்பு", "வட்டி மானிய சலுகை (3%)"],
                "hi": ["ऋण पुनर्गठन (आपदा राहत)", "पुनर्भुगतान अवधि विस्तार", "ब्याज अनुदान सहायता (3%)"],
                "te": ["రుణ పునర్వ్యవస్థీకరణ (విపత్తు నిబంధన)", "కాలపరిమితి పెంపుదల", "వడ్డీ రాయితీ ప్రయోజనం (3%)"]
            }
        }
    },
    "pm_kisan_income": {
        "steps": ["registration_status", "land_holding", "assistance_action"],
        "questions": {
            "registration_status": {
                "en": "What is your PM-KISAN ₹6,000 annual installment status?",
                "ta": "உங்கள் PM-KISAN ₹6,000 ஆண்டு தவணை நிலை என்ன?",
                "hi": "आपकी PM-KISAN ₹6,000 वार्षिक सहायता की वर्तमान स्थिति क्या है?",
                "te": "మీ PM-KISAN ₹6,000 వార్షిక వాయిదా ప్రస్తుత స్థితి ఏమిటి?"
            },
            "land_holding": {
                "en": "What is your cultivable agricultural landholding?",
                "ta": "உங்களிடம் உள்ள விவசாய விளைநிலத்தின் அளவு எவ்வளவு?",
                "hi": "आपके पास कितनी कृषि योग्य भूमि है?",
                "te": "మీ వద్ద ఎంత వ్యవసాయ భూమి ఉంది?"
            },
            "assistance_action": {
                "en": "How would you like to proceed with PM-KISAN support?",
                "ta": "PM-KISAN உதவிக்கு எவ்வாறு தொடர விரும்புகிறீர்கள்?",
                "hi": "PM-KISAN सहायता के लिए आप कैसे आगे बढ़ना चाहते हैं?",
                "te": "PM-KISAN సహాయం కోసం మీరు ఎలా ముందుకు వెళ్లాలనుకుంటున్నారు?"
            }
        },
        "options": {
            "registration_status": {
                "en": ["Receiving Installments Regularly", "Installment Stopped / e-KYC Pending", "New Registration Required"],
                "ta": ["தவணை பணம் வருகிறது", "தவணை நின்றது / e-KYC நிலுவை", "புதிய பதிவு செய்ய வேண்டும்"],
                "hi": ["किस्त नियमित मिल रही है", "किस्त रुक गई है / e-KYC लंबित", "नया पंजीकरण कराना है"],
                "te": ["వాయిదాలు అందుతున్నాయి", "వాయిదా ఆగింది / e-KYC పెండింగ్", "కొత్త రిజిస్ట్రేషన్ కావాలి"]
            },
            "land_holding": {
                "en": ["Marginal Farmer (Below 2.5 Acres)", "Small Farmer (2.5 to 5 Acres)", "Medium / Semi-medium (Above 5 Acres)"],
                "ta": ["சிறு விவசாயி (2.5 ஏக்கருக்கு கீழ்)", "குறு விவசாயி (2.5 - 5 ஏக்கர்)", "நடுத்தர விவசாயி (5 ஏக்கருக்கு மேல்)"],
                "hi": ["सीमांत किसान (2.5 एकड़ से कम)", "लघु किसान (2.5 से 5 एकड़)", "मध्यम किसान (5 एकड़ से अधिक)"],
                "te": ["చిన్న రైతు (2.5 ఎకరాల కంటే తక్కువ)", "సన్నకారు రైతు (2.5 నుండి 5 ఎకరాలు)", "మధ్యతరహా రైతు (5 ఎకరాల కంటే ఎక్కువ)"]
            },
            "assistance_action": {
                "en": ["Check e-KYC & Aadhaar Seeding", "Check Installment Transfer Status", "Apply for Fresh Registration"],
                "ta": ["e-KYC மற்றும் ஆதார் இணைப்பு சரிபார்க்க", "தவணை பணப் பரிமாற்ற நிலை பார்க்க", "புதிய பதிவுக்கு விண்ணப்பிக்க"],
                "hi": ["e-KYC और आधार सीडिंग जांचें", "किस्त ट्रांसफर स्थिति जांचें", "नए पंजीकरण के लिए आवेदन करें"],
                "te": ["e-KYC మరియు ఆధార్ సీడింగ్ తనిఖీ చేయండి", "వాయిదా బదిలీ స్థితిని తనిఖీ చేయండి", "కొత్త రిజిస్ట్రేషన్ కోసం దరఖాస్తు చేయండి"]
            }
        }
    }
}

# ==============================================================================
# OFFLINE CERTIFIED DOMAIN KNOWLEDGE BASE
# ==============================================================================
OFFLINE_MULTILINGUAL_KNOWLEDGE = {
    "crop_recommendation": {
        "en": "For optimal yield in your agro-climatic zone, conduct pre-sowing soil testing (N-P-K & organic carbon). Ensure certified seed selection (e.g., CO 51 for paddy, CO 86032 for sugarcane), maintain 15-20% seed treatment with bio-fertilizers (Azospirillum & Phosphobacteria), and employ drip fertigation for high water efficiency.",
        "ta": "உங்கள் வட்டாரத்தில் அதிக மகசூல் பெற, விதைப்புக்கு முன் மண் பரிசோதனை (தழை-மணி-சாம்பல் சத்து) செய்யவும். சான்றளிக்கப்பட்ட விதைகளைத் தேர்வு செய்யவும் (எ.கா. நெல்லுக்கு கோ 51, கரும்புக்கு கோ 86032), அசோஸ்பைரில்லம் மற்றும் பாஸ்போபாக்டீரியா மூலம் விதை நேர்த்தி செய்யவும்.",
        "hi": "अपनी कृषि-जलवायु क्षेत्र में अधिकतम उपज के लिए बुवाई से पहले मिट्टी की जांच (N-P-K और कार्बन) कराएं। प्रमाणित बीजों का चयन करें (जैसे धान के लिए CO 51), जैव-उर्वरकों (एज़ोस्पिरिलम और फॉस्फोबैक्टीरिया) से 15-20% बीज उपचार करें और टपक सिंचाई का उपयोग करें।",
        "te": "మీ వ్యవసాయ-వాతావరణ మండలంలో గరిష్ట దిగుబడి కోసం విత్తనాలకు ముందు నేల పరీక్ష చేయించండి. ధృవీకరించబడిన విత్తనాలను ఎంచుకోండి, బయో-ఎరువులతో విత్తన శుద్ధి చేయండి మరియు అధిక నీటి సామర్థ్యం కోసం బిందు సేద్యం (డ్రిప్) ఉపయోగించండి."
    },
    "crop_loss_benefit": {
        "en": "Under Pradhan Mantri Fasal Bima Yojana (PMFBY), crop loss caused by unseasonal rains, drought, flood, pests, or hailstorms must be intimated within 72 hours via the Crop Insurance App, Toll-free 1800-180-1551, or your local Agriculture Extension Officer with geo-tagged photographic evidence.",
        "ta": "பிரதம மந்திரி பயிர் காப்பீட்டுத் திட்டத்தின் (PMFBY) கீழ், பருவம் தவறிய மழை, வறட்சி, வெள்ளம் அல்லது பூச்சித் தாக்குதலால் பயிர் சேதமடைந்தால், 72 மணி நேரத்திற்குள் பயிர் காப்பீட்டுச் செயலி (Crop Insurance App), கட்டணமில்லா எண் 1800-180-1551 அல்லது வட்டார வேளாண் அலுவலகத்தில் புகைப்பட ஆதாரங்களுடன் தெரிவிக்க வேண்டும்.",
        "hi": "प्रधानमंत्री फसल बीमा योजना (PMFBY) के तहत बेमौसम बारिश, सूखा, बाढ़, कीट प्रकोप या ओलावृष्टि से हुए नुकसान की सूचना 72 घंटे के भीतर क्रॉप इंश्योरेंस ऐप, टोल-फ्री 1800-180-1551 या कृषि अधिकारी को जियो-टैग्ड फोटो के साथ दर्ज कराएं।",
        "te": "ప్రధాన మంత్రి ఫసల్ బీమా యోజన (PMFBY) క్రింద, అకాల వర్షాలు, కరువు, వరదలు లేదా తెగుళ్ల వల్ల పంట నష్టం జరిగితే 72 గంటల్లోగా క్రాప్ ఇన్సూరెన్స్ యాప్, టోల్ ఫ్రీ 1800-180-1551 లేదా స్థానిక వ్యవసాయ అధికారికి ఫోటో ఆధారాలతో సమాచారం అందించాలి."
    },
    "kcc_loan_relief": {
        "en": "Under RBI and NABARD guidelines for calamity relief, affected farmers with active Kisan Credit Card (KCC) loans are eligible for conversion of short-term crop loans into medium-term loans (3 to 5 years tenure) with a 1-year moratorium on repayments. A 3% prompt repayment incentive also applies.",
        "ta": "இயற்கை பேரிடர் நிவாரணத்திற்கான ரிசர்வ் வங்கி மற்றும் நபார்டு வழிகாட்டுதலின்படி, கேசிசி (KCC) பயிர்க்கடன் பெற்றுள்ள விவசாயிகள் தங்களின் குறுகிய காலக் கடனை 1 ஆண்டு கால அவகாசத்துடன் 3 முதல் 5 ஆண்டுகள் வரை நடுத்தரக் கடனாக மறுசீரமைத்துக் கொள்ளலாம். மேலும் 3% வட்டி மானியமும் கிடைக்கும்.",
        "hi": "आरबीआई और नाबार्ड के आपदा राहत दिशानिर्देशों के तहत केसीसी (KCC) ऋणधारक किसान अपने अल्पकालिक फसली ऋण को 3 से 5 साल की अवधि के लिए पुनर्गठित करवा सकते हैं, जिसमें 1 साल की मोहलत शामिल है। समय पर भुगतान करने पर 3% अतिरिक्त ब्याज छूट मिलती है।",
        "te": "RBI మరియు నాబార్డ్ నిబంధనల ప్రకారం, ప్రకృతి వైపరీత్యాల వల్ల నష్టపోయిన రైతులు తమ స్వల్పకాలిక KCC పంట రుణాన్ని 3 నుండి 5 సంవత్సరాల కాలపరిమితితో మధ్యకాలిక రుణంగా మార్చుకోవచ్చు. సకాలంలో చెల్లిస్తే 3% వడ్డీ రాయితీ లభిస్తుంది."
    },
    "pm_kisan_income": {
        "en": "PM-KISAN provides ₹6,000 per year directly to eligible landholding farmers in three 4-monthly installments of ₹2,000 directly via DBT into Aadhaar-seeded bank accounts. If an installment is delayed, complete your e-KYC on pmkisan.gov.in and verify land seeding with your Village Administrative Officer.",
        "ta": "PM-KISAN திட்டத்தின் கீழ் தகுதியான விவசாயிகளுக்கு ஆண்டுக்கு ₹6,000 நிதி உதவி, நான்கு மாதங்களுக்கு ஒருமுறை ₹2,000 வீதம் 3 தவணைகளாக நேரடியாக ஆதார் இணைக்கப்பட்ட வங்கிக் கணக்கில் செலுத்தப்படுகிறது. தவணை தாமதமானால், pmkisan.gov.in இல் e-KYC முடித்து நிலப் பதிவை சரிபார்க்கவும்.",
        "hi": "पीएम-किसान योजना के तहत पात्र किसानों को ₹6,000 प्रति वर्ष 3 समान किश्तों में (प्रत्येक ₹2,000) सीधे आधार-लिंक्ड बैंक खाते में DBT द्वारा भेजे जाते हैं। यदि किस्त रुकी हुई है, तो pmkisan.gov.in पर e-KYC और भूमि रिकॉर्ड का सत्यापन कराएं।",
        "te": "PM-KISAN పథకం ద్వారా అర్హులైన రైతులకు సంవత్సరానికి ₹6,000 ఆర్థిక సాయం 3 సమాన వాయిదాలలో (ప్రతి వాయిదా ₹2,000) నేరుగా ఆధార్ సీడెడ్ బ్యాంక్ ఖాతాలో జమ అవుతుంది. వాయిదా ఆలస్యమైతే, pmkisan.gov.in లో e-KYC పూర్తి చేసి భూమి రికార్డులను సరిచూసుకోండి."
    }
}


def detect_user_intent(query):
    """Identifies the agricultural domain / topic and government scheme intent."""
    q = query.lower()

    # Government Benefits / Calamity / Insurance
    if any(k in q for k in ["damage", "loss", "flood", "drought", "rain", "hail", "cyclone", "insurance", "pmfby", "fasal bima", "சேதம்", "நஷ்டம்", "வெள்ளம்", "வறட்சி", "காப்பீடு", "नुकसान", "बाढ़", "सूखा", "बीमा", "నష్టం", "వరద", "కరువు", "బీమా"]):
        return "crop_loss_benefit"

    # KCC Loan
    if any(k in q for k in ["kcc", "loan", "debt", "bank", "interest", "moratorium", "கடன", "வங்கி", "ऋण", "कर्ज", "बैंक", "రుణం", "బ్యాంకు"]):
        return "kcc_loan_relief"

    # PM-KISAN
    if any(k in q for k in ["pmkisan", "pm-kisan", "6000", "installment", "samman nidhi", "கிசான்", "தவணை", "सम्मान निधि", "किस्त", "కిసాన్", "వాయిదా"]):
        return "pm_kisan_income"

    # Crop Recommendation
    if any(k in q for k in ["crop", "grow", "plant", "recommend", "soil", "variety", "பயிர்", "மண்", "விதை", "வகை", "फसल", "मिट्टी", "किस्म", "बोएं", "పంట", "విత్తనం", "నేల"]):
        return "crop_recommendation"

    return "general_agri"

# ==============================================================================
# MAIN CHATBOT PROCESSING PIPELINE
# ==============================================================================
def process_multilingual_chat(message, farmer_profile=None, session_state=None, requested_lang=None, language=None, lang_code=None, conversation_history=None, **kwargs):
    """
    Main conversational agent:
    1. Detects language (English, Tamil, Hindi, Telugu).
    2. Updates context and tracks multi-turn state.
    3. Triggers smart follow-ups one by one with quick selectable options.
    4. Automatically pre-populates benefit applications or module forms when enough data is gathered.
    5. Calls Google Gemini (or robust multilingual domain fallback) to generate answers in native script.
    """
    req_lang = requested_lang or language or lang_code
    session_state = session_state or {}
    message_clean = (message or "").strip()

    # Determine language
    detected_lang = detect_language(message_clean, fallback_lang=req_lang or "en")
    active_lang = req_lang if req_lang in LANG_CODES else detected_lang
    if active_lang not in LANG_CODES:
        active_lang = "en"

    # Reconstruct conversation state from conversation_history if session_state is empty
    if not session_state.get("active_topic") and conversation_history:
        first_user_msg = next((m.get("text", "") for m in conversation_history if m.get("sender") == "user" or m.get("role") == "user"), "")
        first_topic = detect_user_intent(first_user_msg)
        if first_topic:
            session_state["active_topic"] = first_topic
            user_turns = [m.get("text", "") for m in conversation_history if m.get("sender") == "user" or m.get("role") == "user"]
            session_state["step_index"] = len(user_turns)

    # Current conversation state
    current_topic = session_state.get("active_topic")
    current_step_idx = session_state.get("step_index", 0)
    collected_data = session_state.get("collected_data", {})

    # Detect new intent if no active topic or if user changes context
    new_intent = detect_user_intent(message_clean)
    if not current_topic or (new_intent in FOLLOW_UP_DEFINITIONS and new_intent != current_topic and current_step_idx == 0):
        current_topic = new_intent
        current_step_idx = 0
        collected_data = {}

    # Check if this topic has multi-step follow-ups
    if current_topic in FOLLOW_UP_DEFINITIONS:
        flow = FOLLOW_UP_DEFINITIONS[current_topic]
        steps = flow["steps"]

        # If user answered a previous question, record their answer and persist to FarmerProfile
        if current_step_idx > 0 and current_step_idx <= len(steps):
            prev_step = steps[current_step_idx - 1]
            collected_data[prev_step] = message_clean

            # Persistently synchronize collected answers to FarmerProfile in SQLite
            if farmer_profile:
                try:
                    from database import get_db, FarmerProfile
                    db = get_db()
                    fid = getattr(farmer_profile, "farmer_id", None) or getattr(farmer_profile, "profile_id", 1)
                    db_prof = db.query(FarmerProfile).filter(FarmerProfile.farmer_id == fid).first()
                    if db_prof:
                        changed = False
                        if prev_step == "soil_type" and message_clean:
                            db_prof.soil_type = message_clean
                            farmer_profile.soil_type = message_clean
                            changed = True
                        elif prev_step == "water_source" and message_clean:
                            db_prof.water_source = message_clean
                            farmer_profile.water_source = message_clean
                            changed = True
                        elif prev_step == "land_size" and message_clean:
                            m = re.search(r'([\d\.]+)', message_clean)
                            if m:
                                db_prof.land_size_acres = float(m.group(1))
                                farmer_profile.land_size_acres = db_prof.land_size_acres
                                changed = True
                        elif prev_step == "crop_name" and message_clean:
                            curr_crops = db_prof.preferred_crops or ""
                            if message_clean.lower() not in curr_crops.lower():
                                db_prof.preferred_crops = f"{curr_crops}, {message_clean}".strip(", ")
                                farmer_profile.preferred_crops = db_prof.preferred_crops
                                changed = True
                        if changed:
                            db.add(db_prof)
                            db.commit()
                    db.close()
                except Exception as e:
                    print(f"Error syncing profile in chat: {e}")

        # If farmer profile is provided, detect already known profile information to prevent duplicate questions
        if farmer_profile and current_step_idx == 0:
            if current_topic == "crop_recommendation":
                if getattr(farmer_profile, "soil_type", None) and farmer_profile.soil_type != "Unknown":
                    collected_data.setdefault("soil_type", farmer_profile.soil_type)
                if getattr(farmer_profile, "water_source", None):
                    collected_data.setdefault("water_source", farmer_profile.water_source)
                if getattr(farmer_profile, "land_size_acres", 0) and farmer_profile.land_size_acres > 0:
                    collected_data.setdefault("land_size", f"{farmer_profile.land_size_acres} Acres")

        # Skip steps that are already known in collected_data or profile
        while current_step_idx < len(steps) and steps[current_step_idx] in collected_data:
            current_step_idx += 1

        # Check if more follow-up steps remain
        if current_step_idx < len(steps):
            next_step = steps[current_step_idx]
            question_text = flow["questions"][next_step].get(active_lang, flow["questions"][next_step]["en"])
            options_list = flow["options"][next_step].get(active_lang, flow["options"][next_step]["en"])

            new_state = {
                "active_topic": current_topic,
                "step_index": current_step_idx + 1,
                "collected_data": collected_data,
                "language": active_lang
            }

            action_link = None
            action_label = None
            if current_topic == "crop_loss_benefit":
                action_link = "/benefits/insurance-pmfby"
                action_label = "Apply PMFBY Insurance Claim"
            elif current_topic == "kcc_loan_relief":
                action_link = "/benefits/loan-income-relief?sub=kcc"
                action_label = "Apply KCC Loan Relief"
            elif current_topic == "pm_kisan_income":
                action_link = "/benefits/loan-income-relief?sub=pmkisan"
                action_label = "Apply PM-KISAN ₹6,000 Support"
            elif current_topic == "crop_recommendation":
                action_link = "/crop-recommendation"
                action_label = "View AI Crop Recommendation Module"

            action_dict = {
                "url": action_link,
                "label": action_label,
                "text": action_label,
                "data": collected_data
            } if action_link else None

            followup_dict = {
                "step": current_step_idx + 1,
                "field": next_step,
                "question": question_text,
                "options": options_list
            }

            return {
                "reply": question_text,
                "language": active_lang,
                "detected_language": active_lang,
                "language_name": LANG_CODES[active_lang]["name"],
                "quick_options": options_list,
                "followup": followup_dict,
                "is_follow_up": True,
                "step": next_step,
                "action": action_dict,
                "action_link": action_link,
                "action_label": action_label,
                "action_data": collected_data,
                "session_state": new_state,
                "source": "SmartFarm 360 Smart Assistant"
            }

        # All steps for this topic collected!
        # Provide targeted recommendation and pre-fill benefit application if applicable
        action_data = None
        action_link = None
        action_label = None

        if current_topic == "crop_loss_benefit":
            app_draft = prepare_benefit_application_draft(farmer_profile, collected_data, scheme_type="pmfby")
            action_link = f"/benefits/insurance-pmfby?app_id={app_draft.get('application_id', '')}" if app_draft else "/benefits/insurance-pmfby"
            labels = {
                "en": "Review & Submit PMFBY Claim Application",
                "ta": "PMFBY இழப்பீட்டு விண்ணப்பத்தை பூர்த்தி செய்யவும்",
                "hi": "PMFBY दावा आवेदन पत्र की समीक्षा व जमा करें",
                "te": "PMFBY క్లెయిమ్ దరఖాస్తును పూర్తి చేయండి"
            }
            action_label = labels.get(active_lang, labels["en"])
            action_data = app_draft

        elif current_topic == "kcc_loan_relief":
            app_draft = prepare_benefit_application_draft(farmer_profile, collected_data, scheme_type="kcc")
            action_link = f"/benefits/loan-income-relief?app_id={app_draft.get('application_id', '')}&sub=kcc" if app_draft else "/benefits/loan-income-relief?sub=kcc"
            labels = {
                "en": "Review KCC Loan Restructuring Request",
                "ta": "KCC கடன் மறுசீரமைப்பு படிவத்தை பார்க்கவும்",
                "hi": "KCC ऋण पुनर्गठन आवेदन देखें",
                "te": "KCC రుణ పునర్వ్యవస్థీకరణ దరఖాస్తు చూడండి"
            }
            action_label = labels.get(active_lang, labels["en"])
            action_data = app_draft

        elif current_topic == "pm_kisan_income":
            app_draft = prepare_benefit_application_draft(farmer_profile, collected_data, scheme_type="pm_kisan")
            action_link = f"/benefits/loan-income-relief?app_id={app_draft.get('application_id', '')}&sub=pmkisan" if app_draft else "/benefits/loan-income-relief?sub=pmkisan"
            labels = {
                "en": "Review PM-KISAN ₹6,000 Assistance Form",
                "ta": "PM-KISAN ₹6,000 உதவி படிவத்தை பார்க்கவும்",
                "hi": "PM-KISAN ₹6,000 सहायता फॉर्म देखें",
                "te": "PM-KISAN ₹6,000 సహాయ దరఖాస్తు చూడండి"
            }
            action_label = labels.get(active_lang, labels["en"])
            action_data = app_draft

        elif current_topic == "crop_recommendation":
            action_link = "/crop-recommendation"
            labels = {
                "en": "View AI Crop Recommendation Module",
                "ta": "பயிர் பரிந்துரை பக்கத்திற்கு செல்லவும்",
                "hi": "फसल अनुशंसा मॉड्यूल देखें",
                "te": "పంట సిఫార్సు మాడ్యూల్ చూడండి"
            }
            action_label = labels.get(active_lang, labels["en"])

        # Generate targeted final answer in farmer's language
        final_answer = generate_targeted_multilingual_answer(
            topic=current_topic,
            collected_data=collected_data,
            farmer_profile=farmer_profile,
            lang=active_lang,
            original_query=message_clean
        )

        # Reset flow state
        new_state = {
            "active_topic": None,
            "step_index": 0,
            "collected_data": {},
            "language": active_lang
        }

        action_dict = {
            "url": action_link,
            "label": action_label,
            "data": action_data
        } if action_link else None

        return {
            "reply": final_answer["text"],
            "language": active_lang,
            "detected_language": active_lang,
            "language_name": LANG_CODES[active_lang]["name"],
            "quick_options": [],
            "followup": None,
            "is_follow_up": False,
            "action": action_dict,
            "action_link": action_link,
            "action_label": action_label,
            "action_data": action_data,
            "session_state": new_state,
            "source": final_answer.get("source", "SmartFarm 360 AI")
        }

    # General / Open inquiry: Query Gemini with Multilingual Farmer Context & Conversation History
    gen_answer = query_multilingual_gemini(message_clean, farmer_profile, active_lang, conversation_history=conversation_history)
    gen_action_link = gen_answer.get("action_link")
    gen_action_dict = {
        "url": gen_action_link,
        "label": gen_answer.get("action_label"),
        "data": None
    } if gen_action_link else None

    return {
        "reply": gen_answer["text"],
        "language": active_lang,
        "detected_language": active_lang,
        "language_name": LANG_CODES[active_lang]["name"],
        "quick_options": gen_answer.get("quick_options", []),
        "followup": None,
        "is_follow_up": False,
        "action": gen_action_dict,
        "action_link": gen_action_link,
        "action_label": gen_answer.get("action_label"),
        "session_state": {"active_topic": None, "step_index": 0, "collected_data": {}, "language": active_lang},
        "source": gen_answer.get("source", "Google Gemini AI")
    }

# ==============================================================================
# BENEFIT APPLICATION DRAFT GENERATOR
# ==============================================================================
def prepare_benefit_application_draft(profile, collected_data, scheme_type="pmfby"):
    """Creates or updates a persistent draft in SQLite for the farmer."""
    try:
        from database import get_db, BenefitApplication, ApplicationStatusHistory
        db = get_db()
        farmer_id = profile.farmer_id if profile else 1
        applicant_name = profile.full_name if profile else "Muthuvel Ramasamy"
        phone = profile.phone if profile else "9842100001"
        village = profile.village if profile else "Pollachi North"
        district = profile.district if profile else "Coimbatore"
        state = profile.state if profile else "Tamil Nadu"
        land_size = profile.land_size_acres if profile else 4.5

        year = datetime.now().year
        import random
        rnd = random.randint(1000, 9999)
        ref_prefix = {
            "pmfby": "PMFBY",
            "disaster_relief": "DRF",
            "kcc": "KCC",
            "pm_kisan": "PMK"
        }.get(scheme_type, "BEN")
        ref_num = f"SF360-{ref_prefix}-{year}-{rnd}"

        scheme_names = {
            "pmfby": "Pradhan Mantri Fasal Bima Yojana (PMFBY)",
            "disaster_relief": "State Disaster Relief & Input Subsidy",
            "kcc": "Kisan Credit Card (KCC) Loan Restructuring",
            "pm_kisan": "PM-KISAN Samman Nidhi Income Support"
        }

        portal_urls = {
            "pmfby": "https://pmfby.gov.in",
            "disaster_relief": "https://agricoop.nic.in",
            "kcc": "https://www.rbi.org.in",
            "pm_kisan": "https://pmkisan.gov.in"
        }

        # Parse collected data
        crop = collected_data.get("crop_name", "Tomato")
        calamity = collected_data.get("calamity_type", "Flood / Waterlogging")
        damage_pct_str = collected_data.get("damage_percentage", "50%")
        damage_pct = 50.0
        try:
            m = re.search(r'(\d+)', damage_pct_str)
            if m:
                damage_pct = float(m.group(1))
        except Exception:
            pass

        app = BenefitApplication(
            reference_number=ref_num,
            farmer_id=farmer_id,
            scheme_type=scheme_type,
            scheme_name=scheme_names.get(scheme_type, "Government Agricultural Scheme"),
            applicant_name=applicant_name,
            phone=phone,
            aadhaar_masked="XXXX-XXXX-4912",
            state=state,
            district=district,
            village=village,
            land_size_acres=land_size,
            ownership_type=profile.ownership_type if profile else "Owned",
            crop_name=crop,
            crop_variety="Standard Hybrid",
            damage_date=datetime.now().strftime("%Y-%m-%d"),
            damage_reason=calamity,
            damage_percentage=damage_pct,
            affected_area_acres=min(land_size, 2.0),
            estimated_loss_inr=damage_pct * 1000.0,
            bank_name="State Bank of India",
            account_number_masked="XXXXXX3821",
            ifsc_code="SBIN0001248",
            branch_name=f"{district} Agri Branch",
            status="Draft",
            government_portal_url=portal_urls.get(scheme_type, "https://pmfby.gov.in"),
            official_remarks="Draft initialized via SmartFarm 360 AI Assistant. Ready for farmer review.",
            documents_json=json.dumps([]),
            form_data_json=json.dumps(collected_data),
            submission_date=datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        )
        db.add(app)
        db.commit()

        # Audit history
        hist = ApplicationStatusHistory(
            application_id=app.application_id,
            previous_status="None",
            new_status="Draft",
            notes="Application draft prepared from interactive chatbot conversation.",
            changed_by="Chatbot AI"
        )
        db.add(hist)
        db.commit()

        return {
            "application_id": app.application_id,
            "reference_number": ref_num,
            "scheme_name": app.scheme_name,
            "status": "Draft"
        }
    except Exception as e:
        print(f"Error preparing draft application: {e}")
        return {}

# ==============================================================================
# TARGETED SYNTHESIS (GEMINI OR NATIVE DOMAIN FALLBACK)
# ==============================================================================
def generate_targeted_multilingual_answer(topic, collected_data, farmer_profile, lang, original_query):
    """Generates comprehensive agronomic conclusion using collected variables."""
    # Attempt Gemini API first with full farmer context
    prompt = f"""
You are SmartFarm 360's certified Agricultural AI for Indian farmers.
Language: Answer strictly in native {LANG_CODES.get(lang, {}).get('name', 'English')} script ({LANG_CODES.get(lang, {}).get('native', '')}).
Topic: {topic}
Farmer Information Collected:
{json.dumps(collected_data, ensure_ascii=False, indent=2)}

Farmer Profile:
Location: {farmer_profile.village if farmer_profile else 'Pollachi'}, {farmer_profile.district if farmer_profile else 'Coimbatore'}, {farmer_profile.state if farmer_profile else 'Tamil Nadu'}
Land: {farmer_profile.land_size_acres if farmer_profile else 4.5} Acres, Soil: {farmer_profile.soil_type if farmer_profile else 'Red Loam'}

Provide a clear, practical, farmer-friendly summary and recommendations. Include specific varieties, agronomic steps, or scheme guidelines. Avoid chemical dosage guarantees.
"""
    gemini_res = call_gemini_raw(prompt)
    if gemini_res:
        return {"text": gemini_res, "source": "Google Gemini 3.5 AI"}

    # Fallback to authentic multilingual domain database
    fb_dict = OFFLINE_MULTILINGUAL_KNOWLEDGE.get(topic, OFFLINE_MULTILINGUAL_KNOWLEDGE["crop_recommendation"])
    fb_text = fb_dict.get(lang, fb_dict["en"])
    return {"text": fb_text, "source": "SmartFarm 360 Certified Knowledge Base"}

def query_multilingual_gemini(query, farmer_profile, lang, conversation_history=None):
    """Direct inquiry to Gemini with language instruction, conversation history, and fallback."""
    lang_info = LANG_CODES.get(lang, LANG_CODES["en"])
    
    # Format dialogue history turns if provided
    history_context = ""
    if conversation_history:
        turns = []
        for turn in conversation_history[-6:]:
            role = "Farmer" if (turn.get("role") == "user" or turn.get("sender") == "user") else "Agricultural Advisor"
            text = (turn.get("text") or turn.get("message_text") or "").strip()
            if text:
                turns.append(f"{role}: {text}")
        if turns:
            history_context = "Recent Conversation History:\n" + "\n".join(turns) + "\n\n"

    prompt = f"""
You are SmartFarm 360's certified Agricultural AI Assistant for Indian farmers.
Language: Respond entirely in native {lang_info['name']} ({lang_info['native']}) script using natural, respectful agricultural phrasing.
Do not repeat yourself or provide generic filler. Be specific, actionable, and practical.

{history_context}Farmer Profile:
- Name: {farmer_profile.full_name if farmer_profile else 'Farmer'}
- Village & District: {farmer_profile.village if farmer_profile else 'Pollachi'}, {farmer_profile.district if farmer_profile else 'Coimbatore'}
- Land Size: {farmer_profile.land_size_acres if farmer_profile else 4.5} Acres
- Soil: {farmer_profile.soil_type if farmer_profile else 'Red Sandy Loam'}
- Water Source: {farmer_profile.water_source if farmer_profile else 'Borewell & Drip'}
- Preferred Crops: {farmer_profile.preferred_crops if farmer_profile else 'Tomato, Paddy'}

Farmer's Question: {query}

Provide a helpful, practical, actionable agricultural answer. If discussing pest or disease, prioritize integrated pest management (IPM) and bio-inputs.
"""
    gemini_res = call_gemini_raw(prompt)
    if gemini_res:
        return {"text": gemini_res, "source": "Google Gemini 3.5 AI"}

    # Offline domain fallback
    for topic, text_map in OFFLINE_MULTILINGUAL_KNOWLEDGE.items():
        if topic in query.lower():
            return {"text": text_map.get(lang, text_map["en"]), "source": "SmartFarm 360 Certified Advisory"}

    defaults = {
        "en": "SmartFarm 360 Advisory: For healthy crop cultivation, ensure regular soil testing, maintain moisture at root zones via drip irrigation, and use neem bio-pesticides for initial pest control. You can also explore our 8 specialized modules above for precise guidance.",
        "ta": "SmartFarm 360 வேளாண் ஆலோசனை: உங்கள் பயிர்களின் ஆரோக்கியத்திற்கு, வழக்கமான மண் பரிசோதனை செய்யுங்கள், சொட்டுநீர் மூலம் வேர் பகுதியில் ஈரப்பதத்தை சீராக பராமரியுங்கள் மற்றும் ஆரம்ப பூச்சி கட்டுப்பாட்டிற்கு வேப்ப எண்ணெய் மருந்துகளை பயன்படுத்துங்கள். மேலும் துல்லியமான தகவல்களுக்கு மேலே உள்ள 8 சிறப்பு பிரிவுகளை பயன்படுத்தலாம்.",
        "hi": "SmartFarm 360 कृषि सलाह: स्वस्थ फसल उत्पादन के लिए मिट्टी की नियमित जांच करवाएं, ड्रिप सिंचाई से नमी बनाए रखें और कीट नियंत्रण के लिए नीम आधारित जैविक कीटनाशकों का प्रयोग करें। सटीक मार्गदर्शन के लिए ऊपर दिए गए 8 विशेष मॉड्यूल का उपयोग करें।",
        "te": "SmartFarm 360 వ్యవసాయ సలహా: పంటల ఆరోగ్యకరమైన ఎదుగుదలకు క్రమం తప్పకుండా నేల పరీక్ష చేయించుకోండి, డ్రిప్ పద్ధతి ద్వారా తేమను నిర్వహించండి మరియు తెగుళ్ల నివారణకు వేప ఆధారిత మందులను వాడండి. ఖచ్చితమైన సమాచారం కోసం పైనున్న 8 మాడ్యూళ్లను చూడండి."
    }
    return {"text": defaults.get(lang, defaults["en"]), "source": "SmartFarm 360 Certified Advisory"}

def call_gemini_raw(prompt):
    """Raw invocation of Google GenAI SDK with graceful fallbacks."""
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        try:
            from config import Config
            api_key = Config.GEMINI_API_KEY
        except Exception:
            pass

    if not api_key:
        return None

    configured_model = os.environ.get("GEMINI_MODEL", "gemini-3.5-flash")
    try:
        from google import genai
        client = genai.Client(api_key=api_key, http_options={'api_version': 'v1beta'})
        resp = None
        try:
            resp = client.models.generate_content(
                model=configured_model,
                contents=prompt
            )
        except Exception:
            if configured_model != "gemini-3.5-flash-lite":
                try:
                    resp = client.models.generate_content(
                        model="gemini-3.5-flash-lite",
                        contents=prompt
                    )
                except Exception:
                    resp = None
        if resp and resp.text:
            return resp.text.strip()
    except Exception as e:
        print(f"Gemini raw invocation error: {e}")
    return None
