#!/usr/bin/env python3
"""
Pre-Flight Security Gate (GLOBAL-ZERO-TEMPLATE-LEAKAGE-RULE)
Scans compiled site/dist/ to enforce 100% email, brand & domain isolation:
- Rejects any legacy template emails or domains
- Rejects any unrendered {{...}} placeholders
- Verifies only config-approved email appears in output
"""
import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(os.environ.get("SITE_ROOT", Path(__file__).resolve().parent.parent)).resolve()
DIST_DIR = ROOT / "site" / "dist"
cfg_path = ROOT / "mingmei_site_config.json"
if not cfg_path.exists():
    cfg_path = ROOT / "templates" / "site_config.json"
CONFIG = json.loads(cfg_path.read_text(encoding="utf-8"))

ALLOWED_EMAIL = CONFIG["email"].lower()

FORBIDDEN_PATTERNS = [
    r"widewaygroup\.com",
    r"shdhygiene\.com",
    r"customgiftboxoem\.com",
    r"customcartonoem\.com",
    r"shoppingbagoem\.com",
    r"custombagsoem\.com",
    r"canvasbackpackoem\.com",
    r"customcharmsoem\.com",
    r"spiralstrawoem\.com",
    r"cutleryoem\.com",
    r"\bjinmo\b",
    r"\byiwu\b",
    r"85315668",
    r"13751213177",
]
PLACEHOLDER_RE = re.compile(r"\{\{[a-zA-Z0-9_]+\}\}")
EMAIL_RE = re.compile(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}")


def scan_dist() -> int:
    print(f"[SECURITY] Running Pre-flight security scan on {DIST_DIR}...")
    violations = []
    for f in DIST_DIR.rglob("*"):
        if not (f.is_file() and f.suffix in {".html", ".js", ".json", ".txt", ".xml", ".css"}):
            continue
        txt = f.read_text(encoding="utf-8", errors="ignore")
        rel = str(f.relative_to(DIST_DIR))

        for pat in FORBIDDEN_PATTERNS:
            m = re.findall(pat, txt, re.I)
            if m:
                violations.append(f"LEAK in {rel}: forbidden pattern {m[0]}")

        pm = PLACEHOLDER_RE.findall(txt)
        if pm:
            violations.append(f"PLACEHOLDER in {rel}: {pm}")

        for em in EMAIL_RE.findall(txt):
            if em.lower() != ALLOWED_EMAIL:
                violations.append(f"UNAPPROVED EMAIL in {rel}: {em} (expected {ALLOWED_EMAIL})")

    if violations:
        print("PRE-FLIGHT GATE FAILED:")
        for v in violations[:20]:
            print(" -", v)
        sys.exit(1)

    print("PRE-FLIGHT GATE PASSED: Zero template leakage, 100% email & domain isolation verified.")
    return 0


if __name__ == "__main__":
    scan_dist()
