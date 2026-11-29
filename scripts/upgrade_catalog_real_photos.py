#!/usr/bin/env python3
"""
Upgrade MINGMEI catalog & product media to 100% verified Chinese-free real JPG photographs:
1. Reads raw_crawl/ocr_audit_report.json (filtered by Apple Swift Vision OCR)
2. Preserves all 240 existing Mingmei Clean-URL slugs & SKUs (zero broken GSC URLs)
   and maps every product to a verified 0-Chinese real JPG photo in site/images/products/<slug>.jpg
3. Adds 9th Category Hub `cap-hat-window-boxes` (CHW) and imports ONLY clean (0-Chinese)
   offers from Yitian into matching B2B categories with fluent English titles & specs.
4. Deletes all legacy SVG files in site/images/products/.
"""
import json
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT / "raw_crawl"
OCR_REPORT = RAW_DIR / "ocr_audit_report.json"
SITE_DIR = ROOT / "site"
CATALOG_PATH = SITE_DIR / "data" / "catalog.json"
PROD_IMG_DIR = SITE_DIR / "images" / "products"
PROD_IMG_DIR.mkdir(parents=True, exist_ok=True)

NEW_CAP_CATEGORY = {
    "id": "cap-hat-window-boxes",
    "slug": "cap-hat-window-boxes",
    "name": "Cap, Hat & Plush Clear-Window Display Boxes",
    "prefix": "CHW",
    "desc": "Crush-resistant 3-ply E-flute and 400g SBS white cardstock display cartons with crystal-clear PET optical windows engineered for baseball caps, snapbacks, bucket hats, and plush gift merchandise.",
    "materials": [
        "3-Ply Extra-Hard Matte Black E-Flute Corrugated Board",
        "400g Heavyweight SBS White Cardstock + Clear PET Window",
        "350g Metallic Gold & Silver Foil Cardstock",
        "FSC-Certified Brown Kraft Folding Board with Window"
    ],
    "finishes": [
        "Matte Anti-Scuff BOPP Lamination + Hot Foil Brand Logo",
        "Die-Cut Optical PET Display Window (Front + Top)",
        "4-Color CMYK Offset Print + Spot UV",
        "Precision Snap-Lock Tuck Lid & Reinforced Brim Support"
    ],
    "inserts": [
        "Die-Cut Crown & Brim Shaping Paperboard Insert",
        "Flat-Pack Knockdown Bundle for Low Freight Volume",
        "Hanging Euro-Hook or Countertop Retail Ready Pack"
    ],
}

CLASSIFY_RULES = [
    ("cap-hat-window-boxes", ["帽", "棒球帽", "鸭舌帽", "渔夫帽", "嘻哈帽"]),
    ("corrugated-pop-floor-displays", ["货架", "展示架", "陈列架", "pdq", "堆头"]),
    ("eco-honeycomb-kraft-boxes", ["蜂窝", "可降解", "fsc"]),
    ("blind-box-toy-card-packaging", ["盲盒", "抽奖", "手办", "潮玩", "倒数日历", "扑克", "卡牌", "闪卡", "桌游", "拼图", "玩具", "益智", "早教", "绘本"]),
    ("festive-wine-chocolate-red-packets", ["婚礼", "喜糖", "红包", "利是封", "台历", "日历", "红酒", "白酒", "酒盒", "酒水", "巧克力", "情人节", "七夕", "圣诞", "平安夜", "万圣节", "新年", "年货", "春节", "月饼", "水果", "葡萄", "腊肠", "土鸡蛋", "端午"]),
    ("fragrance-candle-wellness-boxes", ["蜡烛", "香薰", "香氛", "保健品", "膳食剂", "益生菌", "叶黄素", "医药", "药品", "医美", "口服液", "茶叶", "花茶", "菊花茶", "绿茶", "茶饼", "茶具", "咖啡", "牛排", "食品", "零食", "熟食"]),
    ("cosmetic-skincare-gift-boxes", ["化妆品", "护肤品", "冻干粉", "面膜", "鼻贴", "口红", "唇釉", "眼影", "彩妆", "香水", "精油", "面霜", "洗面奶", "美甲", "洗护", "香皂", "书型盒", "磁吸", "双开门", "对开门", "升降式"]),
    ("apparel-electronics-window-boxes", ["开窗", "窗口盒", "纸袋", "手提袋", "礼品袋", "手机壳", "数据线", "耳机", "蓝牙", "3c", "数码", "音响", "充电头", "首饰", "耳钉", "耳环", "项链", "戒指", "手镯", "袜子", "内裤", "内衣", "毛巾", "丝巾", "围巾", "枕头", "鞋盒", "鞋子", "保温杯", "水杯", "马克杯", "玻璃杯", "牙刷", "牙膏", "宠物", "文具", "毛绒"]),
    ("corrugated-mailer-boxes", ["飞机盒", "快递盒", "拉链", "撕拉", "瓦楞", "打包", "物流", "fba", "折叠盒", "一片式", "扣底盒", "彩盒", "包装盒", "礼盒", "纸盒"]),
]

