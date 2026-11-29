# MASTER DEVELOPMENT PROMPT: SMARTFARM 360 – AI-POWERED INTEGRATED AGRICULTURAL INTELLIGENCE PLATFORM (ENGLISH-ONLY, v2)

Act as a senior full-stack developer, agricultural technology specialist, AI/ML engineer, senior UI/UX designer, database architect and IoT integration engineer.

Extend the existing **SmartFarm 360** project into a complete, responsive, full-stack agricultural application. It must help Indian farmers manage agricultural problems through **eight integrated service modules**, an AI chatbot, a working voice assistant, image-based assistance and a centralized decision-support engine.

The application is **English only**. Do NOT build any multilingual or i18n system, language selector, translation dictionary or translation API. All text, reports, notifications, chatbot replies and voice interaction are in simple, farmer-friendly English (plain words, short sentences, no jargon).

---

## 0. WHAT WAS WRONG BEFORE (FIX ALL OF THESE)

1. **Language switching was broken.** Remove multilingual support entirely. English only.
2. **Voice assistant did not work.** Rebuild it with the specification in Section 6 and pass the voice test checklist.
3. **Services did not work.** Every service must pass the "Definition of Working" in Section 3.
4. **UI lacked depth and polish.** Rebuild the interface using the visual system in Section 2, with layered depth, rich imagery and an attractive dashboard.
5. **Crop and service images were weak.** Generate distinct, realistic images with Nano Banana (Section 2.6).

---

## 1. CRITICAL DEVELOPMENT RULES

1. First inspect the existing SmartFarm 360 project: structure, dependencies, database schema, routes, existing features and datasets.
2. Preserve all existing functionality, files, folders and datasets. Do not create a replacement project. Do not overwrite existing modules. Integrate into the existing architecture.
3. No placeholder buttons, dead links or non-functional navigation. Every visible button must do something real.
4. Build frontend and backend. Keep business logic on the server, not in frontend JavaScript.
5. Use real datasets from reliable sources where available (TNAU, ICAR, data.gov.in, Kaggle, IMD, FAO). Record source URL, licence, collection date and preprocessing.
6. Where real data is unavailable, generate synthetic data (Section 11). Label it "Demo / Synthetic Data" everywhere it is used. Never present synthetic data, simulated sensor readings or simulated predictions as real observations.
7. Implement validation, error handling, loading states, empty states and friendly error messages on every form and API call.
8. Works on phones, tablets and desktops, and stays usable on low-end phones and slow internet.
9. Use reusable components and maintainable code.
10. Test each feature's real workflow before calling it complete. A page merely existing does not count.
11. After each phase, run the app and show proof that it works (test output, screenshots or logs).

---

## 2. UI/UX DESIGN SYSTEM (BASED ON THE TWO ATTACHED SCREENSHOTS)

### 2.1 Reference usage
Two screenshots are attached:
- **Screenshot A (Kishan Sathi):** light, clean layout. It has a sticky navbar with Login/Sign Up buttons, a full-width hero photo with a headline and CTA buttons, a stats strip under the hero, an About section (image left, text and stat card right), a "Key Features" icon-card row, a "How It Works" step flow, "Services We Provide" image cards, testimonials, a green CTA banner and a dark green footer.
- **Screenshot B (GreenBasket):** dark forest-green theme. It has a big hero with a large headline and a cut-out hero image, an info banner with a person and stat counters, rounded category cards with product images, an offer banner with an image on the right, a "Why Choose Us" feature strip, "Top Picks" cards with image, title and button, a newsletter bar and a multi-column footer.

Use them ONLY as **layout and visual-quality references**. Do not copy branding, text, shopping features, prices, carts or exact designs. The result must be an original, agriculture-focused SmartFarm 360 interface that is **richer, deeper and more polished** than both references.

### 2.2 Visual style: "depth"
The previous UI looked flat. Add depth everywhere:
- Layered sections with overlapping elements (hero image bleeding into the next section, floating cards overlapping the hero bottom edge).
- Multi-layer soft shadows (ambient plus directional), with a lift and slight scale on card hover.
- Gradient backgrounds (deep forest green → emerald → lime accents for the dark theme; mint → white for the light theme).
- Glassmorphism panels (blur and translucent white or green) on the hero and stat cards.
- Rounded corners (16–28px), pill buttons, circular icon badges with gradient fills.
- Subtle decorative leaf and grain shapes in section backgrounds (SVG, low opacity).
- Smooth, tasteful animations: fade-up on scroll, counter animations for stats, card hover lift, image zoom on hover, pulsing voice button. Respect `prefers-reduced-motion`.
- Parallax or slow-zoom effect on the hero image (lightweight CSS only).

