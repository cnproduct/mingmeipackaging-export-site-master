#!/usr/bin/env python3
"""
SEO, WAI-ARIA Breadcrumb, JSON-LD & Asset Integrity Auditor for MINGMEI Packaging.
"""
import os
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(os.environ.get("SITE_ROOT", Path(__file__).resolve().parent.parent)).resolve()
DIST = ROOT / "site" / "dist"

errors = []
titles = {}
descs = {}
total_pages = 0

robots_txt = (DIST / "robots.txt").read_text(encoding="utf-8")
if "OAI-SearchBot" not in robots_txt or "ChatGPT-User" not in robots_txt:
    errors.append("robots.txt missing OAI-SearchBot or ChatGPT-User allowances")

# Check sitemaps for zero .html
for sm in ("sitemap.xml", "sitemap-dpp.xml"):
    sm_path = DIST / sm
    if not sm_path.exists():
        errors.append(f"Missing {sm}")
        continue
    tree = ET.fromstring(sm_path.read_text(encoding="utf-8"))
    for el in tree.findall(".//{http://www.sitemaps.org/schemas/sitemap/0.9}loc"):
        if el.text and (".html" in el.text or "?" in el.text):
            errors.append(f"Non-clean URL in {sm}: {el.text}")

for root_dir, _, files in os.walk(DIST):
    for f in files:
        if f != "index.html":
            continue
        total_pages += 1
        fpath = Path(root_dir) / f
        rel = str(fpath.relative_to(DIST))
        txt = fpath.read_text(encoding="utf-8")

        tm = re.search(r"<title>(.*?)</title>", txt, re.S)
        dm = re.search(r'<meta name="description" content="(.*?)"', txt, re.S)
        km = re.search(r'<meta name="keywords" content="(.*?)"', txt, re.S)
        cm = re.search(r'<link rel="canonical" href="(.*?)"', txt, re.S)

        if not tm or not tm.group(1).strip():
            errors.append(f"{rel} missing <title>")
        else:
            tval = tm.group(1).strip()
            if tval in titles:
                errors.append(f"Duplicate <title> between {titles[tval]} and {rel}")
            titles[tval] = rel

        if not dm or not dm.group(1).strip():
            errors.append(f"{rel} missing meta description")
        else:
            dval = dm.group(1).strip()
            if dval in descs:
                errors.append(f"Duplicate meta description between {descs[dval]} and {rel}")
            descs[dval] = rel

        if not km:
            errors.append(f"{rel} missing meta keywords")
        if not cm:
            errors.append(f"{rel} missing canonical link")
        elif ".html" in cm.group(1) or "?" in cm.group(1):
            errors.append(f"{rel} canonical not clean URL: {cm.group(1)}")

        if "application/ld+json" not in txt:
            errors.append(f"{rel} missing JSON-LD schema")

        if rel != "index.html":
            if 'aria-label="Breadcrumb"' not in txt:
                errors.append(f"{rel} missing WAI-ARIA Breadcrumb nav")
            if '"BreadcrumbList"' not in txt:
                errors.append(f"{rel} missing BreadcrumbList JSON-LD")

        for img_src in re.findall(r'src="(/images/[^"?]+)', txt):
            if img_src.startswith("/images/products/") and img_src.lower().endswith(".svg"):
                errors.append(f"{rel} uses legacy SVG product image {img_src}")
            target = DIST / img_src.lstrip("/")
            if not target.exists():
                errors.append(f"{rel} references missing image {img_src}")

# Verify all SVGs parse as valid XML
for svg_file in (DIST / "images").rglob("*.svg"):
    try:
        ET.fromstring(svg_file.read_text(encoding="utf-8"))
    except Exception as e:
        errors.append(f"Invalid SVG XML in {svg_file.relative_to(DIST)}: {e}")

print(f"Total HTML pages audited: {total_pages}")
if errors:
    print(f"FAILED with {len(errors)} errors:")
    for e in errors[:20]:
        print(" -", e)
    sys.exit(1)
print("ALL AUDITS PASSED: 100/100 SEO, Clean-URL, WAI-ARIA Breadcrumb & Image Integrity Score.")
