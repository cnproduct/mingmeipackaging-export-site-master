#!/usr/bin/env python3
"""
Generate dual-contrast vector brand assets (SVG logos, favicon, manifest, OG cover)
and category-specific standalone vector SVGs (800x600, zero external filters/Chinese text)
for Dongguan Mingmei Printing Products Co., Ltd. (MINGMEI / paperpackageoem.com).
"""
import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE_DIR = ROOT / "site"
DATA_DIR = SITE_DIR / "data"
IMG_DIR = SITE_DIR / "images"
PRODUCTS_IMG_DIR = IMG_DIR / "products"

IMG_DIR.mkdir(parents=True, exist_ok=True)
PRODUCTS_IMG_DIR.mkdir(parents=True, exist_ok=True)

with open(ROOT / "mingmei_site_config.json", "r", encoding="utf-8") as f:
    CONFIG = json.load(f)

# 1. Dual-Contrast Vector Logos (Forest Emerald #0F4C3A + Champagne Brass #C8A24A + Obsidian Slate #0F172A)
LOGO_SVG = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 540 120" width="540" height="120">
  <defs>
    <linearGradient id="mmEmerald" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#166850"/>
      <stop offset="100%" stop-color="#0A3528"/>
    </linearGradient>
    <linearGradient id="mmBrass" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#E5C778"/>
      <stop offset="100%" stop-color="#B08A34"/>
    </linearGradient>
  </defs>
  <g transform="translate(14, 14)">
    <polygon points="46,4 88,24 46,44 4,24" fill="url(#mmEmerald)" stroke="#1E7D60" stroke-width="1.5"/>
    <polygon points="4,24 46,44 46,88 4,68" fill="#0A3528"/>
    <polygon points="88,24 46,44 46,88 88,68" fill="#0F4C3A"/>
    <polyline points="20,38 20,18 46,32 72,18 72,38" fill="none" stroke="url(#mmBrass)" stroke-width="4" stroke-linejoin="round" stroke-linecap="round"/>
    <circle cx="46" cy="18" r="4.5" fill="url(#mmBrass)"/>
  </g>
  <text x="122" y="58" font-family="Georgia, 'Times New Roman', serif" font-size="42" font-weight="700" letter-spacing="4" fill="#0F172A">MINGMEI</text>
  <text x="125" y="86" font-family="'Helvetica Neue', Arial, sans-serif" font-size="13" font-weight="700" letter-spacing="4.5" fill="#0F4C3A">PRINTING &amp; PACKAGING OEM</text>
</svg>"""

LOGO_LIGHT_SVG = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 540 120" width="540" height="120">
  <defs>
    <linearGradient id="mmEmeraldLight" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#228B6B"/>
      <stop offset="100%" stop-color="#0F4C3A"/>
    </linearGradient>
    <linearGradient id="mmBrassLight" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#F2D98D"/>
      <stop offset="100%" stop-color="#C8A24A"/>
    </linearGradient>
  </defs>
  <g transform="translate(14, 14)">
    <polygon points="46,4 88,24 46,44 4,24" fill="url(#mmEmeraldLight)" stroke="#34A885" stroke-width="1.5"/>
    <polygon points="4,24 46,44 46,88 4,68" fill="#0F4C3A"/>
    <polygon points="88,24 46,44 46,88 88,68" fill="#166850"/>
    <polyline points="20,38 20,18 46,32 72,18 72,38" fill="none" stroke="url(#mmBrassLight)" stroke-width="4" stroke-linejoin="round" stroke-linecap="round"/>
    <circle cx="46" cy="18" r="4.5" fill="url(#mmBrassLight)"/>
  </g>
  <text x="122" y="58" font-family="Georgia, 'Times New Roman', serif" font-size="42" font-weight="700" letter-spacing="4" fill="#FFFFFF">MINGMEI</text>
  <text x="125" y="86" font-family="'Helvetica Neue', Arial, sans-serif" font-size="13" font-weight="700" letter-spacing="4.5" fill="#E5C778">PRINTING &amp; PACKAGING OEM</text>
</svg>"""

FAVICON_SVG = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100" width="100" height="100">
  <rect width="100" height="100" rx="20" fill="#0F172A"/>
  <g transform="translate(6, 6)">
    <polygon points="44,8 80,26 44,44 8,26" fill="#166850"/>
    <polygon points="8,26 44,44 44,80 8,62" fill="#0A3528"/>
    <polygon points="80,26 44,44 44,80 80,62" fill="#0F4C3A"/>
    <polyline points="22,40 22,22 44,34 66,22 66,40" fill="none" stroke="#E5C778" stroke-width="4.5" stroke-linejoin="round" stroke-linecap="round"/>
  </g>
