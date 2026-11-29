#!/usr/bin/env python3
"""
Full-Lifecycle Clean-URL Static Site Compiler for Dongguan Mingmei Printing Products Co., Ltd.
(MINGMEI / paperpackageoem.com).
Compiles 490+ Clean-URL HTML pages into site/dist/:
- Homepage (/)
- 8 Category Hubs (/category/<slug>)
- 240 Product Detail Pages (/product/<slug>)
- /oem-odm Capability & Audits Page
- 6 Packaging Engineering & Trends Guides (/guides/<slug>)
- /ma-dpp Registry + 240 /dpp/dpp-<sku> Digital Product Passports
- /ru Russian & CIS Hub
- sitemap.xml, sitemap-dpp.xml, robots.txt, llms.txt, ai/chatgpt-search-index.json, ai/faq.json, <indexnow_key>.txt
"""
import html
import json
import os
import shutil
from pathlib import Path

ROOT = Path(os.environ.get("SITE_ROOT", Path(__file__).resolve().parent.parent)).resolve()
SITE_DIR = ROOT / "site"
DIST_DIR = SITE_DIR / "dist"
VER = "20261128"

cfg_path = ROOT / "mingmei_site_config.json"
if not cfg_path.exists():
    cfg_path = ROOT / "templates" / "site_config.json"
CONFIG = json.loads(cfg_path.read_text(encoding="utf-8"))
CATALOG = json.loads((SITE_DIR / "data" / "catalog.json").read_text(encoding="utf-8"))

if DIST_DIR.exists():
    shutil.rmtree(DIST_DIR)
DIST_DIR.mkdir(parents=True, exist_ok=True)

shutil.copytree(SITE_DIR / "images", DIST_DIR / "images")
shutil.copy(SITE_DIR / "favicon.ico", DIST_DIR / "favicon.ico")
shutil.copy(SITE_DIR / "site.webmanifest", DIST_DIR / "site.webmanifest")
for g_ver in SITE_DIR.glob("google*.html"):
    shutil.copy(g_ver, DIST_DIR / g_ver.name)

DOMAIN = f"https://{CONFIG['domain']}"
EMAIL = CONFIG["email"]
BRAND = CONFIG["brand"]
NAME_EN = CONFIG["name_en"]
NAME_ZH = CONFIG["name_zh"]

if not EMAIL or "{{" in EMAIL:
    raise RuntimeError("Invalid email in mingmei_site_config.json — cannot compile site without verified client email.")


def esc(s: str) -> str:
    return html.escape(str(s), quote=True)


def breadcrumb_html(crumbs: list[tuple[str, str]]) -> str:
    items = []
    for i, (label, href) in enumerate(crumbs):
        if i < len(crumbs) - 1:
            items.append(f'<li><a href="{esc(href)}">{esc(label)}</a></li>')
        else:
            items.append(f'<li aria-current="page"><span>{esc(label)}</span></li>')
    return (
        '<nav class="breadcrumb" aria-label="Breadcrumb">'
        '<ol class="breadcrumb-list">'
        + '<li class="sep" aria-hidden="true">/</li>'.join(items)
        + "</ol></nav>"
    )


def breadcrumb_ld(crumbs: list[tuple[str, str]]) -> dict:
    return {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {
                "@type": "ListItem",
                "position": idx + 1,
                "name": label,
                "item": f"{DOMAIN}{href if href.startswith('/') else '/' + href}",
            }
            for idx, (label, href) in enumerate(crumbs)
        ],
    }


CAT_LINKS_HTML = "\n".join(
    f'<li><a href="/category/{esc(c["slug"])}">{esc(c["name"].split("&")[0].strip())}</a></li>'
    for c in CATALOG["categories"]
)

HEADER_HTML = f"""
<header class="header">
  <div class="top-bar">
    <div class="container top-bar-inner">
      <span>Factory: Daojiao, Dongguan (18,300 m² • Intertek Audited) | FOB Shenzhen / Guangzhou</span>
      <span>Email: <a href="mailto:{esc(EMAIL)}">{esc(EMAIL)}</a> | Fast 12h Direct Factory RFQ</span>
    </div>
  </div>
  <div class="nav-container container">
    <a href="/" class="brand-logo" aria-label="{esc(BRAND)} Packaging Home">
      <img src="/images/logo.svg?v={VER}" alt="{esc(BRAND)} Printing &amp; Packaging OEM" width="225" height="50">
    </a>
    <input type="checkbox" id="nav-toggle" class="nav-toggle" aria-label="Toggle Menu">
    <label for="nav-toggle" class="nav-toggle-btn" aria-label="Open Navigation Menu">Menu ☰</label>
    <nav class="main-nav" aria-label="Primary Navigation">
      <ul class="nav-links">
        <li><a href="/">Home</a></li>
        <li class="dropdown">
          <a href="/category/corrugated-mailer-boxes">Products ▾</a>
          <ul class="dropdown-menu">
            {CAT_LINKS_HTML}
          </ul>
        </li>
        <li><a href="/oem-odm">OEM/ODM &amp; Audits</a></li>
        <li><a href="/ma-dpp">EU MA-DPP</a></li>
        <li><a href="/guides/corrugated-mailer-box-engineering-guide">Engineering Guides</a></li>
        <li><a href="/ru">RU / СНГ</a></li>
      </ul>
    </nav>
    <a href="#rfq" class="btn btn-primary nav-cta">Request Custom Quote</a>
  </div>
</header>
"""

FOOTER_HTML = f"""
<footer class="footer">
  <div class="container footer-grid">
    <div class="footer-col">
      <img src="/images/logo-light.svg?v={VER}" alt="{esc(BRAND)} Logo" width="210" height="47" style="margin-bottom: 1rem;">
      <p style="color: #CBD5E1; font-size: 0.9rem; line-height: 1.6;">
        {esc(NAME_EN)} ({esc(NAME_ZH)})<br>
        22-year Intertek-audited manufacturer of custom corrugated mailers, cosmetic rigid gift boxes, blind box cartons, and POP floor displays.
      </p>
      <p style="color: #94A3B8; font-size: 0.85rem; margin-top: 1rem;">
        <strong>Ports of Loading:</strong> {esc(CONFIG['port'])} / {esc(CONFIG['port_secondary'])}<br>
        <strong>Factory Address:</strong> {esc(CONFIG['address'])}
      </p>
    </div>
    <div class="footer-col">
      <h4>Product Hubs</h4>
      <ul>
        {CAT_LINKS_HTML}
      </ul>
    </div>
    <div class="footer-col">
      <h4>Engineering &amp; Compliance</h4>
      <ul>
        <li><a href="/oem-odm">18,300 m² Factory &amp; Brand Audits</a></li>
        <li><a href="/guides/corrugated-mailer-box-engineering-guide">Corrugated Mailer Guide</a></li>
        <li><a href="/guides/blind-box-advent-calendar-oem-guide">Blind Box &amp; Advent OEM</a></li>
        <li><a href="/guides/fsc-honeycomb-sustainable-packaging">FSC &amp; Honeycomb Eco Packaging</a></li>
        <li><a href="/guides/corrugated-pop-floor-display-guide">POP Floor Display Engineering</a></li>
        <li><a href="/ma-dpp">ISO/IEC 15459 MA-DPP Registry</a></li>
        <li><a href="/ru">Русскоязычный портал</a></li>
      </ul>
    </div>
    <div class="footer-col">
      <h4>Direct Factory Contact</h4>
      <p style="color: #CBD5E1; font-size: 0.9rem;">
        <strong>Email:</strong> <a href="mailto:{esc(EMAIL)}" style="color: {esc(CONFIG['accent_light'])};">{esc(EMAIL)}</a><br>
        <strong>Contact:</strong> {esc(CONFIG['contact_person'])}<br>
        <strong>3-Min Response Rate:</strong> 98.67%
      </p>
      <div style="margin-top: 1.25rem; display: flex; flex-wrap: wrap; gap: 0.4rem;">
        <span class="footer-badge">ISO 9001: U24Q2GZ8030744R0M</span>
        <span class="footer-badge">FSC: TSUD-COC-000317</span>
        <span class="footer-badge">CCC: 2025012202807626</span>
      </div>
    </div>
  </div>
  <div class="container footer-bottom">
    <p>© 2026 {esc(NAME_EN)}. All rights reserved. Unified Social Credit Code: {esc(CONFIG['credit_code'])}.</p>
    <p><a href="/sitemap.xml">XML Sitemap</a> | <a href="/sitemap-dpp.xml">DPP Sitemap</a> | <a href="/llms.txt">LLMs.txt</a> | <a href="/ai/chatgpt-search-index.json">ChatGPT Search Index</a> | <a href="/ai/faq.json">FAQ JSON</a></p>
  </div>
</footer>
"""

