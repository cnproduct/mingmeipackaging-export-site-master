#!/usr/bin/env python3
"""
One-Command Domain & Inquiry Email Migration Tool for MINGMEI Packaging.
Usage:
  python3 scripts/migrate_domain.py --domain yourdomain.com --email sales@yourdomain.com
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CFG_PATH = ROOT / "mingmei_site_config.json"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--domain", required=True, help="New production domain (e.g. mingmeipackaging.com)")
    ap.add_argument("--email", help="New inquiry email (defaults to sales@<domain>)")
    args = ap.parse_args()

    domain = args.domain.replace("https://", "").replace("http://", "").strip("/")
    email = args.email or f"sales@{domain}"

    cfg = json.loads(CFG_PATH.read_text(encoding="utf-8"))
    cfg["domain"] = domain
    cfg["email"] = email
    cfg["email_secondary"] = email
    CFG_PATH.write_text(json.dumps(cfg, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Updated {CFG_PATH}: domain={domain}, email={email}")

    scripts_dir = Path(__file__).resolve().parent
    for script in ("build_kb.py", "build_site.py", "audit_site.py", "verify_preflight_security.py"):
        sp = scripts_dir / script
        if sp.exists():
            subprocess.run([sys.executable, str(sp)], check=True)
    print("Migration, rebuild, SEO audit, and pre-flight security gate complete.")


if __name__ == "__main__":
    main()