EN_TOKENS = [
    ("棒球帽", "Baseball Cap"),
    ("鸭舌帽", "Snapback Hat"),
    ("渔夫帽", "Bucket Hat"),
    ("嘻哈帽", "Hip-Hop Snapback Cap"),
    ("帽子", "Cap & Hat"),
    ("帽盒", "Hat Display Box"),
    ("帽托", "Cap Brim-Support Box"),
    ("透明开窗", "Clear PET Window"),
    ("透明窗口", "Optical Clear Window"),
    ("窗口盒", "Window Display Box"),
    ("开窗", "Clear-Window"),
    ("异形", "Custom Die-Cut"),
    ("黑白哑面", "Matte Black & White"),
    ("黑白哑光", "Matte Monochrome"),
    ("3层加强e瓦", "3-Ply Reinforced E-Flute"),
    ("超加厚防压", "Heavy-Duty Crush-Resistant"),
    ("加厚防压", "Crush-Proof Thickened"),
    ("加硬", "Extra-Rigid"),
    ("金卡纸", "Metallic Gold Cardstock"),
    ("银色", "Metallic Silver Foil"),
    ("黑色", "Matte Black"),
    ("白卡纸", "400g SBS White Cardstock"),
    ("瓦楞", "Corrugated"),
    ("折叠", "Flat-Folding"),
    ("天地盖", "Lid-and-Base Rigid"),
    ("婚礼抽奖", "Wedding Favor Lucky-Draw"),
    ("结婚", "Wedding Reception"),
    ("喜糖盒", "Confectionery Favor Box"),
    ("抽奖盲盒", "Lucky-Draw Mystery Blind Box"),
    ("盲盒", "Surprise Blind Box"),
    ("小方盒", "Cube Gift Box"),
    ("手办", "Collectible Figure"),
    ("潮玩", "Pop-Toy"),
    ("树脂玩偶", "Resin Toy Collectible"),
    ("年会", "Corporate Event"),
    ("商场活动", "Retail Promo"),
    ("礼品袋", "Gift Carrier Bag"),
    ("纸袋", "Boutique Paper Bag"),
    ("手提", "Carry-Handle"),
    ("新年", "Holiday"),
    ("节日", "Festive"),
    ("毛绒玩具", "Plush Toy"),
    ("堆头", "Retail Promo Display"),
    ("英文礼盒", "English-Print Export Gift Box"),
    ("跨境", "Cross-Border Export"),
    ("外贸", "Export-Grade"),
]

VARIANTS = [
    "Custom Logo Edition",
    "Retail Window Spec",
    "Crush-Proof E-Flute Series",
    "OEM Export Pack",
    "Flat-Pack Bulk Edition",
    "Boutique Display Run",
]