BASE_CSS = f"""
:root {{
  --primary: {CONFIG['primary_color']};
  --primary-dark: {CONFIG['primary_dark']};
  --primary-light: {CONFIG['primary_light']};
  --secondary: {CONFIG['secondary_color']};
  --accent: {CONFIG['accent_color']};
  --accent-light: {CONFIG['accent_light']};
  --bg-light: #F8FAFC;
  --text-main: #1E293B;
  --text-muted: #475569;
  --border-color: #E2E8F0;
  --container-max: 1240px;
}}
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
html, body {{ overflow-x: hidden; }}
body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif; color: var(--text-main); background: #FFFFFF; line-height: 1.6; }}
a {{ color: inherit; text-decoration: none; }}
img {{ max-width: 100%; height: auto; display: block; }}
.container {{ max-width: var(--container-max); margin: 0 auto; padding: 0 1.25rem; }}
.header {{ position: sticky; top: 0; z-index: 1000; background: #FFFFFF; box-shadow: 0 2px 10px rgba(15,23,42,0.08); }}
.top-bar {{ background: var(--secondary); color: #E2E8F0; font-size: 0.8rem; padding: 0.45rem 0; }}
.top-bar-inner {{ display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 0.5rem; }}
.top-bar a {{ color: var(--accent-light); font-weight: 600; }}
.nav-container {{ display: flex; justify-content: space-between; align-items: center; padding: 0.75rem 1.25rem; gap: 1rem; flex-wrap: wrap; }}
.brand-logo img {{ height: 46px; width: auto; }}
.nav-toggle {{ display: none; }}
.nav-toggle-btn {{ display: none; cursor: pointer; font-weight: 700; color: var(--secondary); border: 1px solid var(--border-color); padding: 0.4rem 0.8rem; border-radius: 6px; }}
.nav-links {{ display: flex; list-style: none; gap: 1.35rem; align-items: center; }}
.nav-links a {{ font-weight: 600; font-size: 0.92rem; color: var(--text-main); transition: color 0.2s; }}
.nav-links a:hover {{ color: var(--primary); }}
.dropdown {{ position: relative; }}
.dropdown-menu {{ display: none; position: absolute; top: 100%; left: 0; background: #FFFFFF; box-shadow: 0 10px 25px rgba(15,23,42,0.12); border-radius: 8px; padding: 0.6rem 0; min-width: 280px; list-style: none; border: 1px solid var(--border-color); z-index: 1001; }}
.dropdown:hover .dropdown-menu {{ display: block; }}
.dropdown-menu a {{ display: block; padding: 0.48rem 1.15rem; font-size: 0.86rem; font-weight: 500; }}
.dropdown-menu a:hover {{ background: #F0F7F4; color: var(--primary); }}
.btn {{ display: inline-block; padding: 0.72rem 1.4rem; border-radius: 6px; font-weight: 700; font-size: 0.92rem; cursor: pointer; text-align: center; border: none; transition: background 0.2s, transform 0.1s; }}
.btn-primary {{ background: var(--primary); color: #FFFFFF; }}
.btn-primary:hover {{ background: var(--primary-dark); }}
.btn-accent {{ background: var(--accent); color: #0F172A; }}
.btn-accent:hover {{ background: var(--accent-light); }}
.btn-outline {{ border: 2px solid var(--primary); color: var(--primary); background: transparent; }}
.btn-outline:hover {{ background: var(--primary); color: #FFFFFF; }}
.hero {{ background: linear-gradient(135deg, var(--primary-dark) 0%, var(--secondary) 100%); color: #FFFFFF; padding: 4.25rem 0 3.75rem; text-align: center; }}
.hero h1 {{ font-size: 2.55rem; line-height: 1.2; margin-bottom: 1.15rem; font-weight: 800; }}
.hero p {{ font-size: 1.12rem; color: #E2E8F0; max-width: 860px; margin: 0 auto 1.8rem; }}
.trust-strip {{ background: #0A3528; border-top: 1px solid rgba(255,255,255,0.12); color: #F8FAFC; padding: 0.9rem 0; font-size: 0.85rem; }}
.trust-strip-grid {{ display: flex; justify-content: center; flex-wrap: wrap; gap: 1.5rem; font-weight: 600; }}
.breadcrumb {{ margin-bottom: 1.25rem; font-size: 0.86rem; color: var(--text-muted); }}
.breadcrumb-list {{ display: flex; flex-wrap: wrap; list-style: none; gap: 0.45rem; align-items: center; }}
.breadcrumb-list a {{ color: var(--primary); font-weight: 600; }}
.breadcrumb-list .sep {{ color: #94A3B8; }}
.bluf-box {{ background: #FFFFFF; border-left: 5px solid var(--primary); padding: 1.6rem; border-radius: 8px; box-shadow: 0 4px 18px rgba(15,23,42,0.06); margin: 2rem 0; border-top: 1px solid var(--border-color); border-right: 1px solid var(--border-color); border-bottom: 1px solid var(--border-color); }}
.bluf-box h2, .bluf-box h3 {{ color: var(--primary); font-size: 1.18rem; margin-bottom: 0.5rem; }}
.section {{ padding: 3.75rem 0; }}
.section-alt {{ background: var(--bg-light); }}
.section-title {{ font-size: 2rem; text-align: center; margin-bottom: 0.75rem; color: var(--secondary); font-weight: 800; }}
.section-subtitle {{ text-align: center; color: var(--text-muted); max-width: 780px; margin: 0 auto 2.25rem; font-size: 1rem; }}
.grid-2 {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(340px, 1fr)); gap: 1.75rem; }}
.grid-3 {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 1.5rem; }}
.grid-4 {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(250px, 1fr)); gap: 1.25rem; }}
.card {{ background: #FFFFFF; border: 1px solid var(--border-color); border-radius: 10px; overflow: hidden; box-shadow: 0 2px 10px rgba(15,23,42,0.04); transition: transform 0.2s, box-shadow 0.2s; display: flex; flex-direction: column; }}
.card:hover {{ transform: translateY(-3px); box-shadow: 0 12px 24px rgba(15,23,42,0.08); }}
.product-photo {{ width: 100%; aspect-ratio: 1 / 1; object-fit: cover; background: #F8FAFC; border-bottom: 1px solid var(--border-color); }}
.card-body {{ padding: 1.25rem; flex: 1; display: flex; flex-direction: column; }}
.card-title {{ font-size: 1.08rem; font-weight: 700; margin-bottom: 0.45rem; color: var(--secondary); }}
.card-meta {{ font-size: 0.82rem; color: var(--primary); font-weight: 700; margin-bottom: 0.55rem; }}
.card-text {{ font-size: 0.88rem; color: var(--text-muted); margin-bottom: 1rem; flex: 1; }}
.spec-table {{ width: 100%; border-collapse: collapse; margin: 1.5rem 0; background: #FFFFFF; border: 1px solid var(--border-color); border-radius: 8px; overflow: hidden; }}
.spec-table th, .spec-table td {{ padding: 0.85rem 1.1rem; text-align: left; border-bottom: 1px solid var(--border-color); font-size: 0.9rem; vertical-align: top; }}
.spec-table th {{ background: #F1F5F9; font-weight: 700; color: var(--secondary); width: 28%; }}
.badge {{ display: inline-block; padding: 0.25rem 0.65rem; font-size: 0.75rem; font-weight: 700; border-radius: 4px; background: #E2E8F0; color: var(--secondary); }}
.badge-gold {{ background: #FEF3C7; color: #78350F; }}
.badge-emerald {{ background: #D1FAE5; color: #064E3B; }}
.faq-item {{ background: #FFFFFF; border: 1px solid var(--border-color); border-radius: 8px; margin-bottom: 1rem; padding: 1.25rem; }}
.faq-q {{ font-weight: 700; font-size: 1.02rem; color: var(--secondary); margin-bottom: 0.4rem; }}
.faq-a {{ color: var(--text-muted); font-size: 0.92rem; }}
.rfq-box {{ background: linear-gradient(135deg, var(--secondary) 0%, var(--primary-dark) 100%); color: #FFFFFF; padding: 2.75rem; border-radius: 12px; margin: 3rem 0; }}
.rfq-grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 2rem; align-items: start; }}
.form-group {{ margin-bottom: 1rem; }}
.form-label {{ display: block; font-size: 0.84rem; font-weight: 600; margin-bottom: 0.3rem; color: #E2E8F0; }}
.form-control {{ width: 100%; padding: 0.72rem; border-radius: 6px; border: 1px solid #475569; background: #0F172A; color: #FFFFFF; font-size: 0.9rem; }}
.footer {{ background: var(--secondary); color: #F1F5F9; padding: 3.75rem 0 2rem; margin-top: 3.5rem; }}
.footer-grid {{ display: grid; grid-template-columns: 1.8fr 1fr 1fr 1.4fr; gap: 2rem; }}
.footer-col h4 {{ font-size: 1.05rem; margin-bottom: 1rem; color: var(--accent-light); }}
.footer-col ul {{ list-style: none; }}
.footer-col ul li {{ margin-bottom: 0.5rem; }}
.footer-col ul a {{ color: #94A3B8; font-size: 0.88rem; transition: color 0.2s; }}
.footer-col ul a:hover {{ color: #FFFFFF; }}
.footer-badge {{ padding: 4px 8px; background: #1E293B; border: 1px solid #334155; color: #E2E8F0; border-radius: 4px; font-size: 0.74rem; }}
.footer-bottom {{ border-top: 1px solid #334155; margin-top: 2.5rem; padding-top: 1.25rem; display: flex; justify-content: space-between; font-size: 0.84rem; color: #94A3B8; flex-wrap: wrap; gap: 1rem; }}
@media (max-width: 960px) {{
  .hero h1 {{ font-size: 1.9rem; }}
  .nav-toggle-btn {{ display: inline-block; }}
  .nav-cta {{ display: none; }}
  .main-nav {{ display: none; width: 100%; }}
  .nav-toggle:checked ~ .main-nav {{ display: block; }}
  .nav-links {{ flex-direction: column; align-items: flex-start; gap: 0.75rem; padding: 0.75rem 0; }}
  .dropdown-menu {{ position: static; display: block; box-shadow: none; border: none; padding-left: 1rem; min-width: 0; }}
  .rfq-grid, .footer-grid {{ grid-template-columns: 1fr; }}
}}
"""

