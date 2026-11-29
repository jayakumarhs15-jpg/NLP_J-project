import sys, os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import json
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import math

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
IMAGES_DIR = os.path.join(BASE_DIR, "static", "images")
os.makedirs(IMAGES_DIR, exist_ok=True)
PROMPTS_FILE = os.path.join(BASE_DIR, "scripts", "image_prompts.json")

# Visual theme palettes for high aesthetic depth
PALETTES = {
    "hero": [(11, 61, 30), (30, 142, 62), (245, 183, 0)],
    "about": [(15, 91, 42), (46, 125, 50), (139, 197, 63)],
    "crop_loss": [(180, 40, 30), (220, 100, 40), (46, 125, 50)],
    "labour": [(21, 101, 192), (67, 160, 71), (255, 179, 0)],
    "storage": [(230, 81, 0), (251, 140, 0), (255, 202, 40)],
    "inputs": [(106, 27, 154), (142, 36, 170), (46, 125, 50)],
    "waste": [(78, 52, 46), (109, 76, 65), (104, 159, 56)],
    "equipment": [(55, 71, 79), (96, 125, 139), (211, 47, 47)],
    "logistics": [(13, 71, 161), (25, 118, 210), (0, 150, 136)],
    "water_quality": [(1, 87, 155), (3, 169, 244), (77, 208, 225)],
    "default": [(11, 61, 30), (30, 142, 62), (139, 197, 63)]
}

CROP_COLORS = {
    "tomato": [(198, 40, 40), (239, 83, 80), (46, 125, 50)],
    "rice": [(245, 183, 0), (255, 214, 0), (104, 159, 56)],
    "wheat": [(218, 165, 32), (245, 222, 179), (139, 197, 63)],
    "maize": [(255, 193, 7), (255, 235, 59), (56, 142, 60)],
    "sugarcane": [(46, 125, 50), (102, 187, 106), (139, 197, 63)],
    "cotton": [(245, 245, 245), (224, 224, 224), (56, 142, 60)],
    "groundnut": [(141, 110, 99), (188, 170, 164), (76, 175, 80)],
    "banana": [(255, 214, 0), (255, 238, 88), (46, 125, 50)],
    "chilli": [(211, 47, 47), (244, 67, 54), (56, 142, 60)],
    "onion": [(173, 20, 87), (216, 27, 96), (129, 199, 132)],
    "potato": [(161, 136, 127), (188, 170, 164), (104, 159, 56)],
    "coconut": [(62, 39, 35), (104, 159, 56), (139, 197, 63)]
}

WEATHER_COLORS = {
    "sunny": [(255, 167, 38), (255, 238, 88), (66, 165, 245)],
    "cloudy": [(120, 144, 156), (176, 190, 197), (207, 216, 220)],
    "rainy": [(55, 71, 79), (69, 90, 100), (41, 182, 246)],
    "stormy": [(38, 50, 56), (55, 71, 79), (120, 144, 156)],
    "dry_hot": [(230, 81, 0), (255, 152, 0), (255, 204, 128)]
}

