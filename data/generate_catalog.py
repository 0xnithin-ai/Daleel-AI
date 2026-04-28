# data/generate_catalog.py

import json
import random
from pathlib import Path

random.seed(42)  # reproducibility

CATALOG_TEMPLATE = [
    # ── Feeding ────────────────────────────────────────────────────────────────
    {"name": "Chicco Easy Meal High Chair", "brand": "Chicco", "price_aed": 349,
     "category": "Feeding", "age_range": "6m-3y",
     "tags": ["high chair", "starting solids", "feeding", "weaning"]},
    {"name": "Munchkin Stay Put Suction Bowl Set (3pk)", "brand": "Munchkin",
     "price_aed": 89, "category": "Feeding", "age_range": "4m+",
     "tags": ["suction bowl", "weaning", "starting solids", "BPA-free"]},
    {"name": "BÉABA Babycook Neo Baby Food Maker", "brand": "BÉABA",
     "price_aed": 649, "category": "Feeding", "age_range": "4m+",
     "tags": ["baby food processor", "steam cooker", "starting solids", "blender"]},
    {"name": "NUK Silicone First Spoons (2pk)", "brand": "NUK", "price_aed": 45,
     "category": "Feeding", "age_range": "4m+",
     "tags": ["silicone spoon", "weaning spoon", "starting solids"]},
    {"name": "Philips Avent Anti-Colic Bottle (260ml)", "brand": "Philips Avent",
     "price_aed": 69, "category": "Feeding", "age_range": "0m+",
     "tags": ["bottle", "anti-colic", "newborn", "feeding"]},
    {"name": "Tommee Tippee Sippy Cup (230ml)", "brand": "Tommee Tippee",
     "price_aed": 55, "category": "Feeding", "age_range": "6m+",
     "tags": ["sippy cup", "straw cup", "starting solids", "weaning"]},
    {"name": "Munchkin Miracle 360 Trainer Cup", "brand": "Munchkin",
     "price_aed": 79, "category": "Feeding", "age_range": "6m+",
     "tags": ["sippy cup", "trainer cup", "weaning"]},

    # ── Nursing ────────────────────────────────────────────────────────────────
    {"name": "My Brest Friend Original Nursing Pillow", "brand": "My Brest Friend",
     "price_aed": 279, "category": "Nursing", "age_range": "newborn",
     "tags": ["nursing pillow", "breastfeeding", "newborn"]},
    {"name": "Medela Pump In Style MaxFlow Breast Pump", "brand": "Medela",
     "price_aed": 1299, "category": "Nursing", "age_range": "newborn+",
     "tags": ["breast pump", "electric pump", "pumping", "return to work"]},
    {"name": "Haakaa Silicone Manual Breast Pump (150ml)", "brand": "Haakaa",
     "price_aed": 89, "category": "Nursing", "age_range": "newborn+",
     "tags": ["breast pump", "manual pump", "nursing"]},
    {"name": "Lansinoh Milk Storage Bags (25pk)", "brand": "Lansinoh",
     "price_aed": 59, "category": "Nursing", "age_range": "newborn+",
     "tags": ["milk storage bags", "pumping", "breastmilk", "return to work"]},
    {"name": "Medela Nursing Bra — Seamless Comfort", "brand": "Medela",
     "price_aed": 149, "category": "Nursing", "age_range": "nursing",
     "tags": ["nursing bra", "breastfeeding", "maternity"]},

    # ── Sleep ──────────────────────────────────────────────────────────────────
    {"name": "Graco Pack 'n Play Newborn Bassinet", "brand": "Graco",
     "price_aed": 549, "category": "Sleep", "age_range": "0-3m",
     "tags": ["bassinet", "newborn sleep", "co-sleeper", "pack n play"]},
    {"name": "Aden + Anais Muslin Swaddle Blankets (4pk)", "brand": "Aden + Anais",
     "price_aed": 199, "category": "Sleep", "age_range": "0-3m",
     "tags": ["swaddle", "muslin", "newborn", "sleep sack", "swaddle blanket"]},
    {"name": "HALO SleepSack Wearable Blanket (S)", "brand": "HALO",
     "price_aed": 129, "category": "Sleep", "age_range": "0-6m",
     "tags": ["sleep sack", "wearable blanket", "swaddle", "newborn"]},
    {"name": "Chicco Next2Me Magic Co-Sleeping Crib", "brand": "Chicco",
     "price_aed": 999, "category": "Sleep", "age_range": "0-6m",
     "tags": ["crib", "co-sleeper", "bassinet", "newborn sleep"]},

    # ── Safety ─────────────────────────────────────────────────────────────────
    {"name": "Dreambaby Retractable Gate (76-82cm)", "brand": "Dreambaby",
     "price_aed": 249, "category": "Safety", "age_range": "6m-2y",
     "tags": ["baby gate", "stair gate", "baby proofing", "crawling"]},
    {"name": "Safety 1st Outlet Plug Covers (36pk)", "brand": "Safety 1st",
     "price_aed": 39, "category": "Safety", "age_range": "6m+",
     "tags": ["outlet covers", "baby proofing", "electrical safety", "crawling"]},
    {"name": "Dreambaby Foam Corner Guards (4pk)", "brand": "Dreambaby",
     "price_aed": 49, "category": "Safety", "age_range": "6m+",
     "tags": ["corner guards", "edge guards", "baby proofing", "crawling"]},
    {"name": "Infantino Grow-With-Me 4-in-1 Walker", "brand": "Infantino",
     "price_aed": 319, "category": "Safety", "age_range": "9m-2y",
     "tags": ["push walker", "walking toy", "baby walker", "pull to stand"]},

    # ── Skincare & Bath ────────────────────────────────────────────────────────
    {"name": "Mustela Gentle Cleansing Gel (500ml)", "brand": "Mustela",
     "price_aed": 89, "category": "Skincare", "age_range": "0m+",
     "tags": ["baby wash", "baby skincare", "gentle cleanser", "newborn"]},
    {"name": "Cetaphil Baby Moisturising Lotion (400ml)", "brand": "Cetaphil",
     "price_aed": 79, "category": "Skincare", "age_range": "0m+",
     "tags": ["baby lotion", "moisturiser", "baby skincare", "newborn"]},
    {"name": "Angelcare Soft Touch Baby Bath Support", "brand": "Angelcare",
     "price_aed": 149, "category": "Bath", "age_range": "0-6m",
     "tags": ["bath support", "baby bath", "newborn", "bath seat"]},
    {"name": "Skip Hop Moby Smart Sling 3-Stage Tub", "brand": "Skip Hop",
     "price_aed": 199, "category": "Bath", "age_range": "0-2y",
     "tags": ["baby bath tub", "bath tub", "bath seat", "bath toys"]},

    # ── Play & Development ─────────────────────────────────────────────────────
    {"name": "Skip Hop Vibrant Village Activity Gym", "brand": "Skip Hop",
     "price_aed": 379, "category": "Play", "age_range": "0-12m",
     "tags": ["play mat", "activity gym", "tummy time", "sensory", "newborn play"]},
    {"name": "Nuby Garden Fresh Fruitsicles Teether (4pk)", "brand": "Nuby",
     "price_aed": 59, "category": "Teething", "age_range": "4m+",
     "tags": ["teether", "teething toy", "sensory", "BPA-free"]},
    {"name": "Fisher-Price Laugh & Learn Smart Stages Chair", "brand": "Fisher-Price",
     "price_aed": 199, "category": "Play", "age_range": "9m-3y",
     "tags": ["learning toy", "musical toy", "toddler toy", "educational"]},
    {"name": "Manhattan Toy Winkel Rattle & Sensory Toy", "brand": "Manhattan Toy",
     "price_aed": 89, "category": "Play", "age_range": "3m-2y",
     "tags": ["rattle", "sensory toy", "teether", "soft toy"]},
    {"name": "VTech Baby Sort & Discover Activity Cube", "brand": "VTech",
     "price_aed": 149, "category": "Play", "age_range": "6m-3y",
     "tags": ["shape sorter", "stacking toys", "educational", "activity cube"]},
    {"name": "Melissa & Doug Wooden Stacking Rainbow", "brand": "Melissa & Doug",
     "price_aed": 129, "category": "Play", "age_range": "12m+",
     "tags": ["stacking toys", "wooden toy", "educational", "toddler"]},

    # ── Diapering ──────────────────────────────────────────────────────────────
    {"name": "Pampers Newborn Nappies Size 1 (84pk)", "brand": "Pampers",
     "price_aed": 89, "category": "Diapering", "age_range": "0-3m",
     "tags": ["newborn diapers", "nappies", "disposable diapers", "newborn"]},
    {"name": "Huggies Ultra Comfort Newborn Nappies (84pk)", "brand": "Huggies",
     "price_aed": 85, "category": "Diapering", "age_range": "0-3m",
     "tags": ["newborn diapers", "nappies", "newborn", "diapering"]},

    # ── Toddler ────────────────────────────────────────────────────────────────
    {"name": "Radio Flyer Classic Red Tricycle", "brand": "Radio Flyer",
     "price_aed": 399, "category": "Outdoor Play", "age_range": "12m-3y",
     "tags": ["ride-on toys", "tricycle", "outdoor", "toddler"]},
    {"name": "Summer Infant My Fun Potty", "brand": "Summer Infant",
     "price_aed": 119, "category": "Potty Training", "age_range": "18m+",
     "tags": ["potty training seat", "potty", "toilet training", "toddler"]},
    {"name": "Ergobaby 360 All-Position Baby Carrier", "brand": "Ergobaby",
     "price_aed": 699, "category": "Carriers", "age_range": "0m-4y",
     "tags": ["baby carrier", "ergonomic carrier", "babywearing"]},
    {"name": "Doona Infant Car Seat + Stroller", "brand": "Doona",
     "price_aed": 2199, "category": "Travel", "age_range": "0-13kg",
     "tags": ["stroller", "car seat", "travel system", "newborn", "infant"]},
    {"name": "Maxi-Cosi Pria 85 Convertible Car Seat", "brand": "Maxi-Cosi",
     "price_aed": 899, "category": "Travel", "age_range": "0-4y",
     "tags": ["car seat", "convertible car seat", "safety", "newborn", "toddler"]},
    {"name": "Chicco Bravo Trio Travel System", "brand": "Chicco",
     "price_aed": 1599, "category": "Travel", "age_range": "0-3y",
     "tags": ["stroller", "travel system", "pram", "buggy", "newborn"]},
    {"name": "Baby Bjorn Baby Monitor 330A", "brand": "Baby Bjorn",
     "price_aed": 599, "category": "Monitoring", "age_range": "0m+",
     "tags": ["baby monitor", "audio monitor", "newborn", "sleep monitoring"]},
    {"name": "Owlet Smart Sock 3 Baby Monitor", "brand": "Owlet",
     "price_aed": 1199, "category": "Monitoring", "age_range": "0-18m",
     "tags": ["baby monitor", "smart monitor", "oxygen monitoring", "newborn"]},
]


def generate_catalog(n: int = 200) -> list[dict]:
    """Expand and randomise from template to build a realistic catalog."""
    catalog = []
    template_cycle = (CATALOG_TEMPLATE * (n // len(CATALOG_TEMPLATE) + 2))[:n]

    for i, item in enumerate(template_cycle):
        entry = item.copy()
        entry["id"] = f"MW-{i + 1:05d}"
        entry["in_stock"] = random.random() > 0.1          # 90% in stock
        entry["rating"] = round(random.uniform(3.5, 5.0), 1)
        entry["review_count"] = random.randint(12, 840)
        # Slight price variation to simulate SKUs
        entry["price_aed"] = round(item["price_aed"] * random.uniform(0.9, 1.1), 0)
        catalog.append(entry)

    return catalog


if __name__ == "__main__":
    out_dir = Path(__file__).resolve().parent
    out_path = out_dir / "catalog.json"
    catalog = generate_catalog(200)
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(catalog, f, indent=2, ensure_ascii=False)
    print(f"[OK] Generated {len(catalog)} products -> {out_path}")