(DIST_DIR / "css").mkdir(parents=True, exist_ok=True)
(DIST_DIR / "css" / "style.css").write_text(BASE_CSS, encoding="utf-8")

# Config-driven client-side RFQ handler (no hardcoded external email)
APP_JS = f"""
document.addEventListener("DOMContentLoaded", function () {{
  var forms = document.querySelectorAll("form.rfq-form");
  forms.forEach(function (form) {{
    form.addEventListener("submit", function (e) {{
      e.preventDefault();
      var targetEmail = form.getAttribute("data-target-email");
      var company = (form.querySelector('[name="company"]') || {{}}).value || "";
      var buyerEmail = (form.querySelector('[name="email"]') || {{}}).value || "";
      var sku = (form.querySelector('[name="sku"]') || {{}}).value || "Custom Packaging RFQ";
      var qty = (form.querySelector('[name="qty"]') || {{}}).value || "";
      var notes = (form.querySelector('[name="notes"]') || {{}}).value || "";
      var subject = encodeURIComponent("[MINGMEI RFQ] " + sku + (company ? " - " + company : ""));
      var body = encodeURIComponent(
        "Buyer Company: " + company + "\\n" +
        "Buyer Email: " + buyerEmail + "\\n" +
        "Target SKU / Structure: " + sku + "\\n" +
        "Estimated Order Qty: " + qty + "\\n" +
        "Specifications / Dieline Notes:\\n" + notes
      );
      var statusEl = form.querySelector(".rfq-status");
      if (statusEl) {{
        statusEl.textContent = "Routing RFQ to " + targetEmail + " — opening mail client...";
        statusEl.style.display = "block";
      }}
      window.location.href = "mailto:" + targetEmail + "?subject=" + subject + "&body=" + body;
    }});
  }});
}});
"""
(DIST_DIR / "js").mkdir(parents=True, exist_ok=True)
(DIST_DIR / "js" / "app.js").write_text(APP_JS, encoding="utf-8")


def rfq_section_html(default_sku: str = "Custom Corrugated / Rigid Packaging") -> str:
    return f"""
    <section id="rfq" class="rfq-box">
      <div class="rfq-grid">
        <div>
          <span class="badge badge-gold" style="margin-bottom: 0.75rem;">98.67% 3-Minute Factory Response</span>
          <h2 style="font-size: 1.85rem; margin-bottom: 0.75rem;">Request Custom Dieline &amp; Factory Quote</h2>
          <p style="color: #CBD5E1; font-size: 0.95rem; margin-bottom: 1.25rem;">
            Direct engineering support from our 8 R&amp;D specialists in Daojiao, Dongguan. Share your target dimensions, board/flute grade, and order quantity for a 1:1 CAD dieline and FOB Shenzhen / Guangzhou quotation.
          </p>
          <ul style="list-style: none; color: #E2E8F0; font-size: 0.9rem; line-height: 1.9;">
            <li>✓ 18,300 m² Intertek-Audited Plant • 10 Production Lines • 35 Machines</li>
            <li>✓ ISO 9001 (U24Q2GZ8030744R0M) &amp; FSC (TSUD-COC-000317) Certified</li>
            <li>✓ Direct Inquiry Email: <a href="mailto:{esc(EMAIL)}" style="color: {esc(CONFIG['accent_light'])}; font-weight: 700;">{esc(EMAIL)}</a></li>
            <li>✓ Verified KPIs: 67.6% Repeat Buyer Rate • 0.00% Quality Return Rate</li>
          </ul>
        </div>
        <form class="rfq-form" data-target-email="{esc(EMAIL)}">
          <div class="form-group">
            <label class="form-label" for="rfq-company">Company / Brand Name</label>
            <input id="rfq-company" class="form-control" name="company" type="text" required placeholder="Your Brand or Importing Company">
          </div>
          <div class="form-group">
            <label class="form-label" for="rfq-email">Work Email</label>
            <input id="rfq-email" class="form-control" name="email" type="email" required placeholder="Your business work email">
          </div>
          <div class="form-group">
            <label class="form-label" for="rfq-sku">Target Structure / SKU</label>
            <input id="rfq-sku" class="form-control" name="sku" type="text" value="{esc(default_sku)}">
          </div>
          <div class="form-group">
            <label class="form-label" for="rfq-qty">Target Quantity (MOQ 500 pcs)</label>
            <input id="rfq-qty" class="form-control" name="qty" type="text" placeholder="e.g. 3,000 pcs / 5,000 pcs">
          </div>
          <div class="form-group">
            <label class="form-label" for="rfq-notes">Dimensions (L x W x H mm) &amp; Surface Finishing</label>
            <textarea id="rfq-notes" class="form-control" name="notes" rows="3" placeholder="Board caliper, CMYK/Pantone print, foil stamping, tear-strip, or insert requirements"></textarea>
          </div>
          <button type="submit" class="btn btn-accent" style="width: 100%;">Send Direct Factory RFQ</button>
          <p class="rfq-status" style="display:none; margin-top:0.75rem; font-size:0.85rem; color:{esc(CONFIG['accent_light'])};"></p>
        </form>
      </div>
    </section>
    """


def wrap_html(title: str, desc: str, keywords: str, canonical: str, json_ld, content: str, og_image: str | None = None) -> str:
    og_img = og_image or f"/images/og-cover.svg?v={VER}"
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{esc(title)}</title>
  <meta name="description" content="{esc(desc)}">
  <meta name="keywords" content="{esc(keywords)}">
  <meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1">
  {f'<meta name="google-site-verification" content="{esc(CONFIG["gsc_verification_meta"])}">' if CONFIG.get("gsc_verification_meta") else ''}
  <link rel="canonical" href="{DOMAIN}{esc(canonical)}">
  <meta property="og:title" content="{esc(title)}">
  <meta property="og:description" content="{esc(desc)}">
  <meta property="og:url" content="{DOMAIN}{esc(canonical)}">
  <meta property="og:type" content="website">
  <meta property="og:image" content="{DOMAIN}{esc(og_img)}">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{esc(title)}">
  <meta name="twitter:description" content="{esc(desc)}">
  <link rel="stylesheet" href="/css/style.css?v={VER}">
  <link rel="icon" href="/images/favicon.svg" type="image/svg+xml">
  <link rel="manifest" href="/site.webmanifest">
  <script type="application/ld+json">
  {json.dumps(json_ld, ensure_ascii=False, indent=2)}
  </script>
</head>
<body>
  {HEADER_HTML}
  <main>
    {content}
  </main>
  {FOOTER_HTML}
  <script src="/js/app.js?v={VER}" defer></script>