### 2.3 Colour palette
- **Dark theme sections (like Screenshot B):** deep forest green `#0B3D1E` / `#0F5B2A`, emerald `#1E8E3E`, lime accent `#8BC53F`, golden-yellow CTA `#F5B700`, white text.
- **Light theme sections (like Screenshot A):** white, mint `#E8F6EE`, pale green `#F2FAF5`, dark green headings `#0B3D1E`.
- **Service card accent colours:** pastel green, mint, soft yellow, sky blue, light peach, lavender. Each service gets its own accent.
- High contrast: body text on light backgrounds ≥ 4.5:1.

### 2.4 Typography
- Headings: **Poppins** (700/800). Body: **Inter** or **Poppins** (400/500). Load from Google Fonts with local fallbacks.
- Body text 17–18px minimum. Buttons 17–18px minimum. Card titles 20px or larger. Section headings 30–40px. Hero headline 44–64px (responsive with `clamp()`).
- No tiny text anywhere. Clear visual hierarchy.

### 2.5 Public landing page (before login)
Build this top to bottom, modelled on Screenshots A and B:

1. **Sticky navbar:** SmartFarm 360 logo, links (Home, Services, Features, How It Works, Help, Contact), Login (outline) and Sign Up (filled green pill). Collapses to a hamburger on mobile.
2. **Hero:** full-width generated hero image (Indian farmer using a phone in a green field at sunrise). Headline "SmartFarm 360 – Your Smart Farming Partner", sub-text, "Get Started" and "Watch Demo / See Services" buttons. A glass card shows the live weather summary. A floating mic button sits in a corner.
3. **Stats strip** overlapping the hero bottom, with icons: "8 Smart Services", "AI Crop Assistant", "Live Weather", "Voice Help". Use truthful labels only. **Do NOT invent numbers like "50K+ farmers" or ratings.** Use real counts from the database or feature labels.
4. **About section:** image left; text and a glass feature card right.
5. **Key Features:** a row or grid of icon cards (Weather Alerts, Crop Damage AI, Labour Match, Storage Alerts, Input Check, Voice Assistant, Reports, Notifications).
6. **How It Works:** 4 steps with icons and arrows (1. Sign Up → 2. Add Your Farm → 3. Choose a Service → 4. Get Clear Advice).
7. **Services We Provide:** the 8 image cards (see 2.7).
8. **Why Choose SmartFarm 360:** dark green strip with 4 feature tiles (Simple to Use, Works on Any Phone, Voice Help, Clear Evidence for Every Advice).
9. **Government Schemes and Help preview:** only if verified data is loaded, with source and last-updated date.
10. **CTA banner:** "Ready to get started?" with a Get Started button.
11. **Footer:** dark green, multi-column (Quick Links, Services, Support, Contact), social icons (no fake links), and a "Demo / Synthetic Data" disclaimer.

Do NOT show fake testimonials, fake farmer counts or fake ratings. If a testimonial section is wanted, label it clearly as sample content or omit it.

### 2.6 Image generation with Nano Banana (Gemini image model)
Generate all key imagery using **Nano Banana (Gemini image generation)** through the Gemini API, with the key stored in an environment variable. Write a script `scripts/generate_images.py` that:
- Reads a prompt list, calls the image model, saves optimised **WebP** (and JPG fallback) to `static/images/`, and generates sensible alt text.
- Produces a consistent photorealistic style: natural lighting, Indian agricultural context, no embedded text, no logos, no watermarks, no distorted hands, faces or machinery.
- Is re-runnable, and skips images that already exist unless `--force` is passed.
- Keeps a fallback to a local placeholder image if generation fails.

