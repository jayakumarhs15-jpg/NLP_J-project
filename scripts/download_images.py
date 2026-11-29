import os
import io
import urllib.request
from PIL import Image

OUT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "static", "images"))
os.makedirs(OUT_DIR, exist_ok=True)

photo_urls = {
    # 1. Machinery (all 20 specific agricultural machines)
    'machine_tractor.webp': 'https://images.unsplash.com/photo-1592982537447-6f235b2e5668?w=800&q=80',
    'machine_rotavator.webp': 'https://images.unsplash.com/photo-1500937386664-56d1dfef3854?w=800&q=80',
    'machine_laser_leveller.webp': 'https://images.unsplash.com/photo-1595974482597-4b8da8879bc5?w=800&q=80',
    'machine_cultivator.webp': 'https://images.unsplash.com/photo-1589923188900-85dae523342b?w=800&q=80',
    'machine_disc_plough.webp': 'https://images.unsplash.com/photo-1627920769842-6887c6df05ca?w=800&q=80',
    'machine_seed_drill.webp': 'https://images.unsplash.com/photo-1586771107445-d3ca888129ff?w=800&q=80',
    'machine_rice_transplanter.webp': 'https://images.unsplash.com/photo-1536657464919-892534f60d6e?w=800&q=80',
    'machine_planter.webp': 'https://images.unsplash.com/photo-1625246333195-78d9c38ad449?w=800&q=80',
    'machine_solar_pump.webp': 'https://images.unsplash.com/photo-1509391365360-2e959784a276?w=800&q=80',
    'machine_drip_unit.webp': 'https://images.unsplash.com/photo-1563514227147-6d2ff665a6a0?w=800&q=80',
    'machine_sprinkler_system.webp': 'https://images.unsplash.com/photo-1527842891421-42eec6e703ea?w=800&q=80',
    'machine_power_weeder.webp': 'https://images.unsplash.com/photo-1615811361523-6bd03d7748e7?w=800&q=80',
    'machine_boom_sprayer.webp': 'https://images.unsplash.com/photo-1594771804886-a933bb2d609b?w=800&q=80',
    'machine_knapsack_sprayer.webp': 'https://images.unsplash.com/photo-1584467735871-8e85353a8413?w=800&q=80',
    'machine_combine_harvester.webp': 'https://images.unsplash.com/photo-1530507629858-e4977d30e9e0?w=800&q=80',
    'machine_reaper.webp': 'https://images.unsplash.com/photo-1574943320219-553eb213f72d?w=800&q=80',
    'machine_sugarcane_harvester.webp': 'https://images.unsplash.com/photo-1595855759920-86582396756a?w=800&q=80',
    'machine_bubble_dryer.webp': 'https://images.unsplash.com/photo-1605000797499-95a51c5269ae?w=800&q=80',
    'machine_grain_cleaner.webp': 'https://images.unsplash.com/photo-1574323347407-f5e1ad6d020b?w=800&q=80',
    'machine_cold_storage.webp': 'https://images.unsplash.com/photo-1586528116311-ad8dd3c8310d?w=800&q=80',

    # 2. Module 1: Crop Recommendation & Soil Testing
    'soil_testing_lab.webp': 'https://images.unsplash.com/photo-1581093458791-9f3c3900df4b?w=800&q=80',

    # 3. Module 2: Multi-Crop Land Planning
    'land_planning_hero.webp': 'https://images.unsplash.com/photo-1500382017468-9049fed747ef?w=800&q=80',
    'plant_spacing_demo.webp': 'https://images.unsplash.com/photo-1592417817098-8f3d6eb2252a?w=800&q=80',

    # 4. Module 3: Cultivation Guide 6 Stages
    'stage_land_prep.webp': 'https://images.unsplash.com/photo-1500937386664-56d1dfef3854?w=800&q=80',
    'stage_seed_sowing.webp': 'https://images.unsplash.com/photo-1585320806297-9794b3e4eeae?w=800&q=80',
    'stage_fertilizer.webp': 'https://images.unsplash.com/photo-1615811361523-6bd03d7748e7?w=800&q=80',
    'stage_growth.webp': 'https://images.unsplash.com/photo-1530595467537-0b5996c41f2d?w=800&q=80',
    'stage_pest_ipm.webp': 'https://images.unsplash.com/photo-1533038590840-1cde6e668a91?w=800&q=80',
    'stage_harvest.webp': 'https://images.unsplash.com/photo-1523348837708-15d4a09cfac2?w=800&q=80',

    # 5. Module 4: Smart Irrigation
    'irrigation_drip_field.webp': 'https://images.unsplash.com/photo-1563514227147-6d2ff665a6a0?w=800&q=80',
    'irrigation_iot_sensor.webp': 'https://images.unsplash.com/photo-1518770660439-4636190af475?w=800&q=80',

    # 6. Module 6: Livestock & Allied Farming
    'livestock_dairy_cows.webp': 'https://images.unsplash.com/photo-1546445317-29f4545e9d53?w=800&q=80',
    'livestock_goats.webp': 'https://images.unsplash.com/photo-1524024973431-2ad916746881?w=800&q=80',
    'livestock_poultry.webp': 'https://images.unsplash.com/photo-1548550023-2bdb3c5beed7?w=800&q=80',
    'livestock_fish_pond.webp': 'https://images.unsplash.com/photo-1535591273668-578e31182c4f?w=800&q=80',
    'livestock_beekeeping.webp': 'https://images.unsplash.com/photo-1587049352847-4a222e784d38?w=800&q=80',
    'livestock_feed_fodder.webp': 'https://images.unsplash.com/photo-1500595046743-cd271d694d30?w=800&q=80',

    # 7. Module 7: Weather & Climate
    'weather_agro_banner.webp': 'https://images.unsplash.com/photo-1534088568595-a066f410bcda?w=800&q=80',
    'weather_satellite_radar.webp': 'https://images.unsplash.com/photo-1504608524841-42fe6f032b4b?w=800&q=80',

    # 8. Module 8: Market Price & Profit
    'market_mandi_trade.webp': 'https://images.unsplash.com/photo-1542838132-92c53300491e?w=800&q=80',
    'market_economics.webp': 'https://images.unsplash.com/photo-1610348725531-843dff563e2c?w=800&q=80'
}

def download_and_save():
    headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}
    success_count = 0
    for filename, url in photo_urls.items():
        webp_path = os.path.join(OUT_DIR, filename)
        jpg_filename = filename.replace('.webp', '.jpg')
        jpg_path = os.path.join(OUT_DIR, jpg_filename)
        
        # Download
        try:
            req = urllib.request.Request(url, headers=headers)
            with urllib.request.urlopen(req, timeout=15) as resp:
                data = resp.read()
                img = Image.open(io.BytesIO(data))
                if img.mode in ("RGBA", "P"):
                    img = img.convert("RGB")
                
                # Resize if necessary to max 800 width, keeping aspect ratio
                if img.width > 800:
                    ratio = 800.0 / img.width
                    new_height = int(img.height * ratio)
                    img = img.resize((800, new_height), Image.Resampling.LANCZOS)
                
                # Save webp
                img.save(webp_path, format="WEBP", quality=85)
                # Save jpg
                img.save(jpg_path, format="JPEG", quality=85)
                success_count += 1
                print(f"[{success_count}/{len(photo_urls)}] Saved {filename} ({img.size[0]}x{img.size[1]})")
        except Exception as e:
            print(f"Error downloading {filename} from {url}: {e}")

if __name__ == "__main__":
    download_and_save()