</body>
</html>"""


# 1. Homepage (/)
FAQS = [
    ("What certifications does Dongguan Mingmei Printing hold for global brand audits?",
     "Mingmei is Intertek-audited and holds active ISO 9001 (U24Q2GZ8030744R0M, valid to 2027-10-14), FSC Chain-of-Custody (TSUD-COC-000317, valid to 2029-11-12), and Children's Product Certification (2025012202807626, valid to 2030-08-26), with factory audit track records for Disney, L'Oréal, and Universal Studios."),
    ("What is Mingmei's turnaround speed and fulfillment performance?",
     "Across 368 verified recent monthly orders, Mingmei achieved a 100.00% 48-hour pickup rate, 99.73% 48-hour fulfillment rate, 98.67% 3-minute inquiry response rate, and 0.00% quality return rate. Custom printed samples take 3-5 days and mass production runs 10-16 days."),
    ("Do you manufacture tear-strip corrugated mailers and double-sided e-commerce boxes?",
     "Yes. Our automated converting lines apply inline easy-open tear-strip zippers, dual peel-and-seal adhesive return strips, and high-resolution inside-out 4-color CMYK printing on E-flute and B-flute corrugated board."),
    ("Can you produce biodegradable honeycomb and FSC mono-material packaging for EU PPWR?",
     "Yes. Certified under FSC TSUD-COC-000317, we engineer plastic-free honeycomb paperboard gift boxes and unlaminated kraft folding cartons with soy/water-based inks designed for curbside recyclability."),
    ("Which export ports serve Mingmei's Dongguan factory?",
     "Located in Daojiao Town, Dongguan (Guangdong-Hong Kong-Macao Greater Bay Area), our 18,300 m² facility sits 45-75 minutes from Shenzhen Port (Yantian/Shekou) and Guangzhou Nansha Port, supporting FOB, CIF, DDP, and EXW shipments."),
]

INDEX_JSON_LD = {
    "@context": "https://schema.org",
    "@graph": [
        {
            "@type": "Organization",
            "@id": f"{DOMAIN}/#organization",
            "name": NAME_EN,
            "alternateName": NAME_ZH,
            "url": DOMAIN,
            "logo": f"{DOMAIN}/images/logo.svg?v={VER}",
            "foundingDate": CONFIG["founded_date"],
            "address": {
                "@type": "PostalAddress",
                "streetAddress": "No. 2 Nange 7th Road, Daojiao Town",
                "addressLocality": "Dongguan",
                "addressRegion": "Guangdong",
                "postalCode": "523170",
                "addressCountry": "CN",
            },
            "contactPoint": {
                "@type": "ContactPoint",
                "contactType": "sales",
                "email": EMAIL,
                "availableLanguage": ["English", "Chinese", "Russian"],
            },
            "knowsAbout": [
                "Custom Corrugated Mailer Boxes",
                "Cosmetic Rigid Gift Boxes",
                "Blind Box & Pop-Toy Packaging",
                "FSC-Certified Honeycomb Eco Packaging",
                "Corrugated POP Floor Display Stands",
            ],
        },
        {
            "@type": "WebSite",
            "@id": f"{DOMAIN}/#website",
            "url": DOMAIN,
            "name": f"{BRAND} Printing & Packaging OEM",
            "publisher": {"@id": f"{DOMAIN}/#organization"},
        },
        {
            "@type": "FAQPage",
            "mainEntity": [
                {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
                for q, a in FAQS
            ],
        },
    ],
}

cat_cards_html = "".join(
    f"""
    <article class="card">
      <div class="card-body">
        <span class="badge badge-emerald" style="align-self:flex-start; margin-bottom:0.65rem;">{c['sku_count']} OEM SKUs • Series {c['prefix']}</span>
        <h3 class="card-title"><a href="/category/{esc(c['slug'])}">{esc(c['name'])}</a></h3>
        <p class="card-text">{esc(c['desc'])}</p>
        <a href="/category/{esc(c['slug'])}" class="btn btn-outline" style="width:100%; padding:0.5rem;">Browse {c['sku_count']} SKUs →</a>
      </div>
    </article>
    """
    for c in CATALOG["categories"]
)

featured_products = []
for c in CATALOG["categories"]:
    cat_prods = [p for p in CATALOG["products"] if p["category_id"] == c["id"]]
    if cat_prods:
        featured_products.append(cat_prods[0])

featured_html = "".join(
    f"""
    <article class="card">
      <a href="{esc(p['clean_url'])}">
        <img src="{esc(p['image'])}?v={VER}" alt="{esc(p['title'])}" width="800" height="800" class="product-photo" loading="lazy">
      </a>
      <div class="card-body">
        <div class="card-meta">{esc(p['sku'])} • {esc(p['category_name'].split('&')[0].strip())}</div>
        <h3 class="card-title"><a href="{esc(p['clean_url'])}">{esc(p['title'])}</a></h3>
        <p class="card-text">{esc(p['material'])} • {esc(p['finishing'])}</p>
        <div style="display:flex; gap:0.5rem;">
          <a href="{esc(p['clean_url'])}" class="btn btn-primary" style="flex:1; padding:0.45rem; font-size:0.84rem;">View Specs</a>
          <a href="{esc(p['dpp_url'])}" class="btn btn-outline" style="padding:0.45rem 0.7rem; font-size:0.84rem;">MA-DPP</a>
        </div>
      </div>
    </article>
    """
    for p in featured_products
)

faq_html = "".join(
    f'<div class="faq-item"><div class="faq-q">{esc(q)}</div><div class="faq-a">{esc(a)}</div></div>'
    for q, a in FAQS
)

INDEX_CONTENT = f"""
<section class="hero">
  <div class="container">
    <span class="badge badge-gold" style="margin-bottom: 1rem; font-size: 0.85rem; padding: 0.4rem 1rem;">Founded 2004 • 18,300 m² Dongguan Factory • Intertek Audited • FOB Shenzhen / Guangzhou</span>
    <h1>Custom Corrugated Mailers, Cosmetic Rigid Boxes, Blind Box Cartons &amp; POP Floor Displays</h1>
    <p>{esc(NAME_EN)} operates 10 automated production lines and 35 industrial printing &amp; converting machines—delivering Disney, L'Oréal, and Universal audit-grade paper packaging with 67.6% repeat customer retention and 0.00% quality return rate.</p>
    <div style="display:flex; justify-content:center; gap:1rem; flex-wrap:wrap;">
      <a href="#rfq" class="btn btn-accent">Request Custom Dieline &amp; Quote</a>
      <a href="/category/corrugated-mailer-boxes" class="btn btn-outline" style="border-color:#FFFFFF; color:#FFFFFF;">Explore {len(CATALOG['products'])} Custom SKUs</a>
    </div>
  </div>
</section>
<div class="trust-strip">
  <div class="container trust-strip-grid">
    <span>ISO 9001: U24Q2GZ8030744R0M</span>
    <span>FSC Chain-of-Custody: TSUD-COC-000317</span>
    <span>CCC Toy Safety: 2025012202807626</span>
    <span>67.6% Repeat Buyer Rate</span>
    <span>99.73% 48h Fulfillment</span>
  </div>
</div>

<div class="container">
  <div class="bluf-box">
    <h2>Executive Factory Summary (BLUF: Bottom Line Up Front)</h2>
    <p><strong>{esc(NAME_EN)} ({esc(BRAND)})</strong> is a 22-year direct printing and packaging manufacturer established in November 2004 in Daojiao Town, Dongguan (18,300 m², 128 staff, 8 R&amp;D engineers). Audited by Intertek and compliant with Disney, L'Oréal, and Universal Studios supplier benchmarks, we produce tear-strip e-commerce corrugated mailers, cosmetic rigid gift boxes, pop-toy blind boxes, honeycomb eco cartons, and retail POP floor displays for global brands including Pop Mart, Marvel, Disney, OPPO, Huawei, and P&amp;G.</p>
  </div>
</div>

<section class="section section-alt">
  <div class="container">
    <h2 class="section-title">{len(CATALOG['categories'])} Core Export Packaging Hubs ({len(CATALOG['products'])} Verified SKUs)</h2>
    <p class="section-subtitle">Engineered across 10 specialized production lines for cross-border e-commerce, beauty, collectibles, fragrance, eco retail, apparel displays, and FMCG merchandising.</p>
    <div class="grid-4">{cat_cards_html}</div>
  </div>
</section>

<section class="section">
  <div class="container">
    <h2 class="section-title">Verified Dongguan Factory Metrics &amp; Engineering Benchmarks</h2>
    <p class="section-subtitle">Audited 1688 Three-Diamond Factory performance metrics and active international certifications.</p>
    <table class="spec-table">
      <tbody>
        <tr><th>Enterprise &amp; Tenure</th><td>{esc(NAME_EN)} ({esc(NAME_ZH)}) — Founded {esc(CONFIG['founded_date'])} (22 years operating, 18 years verified supplier)</td></tr>
        <tr><th>Facility &amp; Workforce</th><td>18,300 m² workshop • 128 employees • 8 dedicated R&amp;D structural engineers • 80+ new designs/year</td></tr>
        <tr><th>Production Infrastructure</th><td>10 production lines • 35 printing, foil stamping, die-cutting, tear-strip &amp; box assembly machines</td></tr>
        <tr><th>Active Certifications</th><td>ISO 9001 (U24Q2GZ8030744R0M, valid 2027-10-14) • FSC (TSUD-COC-000317, valid 2029-11-12) • CCC (2025012202807626, valid 2030-08-26) • Intertek Audited</td></tr>
        <tr><th>Verified 30-Day Service KPIs</th><td>368 paid orders • 100.00% 48h pickup • 99.73% 48h fulfillment • 98.67% 3-min response • 0.00% quality return rate • 67.6% repeat buyer rate</td></tr>
        <tr><th>Global Brand Audit Track Record</th><td>Audited to Disney, L'Oréal &amp; Universal Studios standards • Long-term partner to Pop Mart, Marvel, Disney, OPPO, Huawei &amp; P&amp;G</td></tr>
        <tr><th>Export Logistics</th><td>FOB / CIF / DDP / EXW via {esc(CONFIG['port'])}, {esc(CONFIG['port_secondary'])}, or {esc(CONFIG['port_tertiary'])}</td></tr>
      </tbody>
    </table>
  </div>
</section>

<section class="section section-alt">
  <div class="container">
    <h2 class="section-title">Featured Custom Packaging Structures</h2>
    <p class="section-subtitle">One flagship structural solution from each of our {len(CATALOG['categories'])} export hubs with real factory photography and EU MA-DPP traceability.</p>
    <div class="grid-4">{featured_html}</div>
  </div>
</section>

<section class="section">
  <div class="container" style="max-width:940px;">
    <h2 class="section-title">B2B Sourcing Frequently Asked Questions</h2>
    <p class="section-subtitle">Direct engineering answers for brand buyers, procurement directors, and FBA/DTC packaging teams.</p>
    {faq_html}
    {rfq_section_html()}
  </div>