**Required images (all distinct):**
1. Hero: Indian farmer holding a smartphone in a green field at sunrise.
2. About section: farmer inspecting crops with a phone.
3. Crop loss inspection: close-up of a damaged crop leaf or field with a farmer examining it.
4. Labour coordination: group of farm workers in a field at work.
5. Storage: harvested grains, onions or tomatoes in a warehouse or storage bags.
6. Inputs: seed packets, fertilizer bags and pesticide bottles on a shop shelf, with no readable text.
7. Waste-to-value: crop residue pile, compost heap or a vermicompost bed.
8. Equipment: tractor being serviced or inspected in a farm yard.
9. Logistics: a pickup truck or lorry loaded with vegetable crates on a rural road.
10. Water quality: hand holding a water sample or testing irrigation water near a canal or borewell.
11. Crop gallery set (used in the Help Centre, chatbot and crop selectors): tomato, rice, wheat, maize, sugarcane, cotton, groundnut, banana, chilli, onion, potato, coconut. One clean image per crop.
12. Weather banner backgrounds: sunny, cloudy, rainy, stormy, dry/hot.

Provide a prompt file (`scripts/image_prompts.json`) with the exact prompts. Use lazy loading, width/height attributes (no layout shift), `srcset` for responsive sizes, descriptive alt text and graceful fallbacks.

### 2.7 Service cards (8 image cards)
Rounded cards in a 2-column mobile grid, 3–4 columns on tablet and desktop. Each card has:
- Its own unique image (top, with a gradient overlay).
- A circular coloured icon badge overlapping the image bottom edge.
- Service title (20px+), a one-line farmer-friendly description and a "Open Service →" button.
- Hover: lift, deeper shadow, image zoom.
- Click: navigates to that service's working page.

### 2.8 Logged-in Dashboard (must be attractive, not a boring analytics page)
After login, the home screen is a **farmer dashboard**:
1. **Top bar:** logo, search, notification bell with unread count, voice button, profile menu.
2. **Greeting hero:** "Good morning, <Name>" with village, district and state, over a gradient or photo background.
3. **Weather hero card** with live data (temperature, rain chance, humidity, wind), a weather background image that changes with conditions, and a one-line farming tip.
4. **Today's Priority** card: top 3 recommended actions from the Intelligence Engine, each with a reason and an action button.
5. **"What Agricultural Service Do You Need Today?"** with the 8 image service cards.
6. **Quick actions row:** Ask AI, Speak, Upload Photo, My Reports.
7. **Alerts strip:** colour-coded (red, amber, green) alerts from all modules.
8. **My Farm summary:** simple cards (crops, area, recent activity), not complex charts.
9. **Voice assistant panel:** a large mic button with example questions.
10. **Help and Knowledge section:** quick guides and FAQs.

Visual polish matters most here: depth, spacing, shadows, gradients and imagery. Charts appear only inside individual service pages, not on the dashboard.

---

## 3. THE EIGHT SERVICES (EACH MUST WORK END-TO-END)

### Definition of Working (applies to every service)
A service is complete ONLY if all of the following are true and demonstrated:
- It has a dedicated page reachable from its homepage card and the sidebar or nav.
- Forms validate input and show clear errors.
- Submitting saves data to the database via a REST API, and the saved record appears on screen without a manual refresh.
- Records can be viewed, edited and deleted.
- The service's core algorithm or model runs on real saved data and returns a result with an explanation.
- Results include the evidence used and an uncertainty or confidence note.
- It writes alerts or notifications to the Notification Centre when thresholds are crossed.
- It sends its output to the Intelligence Engine.
- It has loading, empty and error states.
- It has an automated test for the main workflow.
- It is labelled "Demo / Synthetic Data" wherever synthetic data drives results.

### Service 1: Crop Loss Intelligence
- Upload multiple crop photographs (validated type and size, resized server-side).
- Record crop name, variety, location, date and growth stage.
- Detect visible damage using computer vision (OpenCV segmentation as baseline; a trained classifier where a dataset supports it). Estimate the visibly affected area percentage only where calibration allows, and state the limits.
- Keep damage history. Compare previous and current photos side by side.
- Identify missing evidence (for example no wide shot, no date, no GPS or location, no close-up).
- Generate a structured report and **export it as PDF**.
- Distinguish **visible observations** from **confirmed causes**. Never claim the analysis proves insurance eligibility or a legal loss amount.

### Service 2: Agricultural Labour Coordination
- Farmer and labourer registration, worker availability, skills, location, expected wages, workers needed, task scheduling.
- Worker matching and a **scheduling algorithm** considering availability, travel time, task urgency and overlapping farm demand (use OR-Tools or a documented greedy or assignment algorithm).
- Multi-farm labour-sharing suggestions, travel distance estimation, attendance, task completion and payment status tracking.

