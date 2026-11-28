#!/usr/bin/env python3
"""
Zero-dependency portability, secret-leak, and syntax verification for mingmeipackaging-export-site-master.
"""
import os
import py_compile
import re
import sys
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parent.parent

leak_patterns = [
    (re.compile(r"/Users/[a-zA-Z0-9._-]+"), "personal macOS home path"),
    (re.compile(r"C:\\Users\\[a-zA-Z0-9._-]+"), "personal Windows home path"),
    (re.compile(r"sk-[a-zA-Z0-9]{20,}"), "OpenAI/API key"),
    (re.compile(r"ghp_[a-zA-Z0-9]{20,}"), "GitHub PAT"),
    (re.compile(r"gho_[a-zA-Z0-9]{20,}"), "GitHub OAuth token"),
    (re.compile(r"DEPLOY_PASS=(?!your-)[^\s'\"]+"), "non-placeholder DEPLOY_PASS"),
    (re.compile(r"widewaygroup\.com|shdhygiene\.com|customgiftboxoem\.com|customcartonoem\.com|customcharmsoem\.com", re.I), "legacy template domain"),
]

errors = []
for root_dir, _, files in os.walk(SKILL_ROOT):
    if ".git" in Path(root_dir).parts:
        continue
    for f in files:
        fpath = Path(root_dir) / f
        if fpath.suffix in {".py", ".md", ".json", ".txt", ".js", ".example"}:
            txt = fpath.read_text(encoding="utf-8", errors="ignore")
            for pat, label in leak_patterns:
                # Allow pattern definitions inside verify_mingmei_skill.py itself
                if f == "verify_mingmei_skill.py":
                    continue
                # Allow forbidden list inside verify_preflight_security.py itself
                if f == "verify_preflight_security.py" and label == "legacy template domain":
                    continue
                if pat.search(txt):
                    errors.append(f"{fpath.relative_to(SKILL_ROOT)}: found {label}")
        if fpath.suffix == ".py":
            try:
                py_compile.compile(str(fpath), doraise=True)
            except Exception as e:
                errors.append(f"{fpath.relative_to(SKILL_ROOT)}: syntax error {e}")

if errors:
    print("FAILED verification:")
    for err in errors:
        print(" -", err)
    sys.exit(1)

print("PASS: mingmeipackaging-export-site-master is portable, secret-free, leak-free, and syntax-valid.")