</section>
"""

(DIST_DIR / "index.html").write_text(
    wrap_html(
        title=f"{BRAND} Packaging OEM | Custom Corrugated Mailers, Rigid Cosmetic Boxes & POP Displays",
        desc="Dongguan Mingmei Printing Products Co., Ltd. (18,300 m², founded 2004): Intertek-audited, ISO 9001 & FSC certified manufacturer of corrugated mailers, blind boxes, rigid gift boxes, and POP floor displays.",
        keywords="custom corrugated mailer boxes, rigid cosmetic gift box manufacturer, blind box packaging OEM, Dongguan printing factory, FSC honeycomb packaging, POP floor display stand",
        canonical="/",
        json_ld=INDEX_JSON_LD,
        content=INDEX_CONTENT,
    ),
    encoding="utf-8",
)

# 2. 8 Category Hub Pages (/category/<slug>)
for cat in CATALOG["categories"]:
    c_dir = DIST_DIR / "category" / cat["slug"]
    c_dir.mkdir(parents=True, exist_ok=True)
    prods = [p for p in CATALOG["products"] if p["category_id"] == cat["id"]]
    crumbs = [("Home", "/"), (cat["name"], f"/category/{cat['slug']}")]
    c_json_ld = {
        "@context": "https://schema.org",
        "@graph": [
            breadcrumb_ld(crumbs),
            {
                "@type": "CollectionPage",
                "name": cat["name"],
                "description": cat["desc"],
                "url": f"{DOMAIN}/category/{cat['slug']}",
                "numberOfItems": len(prods),
            },
        ],
    }
    cards_html = "".join(
        f"""
        <article class="card">
          <a href="{esc(p['clean_url'])}">
            <img src="{esc(p['image'])}?v={VER}" alt="{esc(p['title'])}" width="800" height="800" class="product-photo" loading="lazy">
          </a>
          <div class="card-body">
            <div class="card-meta">{esc(p['sku'])}</div>
            <h3 class="card-title"><a href="{esc(p['clean_url'])}">{esc(p['title'])}</a></h3>
            <p class="card-text">{esc(p['material'])}<br>Finish: {esc(p['finishing'])}</p>
            <div style="display:flex; gap:0.5rem;">
              <a href="{esc(p['clean_url'])}" class="btn btn-primary" style="flex:1; padding:0.45rem; font-size:0.84rem;">Inspect SKU</a>
              <a href="{esc(p['dpp_url'])}" class="btn btn-outline" style="padding:0.45rem 0.7rem; font-size:0.84rem;">DPP</a>
            </div>
          </div>
        </article>
        """
        for p in prods
    )
    c_content = f"""
    <section class="hero" style="padding:3.25rem 0 2.75rem;">
      <div class="container">
        <span class="badge badge-gold" style="margin-bottom:0.75rem;">Series {esc(cat['prefix'])} • {len(prods)} Custom OEM SKUs</span>
        <h1 style="font-size:2.15rem;">{esc(cat['name'])}</h1>
        <p>{esc(cat['desc'])}</p>
      </div>
    </section>
    <div class="container" style="padding-top:2rem;">
      {breadcrumb_html(crumbs)}
      <div class="bluf-box">
        <h2>Category Engineering Specification Summary</h2>
        <p>Produced in our 18,300 m² Daojiao, Dongguan plant under ISO 9001 (U24Q2GZ8030744R0M) and FSC (TSUD-COC-000317) quality governance. Standard MOQ from 500 pcs (100 units for floor displays), 3-5 day prototyping, and flat-pack or palletized FOB Shenzhen / Guangzhou shipping.</p>
      </div>
      <table class="spec-table">
        <tbody>
          <tr><th>Supported Materials</th><td>{esc(" • ".join(cat["materials"]))}</td></tr>
          <tr><th>Surface Finishes</th><td>{esc(" • ".join(cat["finishes"]))}</td></tr>
          <tr><th>Insert &amp; Packing Options</th><td>{esc(" • ".join(cat["inserts"]))}</td></tr>
        </tbody>
      </table>
      <h2 class="section-title" style="margin-top:2.5rem; margin-bottom:1.5rem;">All {len(prods)} Verified SKUs in {esc(cat['name'])}</h2>
      <div class="grid-3">{cards_html}</div>
      {rfq_section_html(cat["name"])}
    </div>
    """
    (c_dir / "index.html").write_text(
        wrap_html(
            title=f"{cat['name']} | {BRAND} Custom Packaging OEM",
            desc=f"{cat['desc']} Browse {len(prods)} custom OEM SKUs from Dongguan Mingmei Printing.",
            keywords=f"{cat['name']}, {cat['slug'].replace('-', ' ')}, Dongguan packaging OEM, custom boxes",
            canonical=f"/category/{cat['slug']}",
            json_ld=c_json_ld,
            content=c_content,
        ),
        encoding="utf-8",
    )

# 3. 240 Product Detail Pages (/product/<slug>)
for p in CATALOG["products"]:
    p_dir = DIST_DIR / "product" / p["slug"]
    p_dir.mkdir(parents=True, exist_ok=True)
    crumbs = [
        ("Home", "/"),
        (p["category_name"], f"/category/{p['category_id']}"),
        (p["sku"], p["clean_url"]),
    ]
    p_json_ld = {
        "@context": "https://schema.org",
        "@graph": [
            breadcrumb_ld(crumbs),
            {
                "@type": "Product",
                "name": p["title"],
                "sku": p["sku"],
                "image": f"{DOMAIN}{p['image']}?v={VER}",
                "description": p["description"],
                "brand": {"@type": "Brand", "name": BRAND},
                "manufacturer": {"@type": "Organization", "name": NAME_EN},
                "offers": {
                    "@type": "Offer",
                    "url": f"{DOMAIN}{p['clean_url']}",
                    "priceCurrency": "USD",
                    "availability": "https://schema.org/InStock",
                    "itemCondition": "https://schema.org/NewCondition",
                },
            },
        ],
    }
    p_content = f"""
    <div class="container" style="padding:2.5rem 1.25rem;">
      {breadcrumb_html(crumbs)}
      <div class="grid-2" style="align-items:start; margin-bottom:2.5rem;">
        <div class="card">
          <img src="{esc(p['image'])}?v={VER}" alt="{esc(p['title'])}" width="800" height="800" class="product-photo">
        </div>
        <div>
          <span class="badge badge-emerald" style="margin-bottom:0.6rem;">SKU: {esc(p['sku'])} • {esc(p['category_name'])}</span>
          <h1 style="font-size:1.95rem; color:var(--secondary); margin-bottom:0.9rem;">{esc(p['title'])}</h1>
          <p style="color:var(--text-muted); margin-bottom:1.25rem;">{esc(p['description'])}</p>
          <div style="display:flex; gap:0.75rem; flex-wrap:wrap; margin-bottom:1.5rem;">
            <a href="#rfq" class="btn btn-primary">Request Custom Quote &amp; Dieline</a>
            <a href="{esc(p['dpp_url'])}" class="btn btn-outline">View EU MA-DPP Certificate →</a>
          </div>
          <div class="bluf-box" style="margin:0;">
            <h2>Why Source {esc(p['sku'])} Directly from Mingmei Dongguan?</h2>
            <p>Backed by 22 years of printing engineering, 10 automated converting lines, ISO 9001 (U24Q2GZ8030744R0M), FSC (TSUD-COC-000317), and a verified 0.00% quality return rate—shipped FOB Shenzhen or Guangzhou Nansha.</p>
          </div>
        </div>
      </div>

      <h2 style="font-size:1.5rem; color:var(--secondary); margin-bottom:1rem;">Technical Specifications for {esc(p['title'])}</h2>
      <table class="spec-table">
        <tbody>
          <tr><th>SKU Code</th><td>{esc(p['sku'])}</td></tr>
          <tr><th>Board / Material</th><td>{esc(p['material'])}</td></tr>
          <tr><th>Printing &amp; Finishing</th><td>{esc(p['finishing'])}</td></tr>
          <tr><th>Insert &amp; Cushioning</th><td>{esc(p['insert'])}</td></tr>
          <tr><th>Standard Dimensions</th><td>{esc(p['dimensions'])}</td></tr>
          <tr><th>MOQ</th><td>{esc(p['moq'])}</td></tr>
          <tr><th>Lead Time</th><td>{esc(p['lead_time'])}</td></tr>
          <tr><th>Certifications</th><td>{esc(p['certifications'])}</td></tr>
          <tr><th>EU Digital Passport</th><td><a href="{esc(p['dpp_url'])}" style="color:var(--primary); font-weight:700;">DPP-{esc(p['sku'])} (ISO/IEC 15459 Node 100015)</a></td></tr>
          <tr><th>Parent Category</th><td><a href="/category/{esc(p['category_id'])}" style="color:var(--primary); font-weight:700;">← Back to {esc(p['category_name'])}</a></td></tr>
        </tbody>
      </table>
      {rfq_section_html(f"{p['sku']} - {p['title']}")}
    </div>
    """
    (p_dir / "index.html").write_text(
        wrap_html(
            title=f"{p['title']} ({p['sku']}) | {BRAND} Packaging OEM",
            desc=p["description"][:158],
            keywords=f"{p['title']}, {p['sku']}, {p['category_name']}, custom packaging China, {BRAND}",
            canonical=p["clean_url"],
            json_ld=p_json_ld,
            content=p_content,
            og_image=f"{p['image']}?v={VER}",
        ),
        encoding="utf-8",
    )

# 4. /oem-odm Page
OEM_DIR = DIST_DIR / "oem-odm"
OEM_DIR.mkdir(parents=True, exist_ok=True)
oem_crumbs = [("Home", "/"), ("OEM/ODM Capability & Audits", "/oem-odm")]
OEM_STEPS = [
    ("1. CAD Dieline & Structural Review", "Our 8 R&D engineers convert your product dimensions into 1:1 CAD dielines and flute/greyboard specifications within 12 hours."),
    ("2. In-House Rapid Prototyping", "Digital cutting plotter and color proofing deliver structural white samples or printed mockups in 3-5 days."),
    ("3. 4-Color Offset & Flexo Printing", "35 precision printing and finishing machines maintain tight Delta-E color fidelity across Pantone and CMYK runs."),
    ("4. Foil, Spot UV & Window Patching", "Automated hot foil stamping, reverse UV, embossing, and high-clarity PET optical window patching."),
    ("5. Tear-Strip, Die-Cutting & Box Assembly", "10 specialized production lines execute inline tear-strip zipper application, folding, and rigid box assembly."),
    ("6. ISO 9001 QC & Greater Bay Export Dispatch", "Multi-gate inspection (0.00% quality return rate) followed by FOB Shenzhen / Guangzhou container dispatch."),
]
OEM_JSON_LD = {
    "@context": "https://schema.org",
    "@graph": [
        breadcrumb_ld(oem_crumbs),
        {
            "@type": "HowTo",
            "name": "How to Customize Packaging with Dongguan Mingmei Printing Products Co., Ltd.",
            "step": [{"@type": "HowToStep", "name": s, "text": d} for s, d in OEM_STEPS],
        },
        {
            "@type": "FAQPage",
            "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQS[:3]],
        },
    ],
}
OEM_CONTENT = f"""
<section class="hero" style="padding:3.25rem 0 2.75rem;">
  <div class="container">
    <span class="badge badge-gold" style="margin-bottom:0.75rem;">Intertek Audited • 18,300 m² • 10 Lines • 35 Machines</span>
    <h1 style="font-size:2.15rem;">Turnkey OEM, ODM &amp; OBM Packaging Engineering</h1>
    <p>22 years of Dongguan printing craftsmanship supporting Disney, L'Oréal, and Universal Studios audit standards with ISO 9001, FSC, and CCC compliance.</p>
  </div>