</svg>"""

OG_COVER_SVG = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 630" width="1200" height="630">
  <rect width="1200" height="630" fill="#0F172A"/>
  <rect x="0" y="0" width="1200" height="12" fill="#C8A24A"/>
  <rect x="60" y="60" width="1080" height="510" rx="16" fill="#0A3528" stroke="#1E7D60" stroke-width="2"/>
  <text x="110" y="160" font-family="'Helvetica Neue', Arial, sans-serif" font-size="22" font-weight="700" letter-spacing="4" fill="#E5C778">DONGGUAN MINGMEI PRINTING PRODUCTS CO., LTD.</text>
  <text x="110" y="250" font-family="Georgia, serif" font-size="56" font-weight="700" fill="#FFFFFF">Custom Paper Packaging</text>
  <text x="110" y="325" font-family="Georgia, serif" font-size="56" font-weight="700" fill="#FFFFFF">&amp; Corrugated Mailer OEM</text>
  <text x="110" y="405" font-family="'Helvetica Neue', Arial, sans-serif" font-size="26" fill="#CBD5E1">18,300 m² Facility • ISO 9001 • FSC Certified • Intertek Audited</text>
  <rect x="110" y="455" width="380" height="58" rx="8" fill="#C8A24A"/>
  <text x="142" y="492" font-family="'Helvetica Neue', Arial, sans-serif" font-size="22" font-weight="700" fill="#0F172A">FOB Shenzhen / Guangzhou Port</text>
</svg>"""

(IMG_DIR / "logo.svg").write_text(LOGO_SVG, encoding="utf-8")
(IMG_DIR / "logo-light.svg").write_text(LOGO_LIGHT_SVG, encoding="utf-8")
(IMG_DIR / "favicon.svg").write_text(FAVICON_SVG, encoding="utf-8")
(IMG_DIR / "og-cover.svg").write_text(OG_COVER_SVG, encoding="utf-8")
(SITE_DIR / "favicon.ico").write_text(FAVICON_SVG, encoding="utf-8")

MANIFEST = {
    "name": f"{CONFIG['name_en']} - Custom Paper Packaging & Mailer Boxes",
    "short_name": "MINGMEI Packaging",
    "icons": [{"src": "/images/favicon.svg", "sizes": "any", "type": "image/svg+xml"}],
    "theme_color": CONFIG["primary_color"],
    "background_color": "#F8FAFC",
    "display": "standalone",
    "start_url": "/",
}
(SITE_DIR / "site.webmanifest").write_text(json.dumps(MANIFEST, indent=2), encoding="utf-8")

# 2. Category-Specific Product Vector Renderers (Zero <feDropShadow>, explicit 800x600)
THEMES = {
    "corrugated-mailer-boxes": {"pri": "#0F4C3A", "sec": "#0A3528", "acc": "#C8A24A", "bg": "#F0F7F4", "shape": "mailer"},
    "cosmetic-skincare-gift-boxes": {"pri": "#7C2D50", "sec": "#4A1830", "acc": "#E5C778", "bg": "#FDF4F7", "shape": "magnetic"},
    "blind-box-toy-card-packaging": {"pri": "#1D4ED8", "sec": "#1E3A8A", "acc": "#FBBF24", "bg": "#EFF6FF", "shape": "blind_box"},
    "fragrance-candle-wellness-boxes": {"pri": "#1E293B", "sec": "#0F172A", "acc": "#D4AF37", "bg": "#F8FAFC", "shape": "lid_off"},
    "eco-honeycomb-kraft-boxes": {"pri": "#854D0E", "sec": "#5C3508", "acc": "#166850", "bg": "#FEFCE8", "shape": "honeycomb"},
    "apparel-electronics-window-boxes": {"pri": "#0369A1", "sec": "#0C4A6E", "acc": "#38BDF8", "bg": "#F0F9FF", "shape": "window"},
    "corrugated-pop-floor-displays": {"pri": "#B45309", "sec": "#78350F", "acc": "#FDE68A", "bg": "#FFFBEB", "shape": "pop_display"},
    "festive-wine-chocolate-red-packets": {"pri": "#991B1B", "sec": "#641212", "acc": "#F5D77F", "bg": "#FEF2F2", "shape": "festive"},
}


