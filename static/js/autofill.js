/**
 * SMARTFARM 360 - AUTOMATIC MODULE FORM FILLING & PROFILE SYNC
 * Connects Centralized Farmer Profile with all 8 modules:
 * 1. AI Crop Recommendation
 * 2. Multi-Crop Land Planning
 * 3. Crop Cultivation Guide
 * 4. Smart Irrigation & Water Management
 * 5. Machinery Recommendation
 * 6. Livestock & Allied Farming
 * 7. Weather & Climate Monitoring
 * 8. Market Price & Profit Analysis
 */

(function () {
  const MODULE_PATH_MAP = {
    "/crop-recommendation": "crop_recommendation",
    "/land-planning": "land_planning",
    "/cultivation-guide": "cultivation_guide",
    "/smart-irrigation": "smart_irrigation",
    "/machinery": "machinery",
    "/livestock": "livestock",
    "/weather-monitoring": "weather_monitoring",
    "/market-profit": "market_profit"
  };

  function detectCurrentModule() {
    const path = window.location.pathname.replace(/\/$/, "");
    for (const [route, moduleKey] of Object.entries(MODULE_PATH_MAP)) {
      if (path.endsWith(route) || path === route) {
        return moduleKey;
      }
    }
    return null;
  }

  async function fetchProfileData(moduleKey) {
    try {
      const resp = await fetch(`/api/farmer-profile/auto-fill/${moduleKey}`);
      if (!resp.ok) return null;
      const data = await resp.json();
      return data.status === "success" ? data.prefill : null;
    } catch (e) {
      console.warn("Could not fetch farmer profile prefill:", e);
      return null;
    }
  }

  function applyValue(elemId, val) {
    if (!val) return;
    const elem = document.getElementById(elemId);
    if (!elem) return;

    if (elem.tagName === "SELECT") {
      // Find matching option (case-insensitive or partial match)
      let matched = false;
      for (let i = 0; i < elem.options.length; i++) {
        const optText = elem.options[i].text.toLowerCase();
        const optVal = elem.options[i].value.toLowerCase();
        const target = String(val).toLowerCase();
        if (optVal === target || optText.includes(target) || target.includes(optVal)) {
          elem.selectedIndex = i;
          matched = true;
          break;
        }
      }
      if (matched) {
        elem.classList.add("bg-success-subtle", "border-success");
      }
    } else if (elem.tagName === "INPUT" || elem.tagName === "TEXTAREA") {
      elem.value = val;
      elem.classList.add("bg-success-subtle", "border-success");
    }

    // Trigger change event so any connected calculations update
    elem.dispatchEvent(new Event("change", { bubbles: true }));
    elem.dispatchEvent(new Event("input", { bubbles: true }));
  }

  function fillModule(moduleKey, prefill) {
    if (!prefill) return 0;
    let count = 0;

    if (moduleKey === "crop_recommendation") {
      if (prefill.nitrogen) { applyValue("inpN", prefill.nitrogen); count++; }
      if (prefill.phosphorus) { applyValue("inpP", prefill.phosphorus); count++; }
      if (prefill.potassium) { applyValue("inpK", prefill.potassium); count++; }
      if (prefill.ph_level) { applyValue("inpPH", prefill.ph_level); count++; }
      if (prefill.soil_type) { applyValue("inpSoilType", prefill.soil_type); count++; }
      if (prefill.soil_moisture) { applyValue("inpMoisture", prefill.soil_moisture); count++; }
      if (prefill.state) { applyValue("inpState", prefill.state); count++; }
      if (prefill.district) { applyValue("inpDistrict", prefill.district); count++; }
      if (prefill.village) { applyValue("inpVillage", prefill.village); count++; }
      if (prefill.season) { applyValue("inpSeason", prefill.season); count++; }
    } else if (moduleKey === "land_planning") {
      if (prefill.total_acres) { applyValue("inpTotalArea", prefill.total_acres); count++; }
      if (prefill.soil_type) { applyValue("inpPlanSoil", prefill.soil_type); count++; }
      if (prefill.water_availability) { applyValue("inpPlanIrrigation", prefill.water_availability); count++; }
      if (prefill.budget) { applyValue("inpBudget", prefill.budget); count++; }
      if (prefill.season) { applyValue("inpPlanSeason", prefill.season); count++; }
      if (prefill.preferred_crops && prefill.preferred_crops.length > 0) {
        applyValue("cropSelect1", prefill.preferred_crops[0]);
        count++;
        if (prefill.preferred_crops.length > 1) {
          applyValue("cropSelect2", prefill.preferred_crops[1]);
          count++;
        }
      }
    } else if (moduleKey === "cultivation_guide") {
      if (prefill.crop_name) { applyValue("selectCrop", prefill.crop_name); count++; }
    } else if (moduleKey === "smart_irrigation") {
      if (prefill.soil_type) { applyValue("irrSoil", prefill.soil_type); count++; }
      if (prefill.crop_name) { applyValue("irrCrop", prefill.crop_name); count++; }
      if (prefill.farm_area) { applyValue("irrArea", prefill.farm_area); count++; }
      if (prefill.water_source) { applyValue("irrSource", prefill.water_source); count++; }
      if (prefill.irrigation_type) { applyValue("irrMethod", prefill.irrigation_type); count++; }
    } else if (moduleKey === "machinery") {
      if (prefill.farm_area) { applyValue("mArea", prefill.farm_area); count++; }
      if (prefill.crop_name) { applyValue("mCrop", prefill.crop_name); count++; }
      if (prefill.budget) { applyValue("mBudget", prefill.budget); count++; }
    } else if (moduleKey === "livestock") {
      if (prefill.cattle_count) { applyValue("calcCows", prefill.cattle_count); count++; }
      if (prefill.goat_count) { applyValue("calcDoes", prefill.goat_count); count++; }
    } else if (moduleKey === "weather_monitoring") {
      if (prefill.state) { applyValue("wState", prefill.state); count++; }
      if (prefill.district) { applyValue("wDistrict", prefill.district); count++; }
      if (prefill.village) { applyValue("wVillage", prefill.village); count++; }
    } else if (moduleKey === "market_profit") {
      if (prefill.crop_name) {
        applyValue("mandiCropSelect", prefill.crop_name);
        applyValue("pCrop", prefill.crop_name);
        count++;
      }
      if (prefill.expected_quantity) { applyValue("pQty", prefill.expected_quantity); count++; }
    }

    return count;
  }

  function injectAutoFillBanner(moduleKey, prefill) {
    // Find target form or container
    const container = document.querySelector("main .container") || document.querySelector(".container");
    if (!container) return;

    const banner = document.createElement("div");
    banner.className = "alert alert-success border-0 rounded-4 shadow-sm p-3 mb-4 d-flex flex-wrap align-items-center justify-content-between gap-3";
    banner.style.background = "linear-gradient(135deg, #ECFDF5, #D1FAE5)";
    banner.style.borderLeft = "5px solid #16A34A";

    const farmerName = prefill && prefill.farmer_name ? prefill.farmer_name : "Farmer";
    const location = prefill && prefill.location ? ` (${prefill.location})` : "";

    banner.innerHTML = `
      <div class="d-flex align-items-center gap-3">
        <div class="bg-success text-white p-2 rounded-circle fs-5" style="width: 42px; height: 42px; display: flex; align-items: center; justify-content: center;">
          🌱
        </div>
        <div>
          <strong class="text-dark d-block" style="font-size: 0.95rem;">
            Centralized Farmer Profile Linked: ${farmerName}${location}
          </strong>
          <small class="text-muted" style="font-size: 0.82rem;">
            Verified agronomic & land details can auto-populate this form so you never enter information repeatedly.
          </small>
        </div>
      </div>
      <div class="d-flex align-items-center gap-2">
        <button id="btnAutoFillTrigger" class="btn btn-sm btn-success rounded-pill px-3 py-1 fw-bold shadow-sm">
          <i class="fa-solid fa-wand-magic-sparkles me-1"></i> Auto-fill Form
        </button>
        <a href="/profile" class="btn btn-sm btn-outline-dark rounded-pill px-3 py-1 small" title="View & Edit Farmer Profile">
          <i class="fa-solid fa-user-pen me-1"></i> Edit Profile
        </a>
      </div>
    `;

    // Insert as first element in container or before main form
    const firstRow = container.querySelector(".row");
    if (firstRow && firstRow.parentNode === container) {
      container.insertBefore(banner, firstRow);
    } else {
      container.prepend(banner);
    }

    const btn = banner.querySelector("#btnAutoFillTrigger");
    btn.addEventListener("click", () => {
      const filledCount = fillModule(moduleKey, prefill);
      btn.innerHTML = `<i class="fa-solid fa-check me-1"></i> Filled ${filledCount} Fields!`;
      btn.classList.remove("btn-success");
      btn.classList.add("btn-outline-success");
      setTimeout(() => {
        btn.innerHTML = `<i class="fa-solid fa-wand-magic-sparkles me-1"></i> Re-fill Form`;
      }, 3000);
    });
  }

  // Initialize on load
  document.addEventListener("DOMContentLoaded", async () => {
    const moduleKey = detectCurrentModule();
    if (!moduleKey) return;

    const prefill = await fetchProfileData(moduleKey);
    if (prefill) {
      injectAutoFillBanner(moduleKey, prefill);
    }
  });

  // Expose global helper
  window.autoFillModule = async function (optionalKey) {
    const key = optionalKey || detectCurrentModule();
    if (!key) return;
    const prefill = await fetchProfileData(key);
    return fillModule(key, prefill);
  };
})();