</section>
<div class="container" style="padding:2.5rem 1.25rem;">
  {breadcrumb_html(oem_crumbs)}
  <div class="bluf-box">
    <h2>Factory Verification &amp; Audit Readiness Summary</h2>
    <p>Founded on {esc(CONFIG['founded_date'])}, {esc(NAME_EN)} operates a 18,300 m² facility in Daojiao Town, Dongguan with 128 staff, 8 R&amp;D engineers, 10 production lines, and 35 machines. Our track record includes 80+ annual new structural designs, a 67.6% repeat customer rate, and cooperation with global leaders including Pop Mart, Marvel, Disney, OPPO, Huawei, and P&amp;G.</p>
  </div>
  <h2 class="section-title" style="margin-top:2.5rem;">Active Certifications &amp; Compliance Registry</h2>
  <table class="spec-table">
    <tbody>
      <tr><th>ISO 9001 Quality Management</th><td>Certificate No. U24Q2GZ8030744R0M — Valid until 2027-10-14</td></tr>
      <tr><th>FSC Chain-of-Custody</th><td>Certificate No. TSUD-COC-000317 — Valid until 2029-11-12</td></tr>
      <tr><th>Children's Product Certification (CCC)</th><td>Certificate No. 2025012202807626 — Valid until 2030-08-26</td></tr>
      <tr><th>Environmental Discharge Permit</th><td>Permit No. 914419007693085651001P — Valid until 2030-12-15</td></tr>
      <tr><th>Third-Party &amp; Brand Audits</th><td>Intertek Audited Factory • Disney / L'Oréal / Universal Studios Audit Track Record • Class-A Taxpayer • Design &amp; Utility Model Patents</td></tr>
    </tbody>
  </table>
  <h2 class="section-title" style="margin-top:2.75rem; margin-bottom:1.5rem;">6-Stage OEM/ODM Production Workflow</h2>
  <div class="grid-3">
    {"".join(f'<div class="card card-body"><h3 class="card-title">{esc(s)}</h3><p class="card-text">{esc(d)}</p></div>' for s, d in OEM_STEPS)}
  </div>
  {rfq_section_html("OEM / ODM Custom Tooling & Brand Audit Inquiry")}
</div>
"""
(OEM_DIR / "index.html").write_text(
    wrap_html(
        title=f"OEM/ODM Packaging Manufacturing & Audits | {BRAND}",
        desc="Explore Mingmei's 18,300 m² Dongguan factory: 10 production lines, 35 machines, ISO 9001, FSC TSUD-COC-000317, CCC, and Intertek audit track record.",
        keywords="Dongguan packaging OEM ODM, Intertek audited printing factory, FSC packaging China, ISO 9001 box manufacturer",
        canonical="/oem-odm",
        json_ld=OEM_JSON_LD,
        content=OEM_CONTENT,
    ),
    encoding="utf-8",
)

# 5. 6 Packaging Engineering & Trends Guides (/guides/<slug>)
GUIDES = [
    {
        "slug": "corrugated-mailer-box-engineering-guide",
        "title": "Corrugated Mailer Box Engineering: E-Flute vs B-Flute, Tear-Strips & Return Tape",
        "desc": "Technical sourcing guide for DTC e-commerce and Amazon FBA brands selecting corrugated flute profiles, tear-strip zippers, and double-sided CMYK printing.",
        "body": "<h2>Selecting the Optimal Corrugated Flute Profile</h2><p>At Mingmei Dongguan, we manufacture high-hardness 3-ply and 5-ply corrugated mailers across E-flute (1.5-1.8mm), B-flute (2.5-3.0mm), and double-wall BE-flute (4.0-4.5mm). E-flute provides a smooth printing surface for cosmetics and 3C electronics, while B-flute delivers higher edge crush strength for apparel, footwear, and glass jars.</p><h2>Inline Tear-Strip Zippers &amp; Dual Return Tape</h2><p>Inline tear-strip zippers eliminate scissors during consumer unboxing while providing tamper evidence in transit. Adding a second peel-and-seal adhesive strip allows buyers to reseal the original box for hassle-free e-commerce returns.</p>",
    },
    {
        "slug": "cosmetic-rigid-box-finishes-guide",
        "title": "Cosmetic & Skincare Rigid Box Finishes: Reverse UV, Gold Foil & Ampoule Cradles",
        "desc": "How beauty and freeze-dried powder brands achieve L'Oreal-benchmark color fidelity, reverse spot UV textures, and drop-safe serum bottle inserts.",
        "body": "<h2>Precision Color Control &amp; Foil Cardstock</h2><p>Cosmetic retail shelves demand razor-sharp brand color accuracy. Using 350g gold/silver foil cardstock or 1200g greyboard wrapped in coated art paper, our 4-color offset lines pair reverse spot UV with registered hot foil stamping.</p><h2>Protecting Glass Ampoules &amp; Serum Droppers</h2><p>We engineer custom die-cut high-density EVA foam with velvet flocking or precision cardstock cradles to immobilize freeze-dried powder vials and dropper bottles during international air and ocean transit.</p>",
    },
    {
        "slug": "blind-box-advent-calendar-oem-guide",
        "title": "Blind Box, Pop-Toy & 24-Grid Advent Calendar Packaging OEM Guide",
        "desc": "Engineering CCC-certified surprise blind boxes, tamper-evident perforated zippers, PDQ counter displays, and 24-compartment holiday advent calendars.",
        "body": "<h2>Tamper-Evident Tear-Strip Blind Box Cartons</h2><p>Collectible toy brands require outer cartons that cannot be peeked into prior to purchase. Backed by Children's Product Certification (CCC 2025012202807626) and Disney/Universal audit experience, Mingmei engineers clean-tearing perforated zippers and matching 6-pack/12-pack PDQ counter trays.</p><h2>24-Grid Countdown Advent Calendars</h2><p>Our R&amp;D team designs reinforced 1000g rigid frames with 24 numbered perforated doors and custom inner compartments tailored to vinyl figures, cosmetics, or confectionery.</p>",
    },
    {
        "slug": "fsc-honeycomb-sustainable-packaging",
        "title": "FSC Kraft & Biodegradable Honeycomb Packaging for EU PPWR Compliance",
        "desc": "Transitioning from petroleum EVA foam to FSC TSUD-COC-000317 certified kraft paperboard and shock-absorbing honeycomb inserts.",
        "body": "<h2>Zero-Plastic Honeycomb Shock Absorption</h2><p>Under FSC Chain-of-Custody certification TSUD-COC-000317 (valid through 2029-11-12), Mingmei produces 10mm-15mm biodegradable honeycomb paperboard flip-top boxes and die-cut inner cushions that absorb courier impact without plastic foam.</p><h2>Soy Inks &amp; Mono-Material Repulpability</h2><p>Unlaminated FSC kraft boxes printed with soy/water-based inks simplify EU PPWR and German VerpackG compliance by enabling 100% curbside paper recycling.</p>",
    },
    {
        "slug": "corrugated-pop-floor-display-guide",
        "title": "Corrugated POP Floor Display Stands: Tool-Free Pop-Up vs Knockdown Flat-Pack",
        "desc": "Structural load-bearing design for 3-5 tier supermarket cardboard floor displays, header signage, and countertop PDQ retail racks.",
        "body": "<h2>Engineering 15-30 kg Shelf Load Capacity</h2><p>Using 5-ply BE-flute corrugated board with reinforced vertical support ribs, our freestanding POP displays hold heavy cosmetics, beverages, and boxed toys without bowing. Water-resistant base coatings guard against retail floor mopping.</p><h2>Flat-Pack Freight Savings vs Instant Pop-Up</h2><p>Choose flat-pack knockdown kits to cut container volume by up to 75%, or pre-assembled instant pop-up racks that deploy on supermarket floors in under 30 seconds with zero tools.</p>",
    },
    {
        "slug": "custom-packaging-dieline-cmyk-proofing",
        "title": "Custom Packaging Dieline Setup, Bleed Margins & Pre-Press CMYK Proofing",
        "desc": "Pre-press technical checklist from Mingmei's 8 R&D engineers covering 3mm bleed, spot foil layers, and structural crease tolerances.",
        "body": "<h2>Preparing Production-Ready Vector Artwork</h2><p>Supply vector AI or PDF artwork in CMYK color mode with 3mm external bleed, 300 DPI minimum linked raster photography, and separate spot-color layers labeled for Hot Foil, Spot UV, and Emboss dies.</p><h2>3-5 Day Structural &amp; Print Proofing</h2><p>Before tooling mass dies, our Daojiao prototyping lab validates caliper tolerances and structural lock tightness using your physical product sample or 3D STEP dimensions.</p>",
    },
]

for g in GUIDES:
    g_dir = DIST_DIR / "guides" / g["slug"]
    g_dir.mkdir(parents=True, exist_ok=True)
    g_crumbs = [("Home", "/"), ("Engineering Guides", "/guides/corrugated-mailer-box-engineering-guide"), (g["title"][:42], f"/guides/{g['slug']}")]
    g_json_ld = {
        "@context": "https://schema.org",
        "@graph": [
            breadcrumb_ld(g_crumbs),
            {
                "@type": "Article",
                "headline": g["title"],
                "description": g["desc"],
                "author": {"@type": "Organization", "name": NAME_EN},
                "publisher": {"@type": "Organization", "name": NAME_EN, "logo": f"{DOMAIN}/images/logo.svg?v={VER}"},
                "mainEntityOfPage": f"{DOMAIN}/guides/{g['slug']}",
            },
        ],
    }
    other_guides = "".join(
        f'<li><a href="/guides/{esc(og["slug"])}" style="color:var(--primary); font-weight:600;">{esc(og["title"])}</a></li>'
        for og in GUIDES if og["slug"] != g["slug"]
    )
    g_content = f"""
    <section class="hero" style="padding:3.25rem 0 2.75rem;">
      <div class="container">
        <span class="badge badge-gold" style="margin-bottom:0.75rem;">MINGMEI Packaging Engineering Guide</span>
        <h1 style="font-size:2.1rem;">{esc(g['title'])}</h1>
        <p>{esc(g['desc'])}</p>
      </div>
    </section>
    <div class="container" style="padding:2.5rem 1.25rem; max-width:920px;">
      {breadcrumb_html(g_crumbs)}
      <div class="bluf-box">
        <h2>Executive Technical Takeaway</h2>
        <p>{esc(g['desc'])}</p>
      </div>
      <div style="font-size:1.02rem; line-height:1.8; color:var(--text-main);">
        {g['body']}
      </div>
      <div class="bluf-box" style="margin-top:2.5rem;">
        <h3>More Packaging Engineering Guides</h3>
        <ul style="padding-left:1.2rem; margin-top:0.5rem;">{other_guides}</ul>
      </div>
      {rfq_section_html(g['title'])}
    </div>
    """
    (g_dir / "index.html").write_text(
        wrap_html(
            title=f"{g['title']} | {BRAND} Engineering",
            desc=g["desc"],
            keywords=f"{g['slug'].replace('-', ' ')}, packaging engineering guide, {BRAND}, Dongguan factory",
            canonical=f"/guides/{g['slug']}",
            json_ld=g_json_ld,
            content=g_content,
        ),
        encoding="utf-8",
    )

# 6. /ma-dpp Registry & 240 /dpp/dpp-<sku> Pages
MADPP_DIR = DIST_DIR / "ma-dpp"
MADPP_DIR.mkdir(parents=True, exist_ok=True)
dpp_crumbs = [("Home", "/"), ("EU MA-DPP Registry", "/ma-dpp")]

dpp_cards = "".join(
    f"""
    <div class="card card-body">
      <span class="badge badge-emerald" style="align-self:flex-start; margin-bottom:0.5rem;">DPP-{esc(p['sku'])}</span>
      <h3 class="card-title" style="font-size:1rem;"><a href="{esc(p['dpp_url'])}">{esc(p['title'])}</a></h3>
      <p class="card-text" style="font-size:0.84rem;">{esc(p['material'])}</p>
      <a href="{esc(p['dpp_url'])}" class="btn btn-outline" style="width:100%; padding:0.42rem; font-size:0.84rem;">Open DPP Certificate →</a>
    </div>
    """
    for p in CATALOG["products"]
)

MADPP_CONTENT = f"""
<section class="hero" style="padding:3.25rem 0 2.75rem;">
  <div class="container">
    <span class="badge badge-gold" style="margin-bottom:0.75rem;">ISO/IEC 15459 Node 100015 • EU ESPR / PPWR Ready</span>
    <h1 style="font-size:2.15rem;">EU MA-DPP Digital Product Passport Registry</h1>
    <p>Verified fiber provenance, ISO 9001 quality governance, FSC Chain-of-Custody (TSUD-COC-000317), and recyclability metrics for all {len(CATALOG['products'])} Mingmei OEM packaging SKUs.</p>
  </div>