def render_shape(shape: str, pri: str, sec: str, acc: str) -> str:
    if shape == "mailer":
        return f"""
        <polygon points="180,430 430,500 660,390 410,325" fill="#CBD5E1" opacity="0.5"/>
        <polygon points="170,295 400,210 620,285 390,375" fill="{pri}"/>
        <polygon points="170,295 390,375 390,455 170,370" fill="{sec}"/>
        <polygon points="390,375 620,285 620,365 390,455" fill="{pri}"/>
        <polygon points="400,210 610,125 630,275 415,355" fill="#FFFFFF" stroke="{pri}" stroke-width="4"/>
        <polygon points="420,218 592,150 608,262 432,330" fill="#F1F5F9"/>
        <line x1="210" y1="312" x2="365" y2="365" stroke="{acc}" stroke-width="6" stroke-dasharray="10 6"/>
        <rect x="285" y="255" width="160" height="44" rx="6" fill="{acc}" transform="skewY(-18) translate(-35, 110)"/>
        """
    if shape == "magnetic":
        return f"""
        <polygon points="180,450 430,515 650,410 400,345" fill="#CBD5E1" opacity="0.5"/>
        <polygon points="180,260 400,185 620,260 400,340" fill="{pri}"/>
        <polygon points="180,260 400,340 400,445 180,365" fill="{sec}"/>
        <polygon points="400,340 620,260 620,365 400,445" fill="{pri}"/>
        <polygon points="400,340 620,260 620,320 400,400" fill="{acc}" opacity="0.22"/>
        <line x1="270" y1="260" x2="530" y2="260" stroke="{acc}" stroke-width="4"/>
        <circle cx="510" cy="340" r="14" fill="{acc}"/>
        <rect x="330" y="232" width="140" height="32" rx="4" fill="none" stroke="{acc}" stroke-width="3"/>
        """
    if shape == "blind_box":
        return f"""
        <polygon points="210,465 410,520 610,435 410,380" fill="#CBD5E1" opacity="0.5"/>
        <polygon points="230,170 400,115 570,170 400,225" fill="{acc}"/>
        <polygon points="230,170 400,225 400,475 230,420" fill="{pri}"/>
        <polygon points="400,225 570,170 570,420 400,475" fill="{sec}"/>
        <polygon points="260,230 370,265 370,395 260,360" fill="#FFFFFF" opacity="0.92"/>
        <circle cx="315" cy="312" r="34" fill="{acc}"/>
        <line x1="420" y1="225" x2="550" y2="182" stroke="#FFFFFF" stroke-width="5" stroke-dasharray="10 6"/>
        """
    if shape == "lid_off":
        return f"""
        <polygon points="190,460 410,520 640,420 420,360" fill="#CBD5E1" opacity="0.5"/>
        <polygon points="210,245 400,180 590,245 400,315" fill="{sec}"/>
        <polygon points="210,245 400,315 400,445 210,375" fill="{pri}"/>
        <polygon points="400,315 590,245 590,375 400,445" fill="{sec}"/>
        <polygon points="195,215 400,145 605,215 400,285" fill="{pri}" stroke="{acc}" stroke-width="2.5"/>
        <polygon points="195,215 400,285 400,325 195,255" fill="{sec}"/>
        <polygon points="400,285 605,215 605,255 400,325" fill="{pri}"/>
        <rect x="335" y="198" width="130" height="32" rx="4" fill="none" stroke="{acc}" stroke-width="3"/>
        """
    if shape == "honeycomb":
        return f"""
        <polygon points="190,455 410,515 640,415 420,355" fill="#CBD5E1" opacity="0.5"/>
        <polygon points="195,250 400,175 605,250 400,325" fill="#D4A373"/>
        <polygon points="195,250 400,325 400,435 195,360" fill="{pri}"/>
        <polygon points="400,325 605,250 605,360 400,435" fill="{sec}"/>
        <polygon points="245,252 400,196 555,252 400,308" fill="#FEFAE0" stroke="{acc}" stroke-width="3"/>
        <circle cx="340" cy="252" r="14" fill="none" stroke="{acc}" stroke-width="3"/>
        <circle cx="400" cy="252" r="14" fill="none" stroke="{acc}" stroke-width="3"/>
        <circle cx="460" cy="252" r="14" fill="none" stroke="{acc}" stroke-width="3"/>
        <circle cx="370" cy="228" r="14" fill="none" stroke="{acc}" stroke-width="3"/>
        <circle cx="430" cy="228" r="14" fill="none" stroke="{acc}" stroke-width="3"/>
        """
    if shape == "window":
        return f"""
        <polygon points="190,460 410,520 630,420 410,360" fill="#CBD5E1" opacity="0.5"/>
        <polygon points="210,180 400,120 590,180 400,240" fill="{pri}"/>
        <polygon points="210,180 400,240 400,450 210,390" fill="{sec}"/>
        <polygon points="400,240 590,180 590,390 400,450" fill="{pri}"/>
        <polygon points="240,225 370,266 370,402 240,360" fill="#E0F2FE" stroke="{acc}" stroke-width="4"/>
        <line x1="255" y1="255" x2="310" y2="365" stroke="#FFFFFF" stroke-width="6" opacity="0.7"/>
        <line x1="285" y1="250" x2="335" y2="350" stroke="#FFFFFF" stroke-width="3" opacity="0.6"/>
        """
    if shape == "pop_display":
        return f"""
        <polygon points="230,490 400,535 580,465 410,420" fill="#CBD5E1" opacity="0.5"/>
        <polygon points="270,110 530,110 530,185 270,185" fill="{pri}"/>
        <rect x="290" y="128" width="220" height="38" rx="6" fill="{acc}"/>
        <polygon points="270,185 530,185 555,485 245,485" fill="{sec}"/>
        <rect x="275" y="210" width="250" height="58" rx="4" fill="#FFFFFF" stroke="{pri}" stroke-width="3"/>
        <rect x="268" y="288" width="264" height="62" rx="4" fill="#FFFFFF" stroke="{pri}" stroke-width="3"/>
        <rect x="260" y="370" width="280" height="66" rx="4" fill="#FFFFFF" stroke="{pri}" stroke-width="3"/>
        <rect x="295" y="220" width="44" height="40" rx="4" fill="{acc}"/>
        <rect x="355" y="220" width="44" height="40" rx="4" fill="{pri}"/>
        <rect x="415" y="220" width="44" height="40" rx="4" fill="{acc}"/>
        """
    # festive
    return f"""
    <polygon points="180,460 410,520 640,420 410,360" fill="#CBD5E1" opacity="0.5"/>
    <path d="M350,180 C350,130 450,130 450,180" fill="none" stroke="{acc}" stroke-width="9" stroke-linecap="round"/>
    <polygon points="200,220 400,165 600,220 400,280" fill="{pri}"/>
    <polygon points="200,220 400,280 400,455 200,395" fill="{sec}"/>
    <polygon points="400,280 600,220 600,395 400,455" fill="{pri}"/>
    <polygon points="365,268 435,244 435,442 365,465" fill="{acc}" opacity="0.88"/>
    <circle cx="400" cy="340" r="24" fill="#FFFFFF" stroke="{pri}" stroke-width="4"/>
    """


