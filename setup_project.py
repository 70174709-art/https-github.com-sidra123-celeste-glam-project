import os
import colorsys
import mysql.connector
from PIL import Image, ImageDraw

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
IMAGES_DIR = os.path.join(BASE_DIR, "static", "images")
TEMPLATES_DIR = os.path.join(BASE_DIR, "templates")

os.makedirs(IMAGES_DIR, exist_ok=True)
os.makedirs(TEMPLATES_DIR, exist_ok=True)

# All 34 Celeste Glam Products (ID, Name, Category, Sub_Category, Price, Skin_Type, Description, Image_URL)
# All 34 Celeste Glam Products (ID, Name, Category, Sub_Category, Price, Skin_Type, Description, Image_URL)
PRODUCTS = [
    # --- SKINCARE (1 - 15) ---
    (1, "Simple Purifying Gel Face Wash", "Skincare", "Cleansers & Toners", 1450, "All Skin Types", "Soap-free gentle daily facial wash by Simple Skincare for fresh, clean, and hydrated skin.", "https://www.simpleskincare.in/cdn/shop/files/27363_S6-8909106050952_1000x1000.jpg?v=1769520903"),
    (2, "Ultra Gentle Daily Cleanser", "Skincare", "Cleansers & Toners", 1550, "Dry / Sensitive", "Creamy soap-free daily facial cleanser that removes impurities while locking in moisture.", "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcSZYxsDzr_GJp_wP3VUF5mrta0qYhCs16IG6_Wk3345X0k_riYDHXweWl0&s=10"),
    (3, "Nourishing Daily Face Moisturizer", "Skincare", "Moisturizers & Creams", 1850, "All Skin Types", "Lightweight everyday moisturizing lotion for soft, smooth, and glowing skin.", "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcQRonuOhiW9-vlazcIbWQ7wJYYq6iFBRVPSMOH9kvDkeg&s=10"),
    (4, "Ceramide Barrier Moisturizer", "Skincare", "Moisturizers & Creams", 2200, "Dry / Sensitive", "Rich ceramide-infused barrier cream that repairs dry skin, calms redness, and locks in hydration.", "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcTrLc8rDyhat-MsIt0Yvz3rcSQdQrXPBnpJV0duu7LTEg&s=10"),
    (5, "Nuve Aqua Gel Sunscreen", "Skincare", "Sun Care", 2450, "Oily / Combination", "Ultra-lightweight cooling aqua gel SPF sunscreen with zero white cast and non-greasy finish.", "https://www.nuveinternational.com/cdn/shop/files/ChatGPT_Image_Jun_15_2026_05_23_22_PM.png?v=1781526240"),
    (6, "Apricot Face Scrub", "Skincare", "Scrubs & Exfoliators", 2100, "All Skin Types", "Gentle exfoliating apricot facial scrub that buffs away dead skin cells for smooth texture.", "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcSME8B7yU6xOmGnbSOaDM09oeSj3b9sPLcm1lslJvKRlw&s=10"),
    (7, "Apricot Glow Scrub", "Skincare", "Scrubs & Exfoliators", 1500, "Oily / Combination", "Deep-cleansing walnut and apricot glow scrub that unclogs pores and removes blackheads.", "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcSvjiYTa_dleVnpPJyDJ_NsGCRg3DGfl9fhs555-Xuu7w&s=10"),
    (8, "Vitamin C Peptide Eye Cream", "Skincare", "Moisturizers & Creams", 2350, "All Skin Types", "Brightening peptide and Vitamin C eye cream to reduce dark circles and fine lines.", "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcSUJqrKweQTGM5aQ2MVaw6_Mk5RpAAjaaDPXRESEYsvoA&s=10"),
    (9, "Liven Glow Serum", "Skincare", "Serums & Oils", 1800, "All Skin Types", "Concentrated illuminating facial serum that fades dullness and boosts natural glass-skin radiance.", "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcS6fhu13j0G7j1DL8vMX3kNpA5xSX9TvZcsX-DruIL7Rw&s=10"),
    (10, "The Ordinary Niacinamide 10% Serum", "Skincare", "Serums & Oils", 1600, "Oily / Acne-Prone", "High-strength Niacinamide and Zinc serum to minimize enlarged pores, balance oil, and clear blemishes.", "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcRZ6ypXmpZeL62ms-tt0OJ5a35A99hJNftQAmcrP4JgLA&s=10"),
    (11, "Santi Clear Acne & Pore Cleanser", "Skincare", "Cleansers & Toners", 1650, "Oily / Acne-Prone", "Targeted anti-acne foaming cleanser by Santi Clear that controls excess sebum for blemish-free skin.", "https://skinshop.pk/cdn/shop/products/Santi-Clear-2.jpg?v=1698177618"),
    (12, "Deep Moisture Night Recovery Cream", "Skincare", "Moisturizers & Creams", 2250, "Dry / Normal", "Rich overnight hydrating recovery cream that deeply repairs and plumps skin while you sleep.", "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcRlh5Z9jdNlh9z3VO2svTedn7-peL9aVs2k9o3Sb1PO_Q&s=10"),
    (13, "Liplight Lip Protection Balm", "Skincare", "Lip Care", 1750, "All Skin Types", "Nourishing SPF lip treatment balm that heals chapped lips and restores natural rosy softness.", "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcSjPLxRDL6Xj0eZAKs93Ib9cxW1RveOm9VAoeFGPR1gh5tbB_RScIy4bsmC&s=10"),
    (14, "Beauty of Joseon Relief Sunscreen", "Skincare", "Sun Care", 1400, "All Skin Types", "Lightweight Korean rice and probiotics SPF 50+ sunscreen for soothing, hydrating daily sun protection.", "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcRMheWZUfiPASlHCh3B9Cx4y5dSQs9RB1vz-pR7PcgWNg&s=10"),
    (15, "Sugar Velvet Lip Scrub", "Skincare", "Lip Care", 1950, "All Skin Types", "Gentle exfoliating lip polish that removes dry flakes to leave lips silky smooth before lipstick.", "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcRhpSpKJT9T6YRHE3ZIv6-Jbx0nwtzrhqiXAq0tdEvVUw&s=10"),

    # --- MAKEUP (16 - 34) ---
    (16, "e.l.f. Poreless Putty Primer", "Makeup", "Face Makeup", 2850, "All Skin Types", "Velvety pore-blurring face primer by e.l.f. that smooths skin texture and grips makeup all day.", "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcTYoY2aYQlyN3cLWn-vvEUfsnoVKRZtJChLN4Fm2oKLYA&s=10"),
    (17, "Pigmented Glam Eyeshadow Palette", "Makeup", "Eye Makeup", 1850, "All Skin Types", "High-pigment matte and shimmer eyeshadow palette with velvety blendable shades for festive glam.", "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcRQv3A32uZO9-wWiZaTEmjzsRIVW24FRNJZyVc-0photA&s=10"),
    (18, "Nude & Luminous Eyeshadow Palette", "Makeup", "Eye Makeup", 1950, "All Skin Types", "Everyday warm neutral and champagne shimmer eyeshadow palette for soft bridal & daytime looks.", "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcRc0x-hVDGkpHKpa_nkyFme51gFH3yZSXBRUQMxPwe2Bg&s=10"),
    (19, "Luminous Mirror-Shine Lip Gloss", "Makeup", "Lip Makeup", 1750, "All Skin Types", "Non-sticky hydrating lip gloss with ultra-reflective shine for fuller, plumper-looking lips.", "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcRWcItuwxElQiTqnPMllYMVzurpnEbZUFeBx_kyOj5KcA&s=10"),
    (20, "Berry Rose Eyeshadow Palette", "Makeup", "Eye Makeup", 1850, "All Skin Types", "Romantic berry, mauve, and rose-gold eyeshadow shades for rich smoky and evening eye looks.", "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcR60clYM4Oyl7sQOmpAC0xHW8oLHnVve1YuGMpacyvkyg&s=10"),
    (21, "Dior Addict Lip Maximizer Gloss", "Makeup", "Lip Makeup", 1900, "All Skin Types", "Luxury plumping lip gloss infused with cherry oil for 24-hour hydration and mirror-like shine.", "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcTOx6IRkagmIzFDy6wlGN250bQc1XuOIFfwYZLJcQqY9Q&s=10"),
    (22, "Rhode Peptide Hydrating Lip Tint", "Makeup", "Lip Makeup", 2650, "All Skin Types", "Sheer-yet-buildable peptide lip tint that melts onto lips for a glossy, deeply moisturized finish.", "https://shopbeyondborders.pk/cdn/shop/files/RJ-Hero-4-Mobile-1024x.jpg?v=1748325322"),
    (23, "Luminous Pressed Blush & Glow", "Makeup", "Face Makeup", 3200, "All Skin Types", "Silky radiant blush and illuminator duo that gives cheeks a lit-from-within rosy glow.", "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcTITr3cmMLQHheWxEZJ_EYCXI4l9dU9k4mgtGVIFS3aGg&s=10"),
    (24, "Velvet Silk Powder Blush", "Makeup", "Face Makeup", 1350, "All Skin Types", "Finely milled, buildable pressed powder blush for a soft, natural everyday flush.", "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcTqO6WGKH91CJfTCfA-SQPb_RzOKW2Dv4d39eWySPJ2iw&s=10"),
    (25, "Waterproof Precision Eyeliner", "Makeup", "Eye Makeup", 1850, "All Skin Types", "Ultra-black, smudge-proof and waterproof liquid eyeliner pen for sharp winged eye looks.", "https://beautygirl.pk/cdn/shop/files/CopyofHope_22_93dbcee3-1797-4ab9-8237-37f98defa01f.jpg?v=1792256858&width=1920"),
    (26, "HD Volume & Length Mascara", "Makeup", "Eye Makeup", 1650, "All Skin Types", "Clump-free jet-black HD mascara that lifts, curls, and volumizes lashes without flaking.", "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcQYwiJ2YuFbXNgWSnjdmP7tUmeV-kybgGpvEXbzsIsLaA&s=10"),
    (27, "Estee Lauder Double Wear Foundation", "Makeup", "Face Makeup", 1550, "Oily / Combination", "24-hour full-coverage matte liquid foundation that controls oil and stays flawless in heat.", "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcTqhURVWZoUr1h4aFxjhY0gBB-uZp3S2TuvYxHgImqelA&s=10"),
    (28, "3-in-1 Full Coverage Concealer", "Makeup", "Face Makeup", 1750, "All Skin Types", "Crease-proof liquid concealer that brightens under-eyes, covers blemishes, and contours seamlessly.", "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcR6TxdIpO5nmFyWNjG2VvWvMgc0ZRjtZ6J89IVRj9byuQ&s=10"),
    (29, "Soft-Focus Pressed Compact Powder", "Makeup", "Face Makeup", 2400, "Oily / Combination", "Oil-absorbing micro-fine pressed setting powder for a smooth, shine-free airbrushed finish.", "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcTlEVxCMoEnCBUWkg7hOI3zUsQfZwTcYqmzMhsHYwf1Xg&s=10"),
    (30, "4-in-1 HD Highlighter Palette", "Makeup", "Face Makeup", 2250, "All Skin Types", "Micro-fine HD illuminating highlighter palette by Mocallure for a blinding glass-skin glow.", "https://www.urbanbeauty.pk/cdn/shop/files/MocallurePreciseBrighteningHighlighterHDFinishShade02_2000x.jpg?v=1778258227"),
    (31, "Rose-Berry Velvet Lipstick", "Makeup", "Lip Makeup", 1600, "All Skin Types", "Creamy, richly pigmented rose-berry bullet lipstick with comfortable satin-matte wear.", "https://i.makeup.ae/o/od/od7qerowox0t.jpg"),
    (32, "Stay-All-Day Liquid Matte Lipstick", "Makeup", "Lip Makeup", 1750, "All Skin Types", "Transfer-proof weightless liquid matte lipstick in Celeste Glam's signature rose-maroon shade.", "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcQjczBKad6YU3bWI572QpjmfkRFZkTwJA-TNjYNjurcxA&s=10"),
    (33, "Peel-Off Glossy Nail Paint", "Makeup", "Nails", 1800, "All Skin Types", "Quick-dry, breathable peel-off nail enamel with high-gloss salon shine—no remover needed.", "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcSIMbXMk6CyFOfmMMvXE3cVnpfUYXVScSAFDsilxWOEhA&s=10"),
    (34, "Velvet Matte Nail Polish", "Makeup", "Nails", 1450, "All Skin Types", "Chip-resistant luxury nail polish with a chic modern velvet-matte finish.", "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcT1jgeA1QmzmqSuh_mS7mhO1S2vU7sYHdFhM4MBgv7umg&s=10"),
]