def create_rich_artwork(filename, title, palette, subtitle="SMARTFARM 360", width=800, height=500):
    img = Image.new("RGB", (width, height), color=palette[0])
    draw = ImageDraw.Draw(img)
    
    # 1. Smooth multi-stop gradient background
    c1, c2, c3 = palette[0], palette[1], palette[2]
    for y in range(height):
        t = y / float(height)
        if t < 0.6:
            st = t / 0.6
            r = int(c1[0] * (1 - st) + c2[0] * st)
            g = int(c1[1] * (1 - st) + c2[1] * st)
            b = int(c1[2] * (1 - st) + c2[2] * st)
        else:
            st = (t - 0.6) / 0.4
            r = int(c2[0] * (1 - st) + c3[0] * st)
            g = int(c2[1] * (1 - st) + c3[1] * st)
            b = int(c2[2] * (1 - st) + c3[2] * st)
        draw.line([(0, y), (width, y)], fill=(r, g, b))
        
    # 2. Add organic curves / hill silhouettes (agricultural landscape feel)
    curve_points = []
    base_y = height * 0.65
    for x in range(0, width + 20, 20):
        cy = base_y + 35 * math.sin(x * 0.008) + 15 * math.cos(x * 0.02)
        curve_points.append((x, cy))
    curve_points.append((width, height))
    curve_points.append((0, height))
    draw.polygon(curve_points, fill=(11, 45, 22, 180))
    
    # Second layered hill
    curve_points2 = []
    base_y2 = height * 0.78
    for x in range(0, width + 20, 20):
        cy = base_y2 + 25 * math.cos(x * 0.01) + 10 * math.sin(x * 0.03)
        curve_points2.append((x, cy))
    curve_points2.append((width, height))
    curve_points2.append((0, height))
    draw.polygon(curve_points2, fill=(6, 30, 14, 220))
    
    # 3. Soft sun glow / light source
    sun_x, sun_y = int(width * 0.8), int(height * 0.25)
    for radius in range(120, 10, -10):
        alpha = int(12 * (1 - radius / 120))
        glow_color = (255, 240, 180)
        draw.ellipse([sun_x - radius, sun_y - radius, sun_x + radius, sun_y + radius],
                     fill=glow_color, outline=None)
    
    # 4. Glass overlay panel with border
    gw, gh = int(width * 0.82), 120
    gx, gy = int((width - gw) / 2), height - gh - 30
    
    # Glass panel
    draw.rounded_rectangle([gx, gy, gx + gw, gy + gh], radius=18,
                           fill=(10, 25, 15), outline=(139, 197, 63), width=2)
    
    # 5. Typographic branding inside card
    # Subtitle pill
    draw.rounded_rectangle([gx + 25, gy + 20, gx + 175, gy + 45], radius=8,
                           fill=(30, 142, 62))
    draw.text((gx + 35, gy + 25), subtitle.upper(), fill=(255, 255, 255))
    
    # Clean title text
    draw.text((gx + 25, gy + 55), title, fill=(255, 255, 255))
    draw.text((gx + 25, gy + 85), "Certified Agricultural Intelligence - English v2", fill=(190, 220, 195))
    
    # Save both WebP and JPG
    webp_path = os.path.join(IMAGES_DIR, filename)
    jpg_filename = filename.replace(".webp", ".jpg")
    jpg_path = os.path.join(IMAGES_DIR, jpg_filename)
    
    img.save(webp_path, "WEBP", quality=90)
    img.save(jpg_path, "JPEG", quality=90)
    print(f"Generated visual artwork: {filename} & {jpg_filename}")

def main():
    print("============================================================")
    print("SMARTFARM 360 - IMAGE GENERATION PIPELINE (NANO BANANA / PIL)")
    print("============================================================")
    
    with open(PROMPTS_FILE, "r", encoding="utf-8") as f:
        prompts = json.load(f)
        
    # 1. Hero and About
    create_rich_artwork(prompts["hero"]["filename"], "SmartFarm 360 - Agricultural Intelligence", PALETTES["hero"], width=1200, height=650)
    create_rich_artwork(prompts["about"]["filename"], "Empowering Indian Farmers with Smart AI", PALETTES["about"], width=800, height=500)
    
    # 2. Eight Core Services
    core_services = [
        ("crop_loss", "Crop Loss Intelligence"),
        ("labour", "Labour Coordination"),
        ("storage", "Storage Quality Intelligence"),
        ("inputs", "Input Authenticity & Compatibility"),
        ("waste", "Farm Waste-to-Value Intelligence"),
        ("equipment", "Equipment Reliability Intelligence"),
        ("logistics", "Smart Farm Logistics"),
        ("water_quality", "Water Quality Intelligence")
    ]
    for key, name in core_services:
        fn = prompts[key]["filename"]
        pal = PALETTES.get(key, PALETTES["default"])
        create_rich_artwork(fn, name, pal, subtitle="SERVICE MODULE")
        
    # 3. Crop Gallery Set (12 crops)
    for crop_name, item in prompts["crops"].items():
        fn = item["filename"]
        pal = CROP_COLORS.get(crop_name, PALETTES["default"])
        create_rich_artwork(fn, f"{crop_name.capitalize()} Crop Guide", pal, subtitle="CROP DATABASE", width=600, height=450)
        
    # 4. Weather Backgrounds (5)
    for w_name, item in prompts["weather"].items():
        fn = item["filename"]
        pal = WEATHER_COLORS.get(w_name, PALETTES["default"])
        create_rich_artwork(fn, f"{w_name.capitalize()} Sky Forecast", pal, subtitle="LIVE WEATHER", width=900, height=400)
        
    print(f"\nSuccessfully generated all required images in {IMAGES_DIR}")

if __name__ == "__main__":
    main()