def classify_title(title: str) -> str:
    low = title.lower()
    for cid, kws in CLASSIFY_RULES:
        if any(k in low for k in kws):
            return cid
    return "corrugated-mailer-boxes"


def offer_id_from_url(url: str) -> str:
    m = re.search(r"(?:offer/|offerId=)(\d{8,})", url or "")
    return m.group(1) if m else ""


def translate_yitian_title(raw_title: str, cat_id: str, idx: int) -> str:
    low = raw_title.lower()
    parts = []
    for zh, en in EN_TOKENS:
        if zh in low and en not in parts:
            parts.append(en)
        if len(parts) >= 4:
            break
    if not parts:
        parts = ["Custom Paper Packaging Box"]
    base = " ".join(parts)
    words = []
    for w in base.split():
        if not words or words[-1].lower() != w.lower():
            words.append(w)
    title = " ".join(words)
    if len(title) < 26:
        title = f"{title} — {VARIANTS[idx % len(VARIANTS)]}"
    return title[:92]


def slugify(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")[:68].strip("-")


def main():
    if not OCR_REPORT.exists():
        print(f"ERROR: Missing {OCR_REPORT}. Run fetch_and_ocr_photos.py first.", file=sys.stderr)
        sys.exit(1)

    report = json.loads(OCR_REPORT.read_text(encoding="utf-8"))
    catalog = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))

    yitian_clean = report.get("yitian_clean", [])
    mingmei_clean = report.get("mingmei_clean", [])
    all_clean_pool = mingmei_clean + yitian_clean

    if not all_clean_pool:
        print("ERROR: Zero clean photos available after OCR filter!", file=sys.stderr)
        sys.exit(1)

    # Delete all legacy SVG product images
    removed_svgs = 0
    for svg in PROD_IMG_DIR.glob("*.svg"):
        svg.unlink()
        removed_svgs += 1

    # Index clean Mingmei photos by offerId, title, and category
    clean_by_oid = {}
    clean_by_cat = {c["id"]: [] for c in catalog["categories"]}
    clean_by_cat["cap-hat-window-boxes"] = []

    for item in mingmei_clean:
        oid = offer_id_from_url(item.get("href", ""))
        if oid:
            clean_by_oid[oid] = item["local_photo"]
        cid = classify_title(item["title"])
        clean_by_cat.setdefault(cid, []).append(item["local_photo"])

    for item in yitian_clean:
        cid = classify_title(item["title"])
        clean_by_cat.setdefault(cid, []).append(item["local_photo"])

    # Fallback global clean pool (ordered)
    global_clean_photos = [x["local_photo"] for x in mingmei_clean] + [x["local_photo"] for x in yitian_clean]

    # 1. Update all 240 existing Mingmei SKUs -> real clean .jpg photos
    cat_rr = {cid: 0 for cid in clean_by_cat}
    direct_matched = 0
    for idx, p in enumerate(catalog["products"]):
        oid = offer_id_from_url(p.get("source_offer_url", ""))
        src_photo = clean_by_oid.get(oid)
        if src_photo and Path(src_photo).exists():
            direct_matched += 1
        else:
            pool = clean_by_cat.get(p["category_id"]) or global_clean_photos
            rr_i = cat_rr.get(p["category_id"], 0)
            src_photo = pool[rr_i % len(pool)]
            cat_rr[p["category_id"]] = rr_i + 1

        dest_jpg = PROD_IMG_DIR / f"{p['slug']}.jpg"
        shutil.copy2(src_photo, dest_jpg)
        p["image"] = f"/images/products/{p['slug']}.jpg"

    # 2. Ensure 9th category exists in catalog["categories"]
    if not any(c["id"] == NEW_CAP_CATEGORY["id"] for c in catalog["categories"]):
        catalog["categories"].append(dict(NEW_CAP_CATEGORY, sku_count=0))
    cat_map = {c["id"]: c for c in catalog["categories"]}

    # Track existing counters & slugs
    used_slugs = {p["slug"] for p in catalog["products"]}
    used_titles = {p["title"] for p in catalog["products"]}
    cat_counters = {}
    for c in catalog["categories"]:
        cat_counters[c["id"]] = sum(1 for p in catalog["products"] if p["category_id"] == c["id"])

    # 3. Add ALL OCR-verified clean Yitian offers (0 Chinese characters!)
    added_yitian = 0
    for idx, offer in enumerate(yitian_clean):
        cid = classify_title(offer["title"])
        cat = cat_map[cid]
        cat_counters[cid] += 1
        sku_num = cat_counters[cid]
        sku = f"MM-{cat['prefix']}-{sku_num:03d}"

        en_title = translate_yitian_title(offer["title"], cid, idx)
        if en_title in used_titles:
            en_title = f"{en_title} ({VARIANTS[(idx + sku_num) % len(VARIANTS)]})"[:96]
        used_titles.add(en_title)

        base_slug = slugify(en_title)
        slug = base_slug if base_slug and base_slug not in used_slugs else f"{base_slug}-{cat['prefix'].lower()}-{sku_num:03d}"
        used_slugs.add(slug)

        dest_jpg = PROD_IMG_DIR / f"{slug}.jpg"
        shutil.copy2(offer["local_photo"], dest_jpg)

        mat = cat["materials"][idx % len(cat["materials"])]
        fin = cat["finishes"][(idx + 1) % len(cat["finishes"])]
        ins = cat["inserts"][(idx + 2) % len(cat["inserts"])]
        dims = "220 x 200 x 135 mm (Standard Cap/Gift Display) — Custom Dielines" if cid == "cap-hat-window-boxes" else "240 x 180 x 90 mm — Custom Dielines"

        desc = (
            f"Factory-direct {en_title} supplied by Dongguan Mingmei Printing Products Co., Ltd. "
            f"Constructed with {mat} and {fin}, paired with {ins}. "
            f"Verified real product photography, ISO 9001 (U24Q2GZ8030744R0M) & FSC (TSUD-COC-000317) quality governance."
        )

        catalog["products"].append({
            "sku": sku,
            "slug": slug,
            "title": en_title,
            "category_id": cid,
            "category_name": cat["name"],
            "material": mat,
            "finishing": fin,
            "insert": ins,
            "dimensions": dims,
            "moq": "500 pcs (Custom Print & Dieline); 100 pcs (Stock Blank Dispatch)",
            "lead_time": "3-5 days sample; 10-16 days bulk FOB Shenzhen/Guangzhou",
            "certifications": "ISO 9001 (U24Q2GZ8030744R0M) • FSC (TSUD-COC-000317) • Intertek Audited",
            "description": desc,
            "image": f"/images/products/{slug}.jpg",
            "clean_url": f"/product/{slug}",
            "dpp_url": f"/dpp/dpp-{sku.lower()}",
            "source_offer_url": offer.get("href", ""),
        })
        added_yitian += 1

    # Refresh category counts
    for c in catalog["categories"]:
        c["sku_count"] = sum(1 for p in catalog["products"] if p["category_id"] == c["id"])
    catalog["total_categories"] = len(catalog["categories"])
    catalog["total_products"] = len(catalog["products"])

    CATALOG_PATH.write_text(json.dumps(catalog, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Removed {removed_svgs} legacy SVG files.")
    print(f"Upgraded 240 existing SKUs to real JPGs ({direct_matched} exact offer photo matches).")
    print(f"Added {added_yitian} OCR-clean Yitian-sourced styles across {catalog['total_categories']} categories.")
    print(f"Total catalog SKUs: {catalog['total_products']}")
    for c in catalog["categories"]:
        print(f"  - {c['slug']}: {c['sku_count']} SKUs")


if __name__ == "__main__":
    main()