</section>
<div class="container" style="padding:2.5rem 1.25rem;">
  {breadcrumb_html(dpp_crumbs)}
  <div class="bluf-box">
    <h2>Digital Product Passport Traceability Statement</h2>
    <p>Aligned with ISO/IEC 15459 Node 100015 and EU Eco-design (ESPR) transparency standards, <strong>{esc(NAME_EN)}</strong> publishes verifiable Digital Product Passports linking every SKU to our Daojiao, Dongguan plant, ISO 9001 (U24Q2GZ8030744R0M), FSC (TSUD-COC-000317), and CCC (2025012202807626) compliance records.</p>
  </div>
  <h2 class="section-title" style="margin-top:2.5rem; margin-bottom:1.5rem;">All {len(CATALOG['products'])} Registered Digital Product Passports</h2>
  <div class="grid-4">{dpp_cards}</div>
</div>
"""
(MADPP_DIR / "index.html").write_text(
    wrap_html(
        title=f"EU MA-DPP Digital Product Passport Registry | {BRAND}",
        desc=f"ISO/IEC 15459 Node 100015 Digital Product Passport registry covering {len(CATALOG['products'])} FSC and ISO 9001 packaging SKUs from Dongguan Mingmei.",
        keywords="EU MA-DPP, ISO/IEC 15459 Node 100015, FSC packaging passport, PPWR compliance, Dongguan Mingmei",
        canonical="/ma-dpp",
        json_ld={"@context": "https://schema.org", "@graph": [breadcrumb_ld(dpp_crumbs), {"@type": "WebPage", "name": "EU MA-DPP Registry", "url": f"{DOMAIN}/ma-dpp"}]},
        content=MADPP_CONTENT,
    ),
    encoding="utf-8",
)

for p in CATALOG["products"]:
    dpp_sku_dir = DIST_DIR / "dpp" / f"dpp-{p['sku'].lower()}"
    dpp_sku_dir.mkdir(parents=True, exist_ok=True)
    sku_crumbs = [("Home", "/"), ("EU MA-DPP Registry", "/ma-dpp"), (f"DPP-{p['sku']}", p["dpp_url"])]
    dpp_sku_content = f"""
    <div class="container" style="padding:2.5rem 1.25rem; max-width:900px;">
      {breadcrumb_html(sku_crumbs)}
      <div style="border:2px solid var(--accent); border-radius:10px; padding:2rem; background:#FFFFFF; box-shadow:0 6px 24px rgba(15,23,42,0.06);">
        <div style="display:flex; justify-content:space-between; align-items:center; border-bottom:1px solid var(--border-color); padding-bottom:1rem; margin-bottom:1.5rem; flex-wrap:wrap; gap:1rem;">
          <div>
            <span class="badge badge-gold">ISO/IEC 15459 Verified Node 100015</span>
            <h1 style="font-size:1.75rem; color:var(--secondary); margin-top:0.5rem;">Digital Product Passport: {esc(p['title'])}</h1>
            <p style="color:var(--text-muted); font-size:0.9rem;">Passport ID: DPP-{esc(p['sku'])}-2026-CN</p>
          </div>
          <img src="/images/logo.svg?v={VER}" alt="{esc(BRAND)}" width="150" height="34">
        </div>
        <table class="spec-table">
          <tbody>
            <tr><th>Manufacturer</th><td>{esc(NAME_EN)} ({esc(NAME_ZH)})</td></tr>
            <tr><th>Credit Code</th><td>{esc(CONFIG['credit_code'])}</td></tr>
            <tr><th>Factory Location</th><td>{esc(CONFIG['address'])}</td></tr>
            <tr><th>Core Substrate</th><td>{esc(p['material'])}</td></tr>
            <tr><th>Finishing &amp; Inks</th><td>{esc(p['finishing'])}</td></tr>
            <tr><th>Inner Insert</th><td>{esc(p['insert'])}</td></tr>
            <tr><th>ISO 9001 QMS</th><td>U24Q2GZ8030744R0M (Valid to 2027-10-14)</td></tr>
            <tr><th>FSC Chain-of-Custody</th><td>TSUD-COC-000317 (Valid to 2029-11-12)</td></tr>
            <tr><th>Export Ports</th><td>{esc(CONFIG['port'])} / {esc(CONFIG['port_secondary'])}</td></tr>
          </tbody>
        </table>
        <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:1rem; background:#F8FAFC; padding:1rem; border-radius:8px;">
          <span style="font-size:0.86rem; color:var(--text-muted);">Intertek-Audited Manufacturing Provenance</span>
          <a href="{esc(p['clean_url'])}" class="btn btn-primary" style="font-size:0.86rem; padding:0.48rem 1rem;">View Commercial SKU Specs →</a>
        </div>
      </div>
    </div>
    """
    (dpp_sku_dir / "index.html").write_text(
        wrap_html(
            title=f"DPP-{p['sku']} Digital Product Passport | {BRAND}",
            desc=f"Official EU MA-DPP Node 100015 passport for {p['title']} manufactured by {NAME_EN}. FSC TSUD-COC-000317 and ISO 9001 certified.",
            keywords=f"DPP-{p['sku']}, EU MA-DPP, {p['title']}, FSC packaging passport",
            canonical=p["dpp_url"],
            json_ld={"@context": "https://schema.org", "@graph": [breadcrumb_ld(sku_crumbs), {"@type": "Dataset", "name": f"DPP-{p['sku']}", "license": "https://creativecommons.org/licenses/by/4.0/"}]},
            content=dpp_sku_content,
        ),
        encoding="utf-8",
    )

# 7. /ru Russian & CIS Hub
RU_DIR = DIST_DIR / "ru"
RU_DIR.mkdir(parents=True, exist_ok=True)
ru_crumbs = [("Home", "/"), ("RU / СНГ Портал", "/ru")]
RU_CONTENT = f"""
<section class="hero" style="padding:3.25rem 0 2.75rem;">
  <div class="container">
    <span class="badge badge-gold" style="margin-bottom:0.75rem;">Прямая фабрика упаковки в Дунгуане • 18 300 м² • Экспорт в РФ и СНГ</span>
    <h1 style="font-size:2.1rem;">Производство гофрокоробок, косметических коробок, сюрприз-боксов и POS-дисплеев</h1>
    <p>Фабрика {esc(NAME_EN)} (основана в 2004 году): 10 производственных линий, аудит Intertek, сертификаты ISO 9001 и FSC. Отгрузка через порты Шэньчжэнь и Гуанчжоу или карго/ЖД в РФ и СНГ.</p>
    <a href="#rfq" class="btn btn-accent">Запросить расчет стоимости (FOB / CIF)</a>
  </div>