### Service 3: Storage Quality Intelligence
- Register harvested batches (crop, quantity, harvest date, storage type).
- Record temperature and humidity manually, with an optional sensor ingestion endpoint (MQTT or HTTP). Label any simulated readings as simulated.
- Crop-specific thresholds from a reference table (not one universal threshold).
- Compute cumulative environmental exposure, a spoilage risk estimate and remaining usable days (only when there is enough validated data, otherwise say "not enough data").
- Generate storage alerts, prioritise batches for transport and keep batch history.

### Service 4: Agricultural Input Intelligence
- Scan QR codes in the browser and upload packaging photos.
- OCR (Tesseract or similar) to extract product name, batch, manufacturing and expiry dates.
- Check against a clearly labelled trusted or demo reference table. **Never invent product registrations, dosages or compatibility rules.** Where information is missing, show "Please verify with your agricultural officer".
- Keep a purchase and application history, flag expired products and documented conflicts, and show safety precautions.

### Service 5: Farm Waste-to-Value Intelligence
- Choose residue type, quantity, moisture and location.
- Evaluate options: compost, vermicompost, mulching, briquettes, biochar, animal feed (where appropriate).
- A **multi-objective decision engine** (profit, transport cost, processing feasibility, environmental impact) with documented weights, showing the comparison table and the reasoning.
- Estimate costs and revenue ranges. Never guarantee profit. Show buyers only if a reliable listing exists, otherwise show "No verified buyers listed".

### Service 6: Equipment Reliability Intelligence
- Register equipment (tractor, pump, harvester, other). Log operating hours, maintenance history, photos and symptoms.
- Optional sensor inputs (vibration, temperature, current). Anomaly detection (Isolation Forest). Failure risk prediction only from a trained and evaluated model.
- Maintenance reminders, inspection priorities, repair cost ranges from reference data and repair history.
- Never state a safety-critical fault as confirmed. Always advise professional inspection.

### Service 7: Smart Farm Logistics
- Register produce batches, vehicles (capacity), and pickup and delivery locations.
- **Quality-aware cooperative vehicle allocation algorithm** (OR-Tools): capacity, harvest readiness, produce compatibility, deterioration, deadlines, distance, cost sharing and fairness.
- **Compare against a baseline** (shortest-route or basic VRP) and show the comparison (cost, distance, estimated quality loss).
- Delivery tracking, actual expense recording, and handling of breakdowns, cancellations and delays with re-planning.
- Show routes on a map (Leaflet and OpenStreetMap; no paid key required).

### Service 8: Water Quality Intelligence
- Record pH, EC, temperature (plus optional turbidity, TDS, sodium), with optional sensor ingestion.
- Keep per-source history, trend charts, anomaly detection and crop-specific risk notes from reference ranges.
- Recommend laboratory testing when needed, generate alerts, and never treat pH and EC alone as a complete safety assessment. Clearly show uncertainty.

---

## 4. CENTRALIZED AGRICULTURAL INTELLIGENCE ENGINE

A common layer connecting all eight modules. It must:
1. Collect outputs from all modules.
2. Identify dependencies (for example spoilage risk ↔ transport availability ↔ labour shortage ↔ vehicle maintenance warning).
3. Detect overlapping or conflicting recommendations.
4. Evaluate urgency.
5. Estimate financial and operational impact.
6. Rank problems.
7. Recommend next actions in a sensible sequence.
8. Explain **why** each action is recommended and show the evidence.
9. Re-run automatically when new data arrives.

**Prioritisation (documented, configurable):**
- Inputs: probability of loss, estimated financial impact, time sensitivity, crop perishability, resource availability, confidence of the underlying prediction.
- Normalise each input to 0–1 using documented formulas, apply configurable weights stored in a config file and shown in an "How we rank" page, and compute priority = weighted sum × confidence adjustment.
- Do not merge unrelated risks into an arbitrary score. Show the per-factor breakdown for every ranked item.
- Example scenario to test: tomatoes nearing spoilage + too few workers + limited transport + a vehicle maintenance warning → a ranked, sequenced plan.

---

## 5. ENGLISH-ONLY CONTENT RULES

- All UI text lives in a single, simple constants or template layer for maintainability. There is no language switching and no translation code.
- Use short, plain, farmer-friendly English (for example "Your tomatoes may spoil in 2 days. Move them soon." rather than technical wording).
- Safety instructions must be explicit and conservative, with source references where applicable.
- Reports, notifications, recommendations and chatbot replies are all English.