def draw_fallback_image(pid, name):
    hue = ((pid * 37) % 360) / 360.0
    r, g, b = colorsys.hls_to_rgb(hue, 0.93, 0.45)
    bg = (int(r * 255), int(g * 255), int(b * 255))

    ar, ag, ab = colorsys.hls_to_rgb(((pid * 53 + 330) % 360) / 360.0, 0.42, 0.72)
    accent = (int(ar * 255), int(ag * 255), int(ab * 255))
    gold = (212, 175, 55)

    img = Image.new("RGB", (500, 500), bg)
    draw = ImageDraw.Draw(img)
    draw.ellipse([145, 395, 355, 425], fill=(225, 200, 210))

    n = name.lower()
    if "eyeliner" in n:
        draw.rectangle([238, 130, 262, 375], fill=accent, outline=(60, 10, 25), width=2)
        draw.polygon([(238, 130), (262, 130), (250, 85)], fill=(245, 215, 190))
        draw.rectangle([238, 340, 262, 375], fill=gold)
    elif "lipstick" in n or "lip tint" in n:
        draw.rectangle([215, 240, 285, 395], fill=(40, 10, 20), outline=gold, width=3)
        draw.rectangle([225, 185, 275, 240], fill=gold)
        draw.polygon([(230, 185), (270, 185), (270, 125), (230, 145)], fill=accent)
    elif "gloss" in n or "mascara" in n or "concelor" in n or "nail" in n:
        draw.rounded_rectangle([218, 195, 282, 395], radius=14, fill=accent, outline=(255, 255, 255), width=3)
        draw.rectangle([222, 110, 278, 195], fill=gold)
    elif "serum" in n or "sunscreen" in n:
        draw.rounded_rectangle([200, 205, 300, 395], radius=22, fill=accent, outline=(255, 255, 255), width=3)
        draw.rectangle([225, 165, 275, 205], fill=gold)
        draw.rounded_rectangle([235, 105, 265, 165], radius=12, fill=(255, 255, 255), outline=gold, width=2)
    elif "cream" in n or "moisturizer" in n or "scrub" in n:
        draw.rounded_rectangle([165, 235, 335, 385], radius=26, fill=(255, 255, 255), outline=accent, width=4)
        draw.rounded_rectangle([160, 195, 340, 240], radius=14, fill=accent)
    elif "pallate" in n or "eyeshadow" in n or "powder" in n or "highlighter" in n or "blush" in n:
        draw.rounded_rectangle([150, 150, 350, 360], radius=24, fill=(75, 10, 30), outline=gold, width=4)
        draw.ellipse([185, 185, 315, 325], fill=accent, outline=(255, 255, 255), width=3)
    else:
        draw.rounded_rectangle([195, 180, 305, 395], radius=20, fill=(255, 255, 255), outline=accent, width=4)
        draw.rectangle([225, 125, 275, 180], fill=accent)

    filename = f"p{pid}.jpg"
    img.save(os.path.join(IMAGES_DIR, filename), "JPEG", quality=92)


# 1. Generate all 34 local fallback studio images
for p in PRODUCTS:
    draw_fallback_image(p[0], p[1])
print("1/2: Generated 34 local studio fallback images in static/images/.")

# 2. Insert all 34 products into MySQL database
conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password="sidra37802240",          # Update if your MySQL Workbench root has a password
    database="celeste_glam_db"
)
cursor = conn.cursor()

sql = """
INSERT INTO Products (id, name, category, sub_category, price, skin_type, description, image)
VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
ON DUPLICATE KEY UPDATE
    name = VALUES(name),
    category = VALUES(category),
    sub_category = VALUES(sub_category),
    price = VALUES(price),
    skin_type = VALUES(skin_type),
    description = VALUES(description),
    image = VALUES(image)
"""

for p in PRODUCTS:
    cursor.execute(sql, p)

conn.commit()
cursor.close()
conn.close()
print("2/2: Inserted all 34 products into MySQL 'celeste_glam_db'!")