</section>
<div class="container" style="padding:2.5rem 1.25rem;">
  {breadcrumb_html(ru_crumbs)}
  <div class="bluf-box">
    <h2>Ключевые преимущества фабрики MINGMEI (Дунгуань)</h2>
    <p>22 года опыта в полиграфии и картонной упаковке, 67.6% повторных заказов, 99.73% отгрузка в течение 48 часов по складским позициям и 0.00% возвратов по качеству. Опыт аудитов Disney, L'Oréal и Universal Studios.</p>
  </div>
  <div class="grid-3" style="margin-top:2rem;">
    <div class="card card-body"><h3 class="card-title">Почтовые гофрокоробки с отрывной лентой</h3><p class="card-text">Прочный гофрокартон профиля E/B с двойной клеевой полосой для маркетплейсов и интернет-магазинов.</p><a href="/category/corrugated-mailer-boxes" class="btn btn-outline">Открыть каталог →</a></div>
    <div class="card card-body"><h3 class="card-title">Жесткие коробки для косметики и парфюмерии</h3><p class="card-text">Коробки-книжки на магнитах, крышка-дно и ложементы из ЭВА с тиснением фольгой и выборочным УФ-лаком.</p><a href="/category/cosmetic-skincare-gift-boxes" class="btn btn-outline">Открыть каталог →</a></div>
    <div class="card card-body"><h3 class="card-title">Сюрприз-боксы (Blind Box) и POS-стойки</h3><p class="card-text">Сертификация детских товаров CCC, перфорация вскрытия и напольные картонные торговые дисплеи.</p><a href="/category/blind-box-toy-card-packaging" class="btn btn-outline">Открыть каталог →</a></div>
  </div>
  {rfq_section_html("Запрос расчета упаковки (RU / СНГ)")}
</div>
"""
(RU_DIR / "index.html").write_text(
    wrap_html(
        title=f"Производство картонной упаковки и гофрокоробок на заказ в Китае | {BRAND}",
        desc="Прямая фабрика в Дунгуане (18 300 м², ISO 9001, FSC): почтовые коробки с отрывной лентой, подарочные коробки для косметики, сюрприз-боксы и POS-стойки.",
        keywords="производство упаковки Китай, гофрокоробки оптом Дунгуань, коробки для косметики OEM, MINGMEI",
        canonical="/ru",
        json_ld={"@context": "https://schema.org", "@graph": [breadcrumb_ld(ru_crumbs), {"@type": "WebPage", "name": "MINGMEI Russian Hub", "inLanguage": "ru"}]},
        content=RU_CONTENT,
    ),
    encoding="utf-8",
)

# 8. Sitemaps, robots.txt, llms.txt, ai/chatgpt-search-index.json, ai/faq.json, indexnow key
MAIN_URLS = ["/", "/oem-odm", "/ma-dpp", "/ru"]
MAIN_URLS += [f"/category/{c['slug']}" for c in CATALOG["categories"]]
MAIN_URLS += [f"/guides/{g['slug']}" for g in GUIDES]
MAIN_URLS += [p["clean_url"] for p in CATALOG["products"]]
DPP_URLS = [p["dpp_url"] for p in CATALOG["products"]]


def build_sitemap(urls: list[str]) -> str:
    entries = "\n".join(
        f"  <url>\n    <loc>{DOMAIN}{u}</loc>\n    <changefreq>{'daily' if u == '/' else 'weekly'}</changefreq>\n    <priority>{'1.0' if u == '/' else ('0.8' if u.startswith('/category') else '0.6')}</priority>\n  </url>"
        for u in urls
    )
    return f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{entries}\n</urlset>\n'


(DIST_DIR / "sitemap.xml").write_text(build_sitemap(MAIN_URLS), encoding="utf-8")
(DIST_DIR / "sitemap-dpp.xml").write_text(build_sitemap(DPP_URLS), encoding="utf-8")

ROBOTS_TXT = f"""User-agent: *
Allow: /

User-agent: OAI-SearchBot
Allow: /

User-agent: ChatGPT-User
Allow: /

User-agent: Googlebot
Allow: /

User-agent: Bingbot
Allow: /

Sitemap: {DOMAIN}/sitemap.xml
Sitemap: {DOMAIN}/sitemap-dpp.xml
"""
(DIST_DIR / "robots.txt").write_text(ROBOTS_TXT, encoding="utf-8")

LLMS_TXT = f"""# {NAME_EN} ({BRAND})
> 22-year Intertek-audited custom paper packaging, corrugated mailer, cosmetic rigid box, blind box carton, and POP floor display manufacturer in Daojiao, Dongguan, China.

- Official Domain: {DOMAIN}
- Inquiry Email: {EMAIL}
- Factory Address: {CONFIG['address']}
- Nearest Ports: {CONFIG['port']} / {CONFIG['port_secondary']}
- Verified Scale: 18,300 m², 128 staff, 8 R&D engineers, 10 lines, 35 machines
- Active Certifications: ISO 9001 (U24Q2GZ8030744R0M), FSC (TSUD-COC-000317), CCC (2025012202807626)

## Category Hubs
""" + "\n".join(f"- {c['name']}: {DOMAIN}/category/{c['slug']}" for c in CATALOG["categories"]) + f"""
- OEM/ODM & Brand Audits: {DOMAIN}/oem-odm
- EU MA-DPP Registry: {DOMAIN}/ma-dpp
"""
(DIST_DIR / "llms.txt").write_text(LLMS_TXT, encoding="utf-8")

(DIST_DIR / "ai").mkdir(parents=True, exist_ok=True)
AI_INDEX = {
    "enterprise": NAME_EN,
    "brand": BRAND,
    "domain": DOMAIN,
    "last_compiled": "2026-11-28",
    "total_pages": len(MAIN_URLS) + len(DPP_URLS),
    "categories": [c["slug"] for c in CATALOG["categories"]],
    "products_indexed": len(CATALOG["products"]),
    "certifications": ["ISO 9001 U24Q2GZ8030744R0M", "FSC TSUD-COC-000317", "CCC 2025012202807626", "Intertek Audited"],
    "search_keywords": [
        "Dongguan corrugated mailer box manufacturer",
        "tear strip e-commerce box OEM China",
        "cosmetic freeze-dried powder rigid gift box factory",
        "CCC certified blind box advent calendar packaging",
        "FSC honeycomb eco paperboard packaging",
        "corrugated POP floor display stand supplier",
    ],
}
(DIST_DIR / "ai" / "chatgpt-search-index.json").write_text(json.dumps(AI_INDEX, indent=2), encoding="utf-8")

TREND_BRIEF_PATH = ROOT / "docs" / "trends" / "market-trend-brief.json"
TREND_FAQS = []
if TREND_BRIEF_PATH.exists():
    tb = json.loads(TREND_BRIEF_PATH.read_text(encoding="utf-8"))
    for niche in tb.get("trending_niches", []):
        TREND_FAQS.append({
            "question": f"How does MINGMEI engineer {niche['niche']}?",
            "answer": niche["engineering_focus"],
            "guide_url": f"{DOMAIN}{niche['guide_url']}",
            "category_url": f"{DOMAIN}/category/{niche['category_slug']}",
        })

FAQ_JSON = {
    "enterprise": NAME_EN,
    "domain": DOMAIN,
    "updated_at": "2026-11-28",
    "faqs": [{"question": q, "answer": a} for q, a in FAQS] + TREND_FAQS,
}
(DIST_DIR / "ai" / "faq.json").write_text(json.dumps(FAQ_JSON, indent=2), encoding="utf-8")
(DIST_DIR / f"{CONFIG['indexnow_key']}.txt").write_text(CONFIG["indexnow_key"] + "\n", encoding="utf-8")

print(f"Build complete: Compiled {len(MAIN_URLS) + len(DPP_URLS)} clean-URL pages into {DIST_DIR}")