---

## 6. VOICE ASSISTANT (REBUILT, MUST ACTUALLY WORK)

### Technology
- **Speech-to-text:** browser Web Speech API (`SpeechRecognition` / `webkitSpeechRecognition`) with `lang = "en-IN"`.
- **Text-to-speech:** browser `speechSynthesis`, preferring an `en-IN` voice and falling back to any English voice. Load voices correctly (wait for the `voiceschanged` event).
- **Fallback:** if the browser does not support speech recognition, show a clear message and a visible text input so the assistant still works. Optionally add a server-side speech-to-text fallback (Gemini audio input) if the user records audio through `MediaRecorder`.

### Behaviour
- A floating mic button on every logged-in page plus a large mic on the dashboard.
- States: idle → listening (pulsing animation and "Listening…") → processing → speaking. A visible live transcript shows what was heard.
- Request microphone permission properly. Handle denied, no-speech, network and not-supported errors with friendly messages and a retry button.
- A Stop button for speech output. Auto-stop listening after silence.
- **Voice navigation:** commands such as "open crop loss", "open labour", "open storage", "open inputs", "open waste", "open equipment", "open logistics", "open water quality", "go home", "show alerts", "read my alerts". Use a server-side intent matcher with a keyword and fuzzy map.
- **Questions:** anything else goes to the Gemini chatbot (Section 7), then the answer is shown and read aloud.
- Context-aware: knows the current page, farmer profile and recent records.
- Conversation history stored in the database (voice_interactions, chat_conversations) and shown in the panel.
- Image upload alongside a question (photo plus voice or text).
- The assistant must **never invent diagnoses or instructions**. When unsure, it asks for a photo or more detail, or recommends contacting an agricultural officer.

### Voice test checklist (must pass and be shown)
1. Mic permission prompt appears and is handled.
2. Spoken "open storage" navigates to the Storage page.
3. Spoken "my tomato plants are wilting, what should I do" returns an answer that is displayed and read aloud.
4. Denying the microphone shows a friendly message and the text fallback.
5. Unsupported browser shows the fallback.
6. Stop button halts speech immediately.
7. Works on mobile Chrome (Android) and desktop Chrome. Document Safari and Firefox limitations.

---

## 7. GEMINI AI CHATBOT

- Server-side Gemini API calls only. Key in `.env` and never in frontend code.
- Features: agricultural Q&A, conversation memory, image questions, module-specific assistance, and personalised answers using the farmer's own records (retrieval from the database, then injection into the prompt).
- A system prompt that enforces: plain English, no invented dosages or diagnoses, ask for more information when needed, cite the source or the farmer's record used, and recommend experts for risky decisions.
- Request validation, per-user rate limiting, timeout and retry handling, and a safe fallback response if the API fails (rule-based answer plus "AI is temporarily unavailable").
- A chat UI with message bubbles, typing indicator, image attachment, a mic button, "read aloud" per message, and quick-question chips.

---

## 8. FARMER PROFILE AND AUTHENTICATION

- Registration and login (hashed passwords with bcrypt or argon2, secure sessions, CSRF protection).
- Profile: name, village, district, state, farm area, soil type, main crops, irrigation source, contact details (optional). All editable.
- Roles: farmer, labourer, admin or expert.
- Personalised English greeting on the dashboard.
- Data protection: access control so users see only their own records.

---

## 9. ADDITIONAL FEATURES

- **Help Centre:** FAQs, step-by-step guides, terminology glossary, and a "read aloud" button.
- **Government Schemes:** only verified entries, each with source URL and last-updated date. If none is verified, show a "Coming soon" state, not invented schemes.
- **Expert Connection:** submit a question with photos, and track status.
- **Notification Centre:** weather, storage, labour, equipment, transport and water alerts, with read and unread state, filters and a bell badge.
- **History:** all past activity and reports per module.
- **Offline support:** a service worker caches the app shell and static assets, saves form drafts in IndexedDB, and syncs pending records on reconnect, with a visible "Offline" and "Syncing" indicator.
- **Accessibility:** large touch targets (≥ 48px), strong contrast, labelled icons, keyboard navigation, ARIA labels, and focus styles.
- **Weather:** a real weather API (for example Open-Meteo, no key needed, or IMD where accessible) driving the hero banner, with a fallback to cached data and a "last updated" time.

---

## 10. ARCHITECTURE