def render_product_svg(product: dict) -> str:
    cat_id = product["category_id"]
    t = THEMES.get(cat_id, THEMES["corrugated-mailer-boxes"])
    sku = html.escape(product["sku"], quote=True)
    cat_short = html.escape(product["category_name"].split("&")[0].strip()[:34], quote=True)
    title_short = html.escape(product["title"][:44], quote=True)
    shape_svg = render_shape(t["shape"], t["pri"], t["sec"], t["acc"])
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="800" height="600" viewBox="0 0 800 600">
  <rect width="800" height="600" fill="{t['bg']}"/>
  <rect x="24" y="24" width="752" height="552" rx="18" fill="#FFFFFF" stroke="#E2E8F0" stroke-width="2"/>
  <rect x="44" y="42" width="210" height="32" rx="16" fill="{t['pri']}"/>
  <text x="149" y="63" text-anchor="middle" font-family="Arial, sans-serif" font-size="13" font-weight="700" fill="#FFFFFF">{sku} | MINGMEI OEM</text>
  <text x="752" y="63" text-anchor="end" font-family="Arial, sans-serif" font-size="13" font-weight="700" fill="#475569">ISO 9001 • FSC • INTERTEK</text>
  <g transform="translate(0, 12)">
    {shape_svg}
  </g>
  <rect x="44" y="514" width="712" height="44" rx="8" fill="#F8FAFC" stroke="#E2E8F0" stroke-width="1.5"/>
  <text x="60" y="541" font-family="Arial, sans-serif" font-size="15" font-weight="700" fill="#0F172A">{title_short}</text>
  <text x="740" y="541" text-anchor="end" font-family="Arial, sans-serif" font-size="13" font-weight="600" fill="{t['pri']}">{cat_short}</text>
</svg>"""


def main():
    catalog_file = DATA_DIR / "catalog.json"
    if not catalog_file.exists():
        print("Brand logos/manifest generated. Run import_catalog.py first to render product SVGs.")
        return
    catalog = json.loads(catalog_file.read_text(encoding="utf-8"))
    for p in catalog["products"]:
        out = PRODUCTS_IMG_DIR / f"{p['slug']}.svg"
        out.write_text(render_product_svg(p), encoding="utf-8")
    print(f"Generated brand SVGs + {len(catalog['products'])} product SVGs in {IMG_DIR}")


if __name__ == "__main__":
    main()
