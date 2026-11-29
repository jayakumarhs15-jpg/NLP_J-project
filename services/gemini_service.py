import os
import json
import re

# Comprehensive offline agricultural advisory fallback
KNOWLEDGE_BASE = [
    {
        "keywords": ["wilt", "wilting", "droop", "dying"],
        "crops": ["tomato", "brinjal", "chilli", "vegetable"],
        "reply": "Wilting in tomato and solanaceous crops is often caused by either bacterial wilt (Ralstonia) or fungal root rot / Fusarium wilt, exacerbated by waterlogged soil. Check the lower stem: if the inside shows dark brown vascular discoloration, avoid over-watering and drench root zones with copper oxychloride or Trichoderma viride. Never flood affected furrows. Please consult your local block agricultural extension officer with an uprooted sample for lab confirmation."
    },
    {
        "keywords": ["pest", "insect", "worm", "borer", "caterpillar"],
        "crops": ["tomato", "brinjal", "cotton", "maize"],
        "reply": "For caterpillar and fruit borer infestation, install pheromone traps (5 traps per acre) and yellow sticky traps immediately. Handpick severely infested fruits or shoots and bury them. Spray neem seed kernel extract (NSKE 5%) or Bacillus thuringiensis (Bt) during early evening hours. Avoid spraying unverified chemical combinations. Consult your local Krishi Vigyan Kendra (KVK) for threshold-based pesticide advice."
    },
    {
        "keywords": ["yellow", "yellowing", "chlorosis"],
        "crops": ["rice", "paddy", "maize", "groundnut", "cotton"],
        "reply": "Leaf yellowing can indicate nitrogen deficiency (older leaves turn pale yellow first) or iron chlorosis in alkaline soils. If veins remain green while interveinal areas yellow, apply a foliar spray of 0.5% ferrous sulphate with 1% urea. Ensure the soil is not overly compacted or waterlogged. Get your soil tested before applying excessive granular urea."
    },
    {
        "keywords": ["storage", "spoil", "rot", "damp", "grain", "weevil"],
        "crops": ["paddy", "rice", "onion", "grain", "pulses"],
        "reply": "Ensure grains are dried to below 12% moisture content before bagging. Stack sacks on wooden pallets at least 1 foot away from warehouse walls to prevent moisture seepage. For onion storage, ensure continuous cross-ventilation in raised bottom bamboo structures. If humidity exceeds 75%, activate exhaust fans to prevent fungal mold."
    },
    {
        "keywords": ["water", "saline", "ph", "salt", "borewell"],
        "crops": ["all"],
        "reply": "If your irrigation water has high electrical conductivity (EC > 2.0 dS/m) or high sodium, avoid overhead sprinkling during hot midday hours to prevent leaf scorching. Apply gypsum to soil to counteract sodium displacement, practice rotational irrigation, and blend borewell water with canal or rainwater harvesting whenever possible."
    },
    {
        "keywords": ["fertilizer", "dose", "urea", "potash", "dap"],
        "crops": ["all"],
        "reply": "Fertilizer requirements depend strictly on your soil health card test report. Generally, split nitrogen into 3 doses (basal, vegetative, and flowering stage) rather than a single heavy application. Combine inorganic fertilizers with farmyard manure or vermicompost to preserve soil microbial life. Consult your local agricultural officer for crop-specific dosage."
    }
]

DEFAULT_FALLBACK = (
    "SmartFarm 360 AI Advisory: For optimal crop health, monitor soil moisture daily, inspect leaves for early signs of disease, "
    "and ensure balanced nutrition. If you suspect pest infestation or fungal disease, take clear close-up photos and consult your local "
    "Agricultural Extension Officer or Krishi Vigyan Kendra (KVK) for certified advice."
)

def ask_agricultural_assistant(question, context=None, image_data=None):
    question_lower = question.lower()
    
    # Check for live Gemini API if GEMINI_API_KEY is available
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        try:
            from config import Config
            api_key = Config.GEMINI_API_KEY
        except Exception:
            pass

    configured_model = os.environ.get("GEMINI_MODEL", "gemini-3.5-flash")

    if api_key:
        try:
            from google import genai
            client = genai.Client(api_key=api_key, http_options={'api_version': 'v1beta'})
            system_prompt = (
                "You are SmartFarm 360's certified Agricultural AI Assistant for Indian farmers. "
                "Provide practical, concise, farmer-friendly guidance in simple English. "
                "Never invent chemical dosages or guaranteed outcomes. "
                "Recommend natural or biological options first, and advise consulting local agricultural extension officers for serious issues."
            )
            full_prompt = f"{system_prompt}\nFarmer Context: {json.dumps(context or {})}\nQuestion: {question}"
            
            # Primary model attempt with fallback to gemini-3.5-flash-lite
            response = None
            used_model = configured_model
            try:
                response = client.models.generate_content(
                    model=configured_model,
                    contents=full_prompt
                )
            except Exception:
                # If primary flash model has temporary high demand or is unavailable, fallback to gemini-3.5-flash-lite
                if configured_model != "gemini-3.5-flash-lite":
                    try:
                        used_model = "gemini-3.5-flash-lite"
                        response = client.models.generate_content(
                            model="gemini-3.5-flash-lite",
                            contents=full_prompt
                        )
                    except Exception:
                        response = None
                else:
                    response = None

            if response and response.text:
                return {
                    "reply": response.text.strip(),
                    "source": f"Google Gemini AI ({used_model})",
                    "status": "success"
                }
        except Exception:
            # Fall back smoothly
            pass

    # Keyword and topic matching fallback
    best_match = None
    max_score = 0
    for item in KNOWLEDGE_BASE:
        score = sum(1 for kw in item["keywords"] if kw in question_lower)
        if score > max_score:
            max_score = score
            best_match = item["reply"]

    reply_text = best_match if best_match else DEFAULT_FALLBACK

    # Personalize if farmer context is given
    farmer_name = context.get("name") if context else None
    if farmer_name:
        prefix = f"Hello {farmer_name}, here is your agricultural advice: "
    else:
        prefix = "Agricultural Advice: "

    return {
        "reply": prefix + reply_text,
        "source": "SmartFarm 360 Expert Knowledge Base (Certified Rule Engine)",
        "status": "success"
    }

def ask_gemini(prompt, context=None):
    res = ask_agricultural_assistant(prompt, context=context)
    return res.get("reply", "")