- **Frontend:** HTML5, CSS3, JavaScript, Bootstrap 5 plus custom CSS for the depth and design system. Leaflet for maps. Chart.js only inside service pages.
- **Backend:** Python, Flask, REST APIs, blueprints (routes → controllers → services → models), configuration files, `.env` template.
- **Database:** SQLite for development (SQLAlchemy ORM), MySQL-ready. Migrations included.
- **AI/ML:** scikit-learn, XGBoost, OpenCV, Isolation Forest, optional PyTorch or YOLO only where justified. Use rule-based or optimisation methods where ML is not appropriate.
- **Optimisation:** Google OR-Tools.
- **IoT:** ESP32 plus MQTT or HTTP ingestion endpoints (optional), with sample firmware snippets.
- **External:** Gemini API (chat and Nano Banana image generation), a weather API and OpenStreetMap or Leaflet.

**Database tables (with foreign keys, indexes and validation):** farmers, farms, crop_damage_records, labourers, labour_requests, storage_batches, input_products, input_applications, agricultural_residues, equipment, maintenance_records, vehicles, transportation_requests, delivery_records, water_quality_readings, notifications, chat_conversations, voice_interactions, ai_recommendations, uploaded_files, plus a `data_source` flag (real, synthetic or sensor) on every data table.

---

## 11. DATASETS (REAL FIRST, THEN SYNTHETIC)

Priority: TNAU → Kaggle → ICAR → data.gov.in → IMD → FAO → other authoritative sources. For each real dataset, document source URL, licence, collection date, preprocessing, duplicate and invalid-record removal, missing-value handling, and train, validation and test splits without leakage. Never invent a source.

**If a suitable real dataset is unavailable for any module, generate a synthetic one. Minimum 3,000 records per module (24,000+ total).** Store real and synthetic data separately and label them clearly. Never present synthetic records as real farmer observations.

Folder structure (adapt to the existing project, never overwrite):

```
data/real/{crop_loss,labour,storage,inputs,waste,equipment,logistics,water_quality}/
data/synthetic/{crop_loss,labour,storage,inputs,waste,equipment,logistics,water_quality}/
models/{crop_loss,labour,storage,inputs,waste,equipment,logistics,water_quality}/
scripts/{dataset_generation,preprocessing,training,evaluation}/
reports/{dataset_quality,model_evaluation}/
```

### Required fields per synthetic dataset
- **Crop Loss:** damage_id, crop_name, crop_variety, crop_growth_stage, damage_type, affected_area_sqm, total_farm_area_sqm, damage_percentage, observed_symptoms, weather_conditions, observation_date, previous_damage_status, image_reference, evidence_completeness, estimated_loss_category, risk_level
- **Labour:** labour_id, farmer_id, village, district, worker_skill, available_workers, required_workers, agricultural_task, crop_name, task_start_date, task_deadline, working_hours, expected_wage, travel_distance_km, availability_status, allocation_status
- **Storage:** batch_id, crop_name, crop_variety, harvest_date, storage_date, quantity_kg, storage_type, temperature_c, humidity_percentage, storage_duration_days, environmental_exposure, observed_quality, deterioration_level, spoilage_risk, estimated_remaining_storage_days
- **Inputs:** input_id, product_name, input_category, manufacturer, product_type, batch_number, manufacturing_date, expiry_date, crop_name, crop_growth_stage, application_date, application_quantity, application_unit, compatibility_status, verification_status, safety_warning. Label all product identities as synthetic, with no real registrations and no fake authentication.
- **Waste-to-Value:** residue_id, crop_name, residue_type, residue_quantity_kg, moisture_percentage, location, utilization_method, processing_cost, transportation_cost, estimated_output_quantity, estimated_market_value, environmental_score, profitability_category, recommended_utilization
- **Equipment:** equipment_id, equipment_type, equipment_model, operating_hours, equipment_age_years, maintenance_history, vibration_level, operating_temperature, engine_condition, observed_symptoms, fault_category, failure_probability_label, maintenance_priority, estimated_repair_cost, maintenance_status
- **Logistics:** transport_id, farmer_id, crop_name, produce_quantity_kg, harvest_readiness_time, collection_location, destination_location, vehicle_type, vehicle_capacity_kg, travel_distance_km, estimated_travel_time, produce_perishability, storage_temperature, delivery_deadline, transportation_cost, quality_loss_estimate, allocation_status, farmer_priority, delivery_status
- **Water Quality:** water_reading_id, farm_id, water_source, crop_name, crop_growth_stage, water_ph, electrical_conductivity, temperature_c, turbidity, total_dissolved_solids, sodium_level, observation_date, historical_variation, water_quality_category, crop_specific_risk, laboratory_verification_status

### Generation rules
- Python with NumPy, Pandas and scikit-learn; fixed random seeds.
- Realistic ranges and **meaningful correlations**: for example higher temperature plus unsuitable humidity raises spoilage risk using crop-specific reference assumptions; operating hours and poor maintenance raise failure labels; allocated loads never exceed vehicle capacity; water assessments use crop-specific reference ranges.
- Multiple Indian crops, Tamil Nadu regions, soil types, seasons, irrigation systems.
- Controlled missing values, some outliers for anomaly detection, no duplicates, no impossible values.
- Document every assumption. Do not present assumptions as established science.

### Quality validation (per module report)
Missing values, duplicates, invalid values, range checks, class distribution, correlations, label consistency, train/validation/test split, leakage checks and a dataset summary. Save to `reports/dataset_quality/`. Also produce a data dictionary and description for every dataset.

### ML
Training, validation and test scripts per model, with accuracy, precision, recall, F1, confusion matrix, MAE or RMSE, and feature importance where meaningful. **Never claim performance numbers before actually running evaluation.** Report the real numbers in `reports/model_evaluation/`, and state that synthetic-data metrics do not reflect real-world performance. Use rule-based or optimisation methods where ML is not suitable (input compatibility, logistics).

### Fallback rule
The app must remain fully demonstrable without real datasets or external APIs. In that case, use synthetic data with a visible "Demo / Synthetic Data" badge, keep synthetic predictions separate from real recommendations, never present simulated sensors as live, and design the data layer so real datasets can replace synthetic ones without rewriting the app.

---

## 12. SECURITY AND PERFORMANCE

Password hashing, secure sessions, CSRF protection, role-based access, API key protection, file upload validation (type, size, content check), input sanitisation, parameterised queries, rate limiting, error logging, and a backup and recovery strategy. Optimise images (WebP, lazy loading), minify assets, gzip and cache, and keep the app usable on low-end phones.

---

## 13. TESTING (SHOW RESULTS)

Test and report on: registration and login; every one of the eight service workflows (create, view, edit, delete, algorithm result, alert generation); the Intelligence Engine scenario; voice checklist (Section 6); chatbot responses and API-failure fallback; image uploads and Nano Banana image generation; database operations; ML integration; PDF export; mobile, tablet and desktop responsiveness; offline behaviour; security and authorisation; and every link and button on the landing page and dashboard (no dead links). Provide a testing report listing pass or fail for each item with evidence. Do not mark anything complete without running it.

## 14. FINAL DELIVERABLES

1. Working frontend (landing page, dashboard, 8 service pages, chatbot, voice assistant).
2. Working backend with REST APIs.
3. Database schema and migrations.
4. Generated image set and the image generation script and prompts.
5. Dataset source documentation, preprocessing scripts and generation scripts.
6. ML training, validation and evaluation scripts and reports.
7. API documentation.
8. Voice assistant integration and test results.
9. Gemini integration.
10. Installation guide and `.env.example`.
11. Testing report.
12. Architecture diagram.
13. English user guide.

---

## 15. BUILD ORDER

- **Phase 1:** Inspect the existing project and preserve everything. Report findings.
- **Phase 2:** Generate images with Nano Banana. Build the new design system, landing page and dashboard with the 8 service cards.
- **Phase 3:** Backend APIs, authentication and database.
- **Phase 4:** Implement and test each of the eight services to the Definition of Working.
- **Phase 5:** Intelligence Engine.
- **Phase 6:** Rebuild the voice assistant and pass the voice checklist.
- **Phase 7:** Gemini chatbot and weather integration.
- **Phase 8:** Datasets, quality reports, model training and honest evaluation.
- **Phase 9:** Offline support, security, responsiveness, testing and documentation.

**MOST IMPORTANT FINAL INSTRUCTION:** Build a real, working agricultural application, not a static prototype. The interface must look premium, with depth, rich imagery and an attractive dashboard like the reference screenshots. Every service must work end-to-end, the voice assistant must actually listen, answer and speak, and everything must be in simple English. Do not remove, overwrite or break existing SmartFarm 360 features