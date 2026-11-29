#!/usr/bin/env python3
"""
Real Product Photography & Apple Swift Vision OCR Gate for MINGMEI Packaging:
1. Verifies 0 SVG files remain in site/dist/images/products/
2. Verifies 100% of product <img> tags across site/dist/ reference existing valid .jpg files
3. Runs macOS Swift Vision OCR (`zh-Hans`, `zh-Hant`, `en-US`, accurate) on all unique
   product .jpg files (deduplicated by SHA-256) and fails if ZH_COUNT > 0.
"""
import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path
from PIL import Image

ROOT = Path(os.environ.get("SITE_ROOT", Path(__file__).resolve().parent.parent)).resolve()
DIST = ROOT / "site" / "dist"
PROD_IMG_DIR = DIST / "images" / "products"

SWIFT_OCR_SCRIPT = r"""
import Vision
import AppKit
import Foundation

let args = CommandLine.arguments.dropFirst()
var zhFiles: [String] = []
for path in args {
    guard let img = NSImage(contentsOfFile: path),
          let cg = img.cgImage(forProposedRect: nil, context: nil, hints: nil) else {
        zhFiles.append("\(URL(fileURLWithPath: path).lastPathComponent) => UNREADABLE")
        continue
    }
    let req = VNRecognizeTextRequest()
    req.recognitionLanguages = ["zh-Hans", "zh-Hant", "en-US"]
    req.recognitionLevel = .accurate
    let handler = VNImageRequestHandler(cgImage: cg, options: [:])
    try? handler.perform([req])
    let text = (req.results ?? []).compactMap { $0.topCandidates(1).first?.string }.joined(separator: " ")
    let hasZH = text.unicodeScalars.contains { (0x4E00...0x9FFF).contains($0.value) }
    if hasZH {
        zhFiles.append("\(URL(fileURLWithPath: path).lastPathComponent) => \(text.prefix(120))")
    }
}
print("OCR_SCANNED:\(args.count) ZH_COUNT:\(zhFiles.count)")
for line in zhFiles { print(line) }
"""


def main():
    if not PROD_IMG_DIR.exists():
        print(f"FAILED: Missing {PROD_IMG_DIR}")
        sys.exit(1)

    svg_leftovers = list(PROD_IMG_DIR.glob("*.svg"))
    if svg_leftovers:
        print(f"FAILED: Found {len(svg_leftovers)} SVG files in {PROD_IMG_DIR} (all products must use real .jpg photos)")
        sys.exit(1)

    # Check HTML references
    referenced_jpgs = set()
    bad_refs = []
    for html_file in DIST.rglob("index.html"):
        txt = html_file.read_text(encoding="utf-8")
        for src in re.findall(r'src="(/images/products/[^"?]+)', txt):
            if not src.lower().endswith(".jpg"):
                bad_refs.append(f"{html_file.relative_to(DIST)} -> non-JPG {src}")
            target = DIST / src.lstrip("/")
            if not target.exists():
                bad_refs.append(f"{html_file.relative_to(DIST)} -> missing {src}")
            else:
                referenced_jpgs.add(target)

    if bad_refs:
        print("FAILED product image references:")
        for b in bad_refs[:20]:
            print(" -", b)
        sys.exit(1)

    # Validate JPEG integrity and deduplicate by SHA-256 for fast OCR scan
    hash_to_file: dict[str, str] = {}
    for jpg in sorted(PROD_IMG_DIR.glob("*.jpg")):
        try:
            with Image.open(jpg) as im:
                im.verify()
        except Exception as e:
            print(f"FAILED: Corrupt JPEG {jpg.name}: {e}")
            sys.exit(1)
        h = hashlib.sha256(jpg.read_bytes()).hexdigest()
        if h not in hash_to_file:
            hash_to_file[h] = str(jpg)

    unique_files = sorted(hash_to_file.values())
    print(f"Verified {len(list(PROD_IMG_DIR.glob('*.jpg')))} product JPEGs ({len(unique_files)} unique photos, {len(referenced_jpgs)} HTML-referenced).")

    total_zh = 0
    batch_size = 40
    for i in range(0, len(unique_files), batch_size):
        chunk = unique_files[i : i + batch_size]
        proc = subprocess.run(["swift", "-", *chunk], input=SWIFT_OCR_SCRIPT, text=True, capture_output=True)
        if proc.returncode != 0:
            print(proc.stderr, file=sys.stderr)
            sys.exit(proc.returncode)
        for line in proc.stdout.splitlines():
            print(line)
            if "ZH_COUNT:" in line:
                total_zh += int(line.split("ZH_COUNT:")[-1].strip())

    if total_zh > 0:
        print(f"FAILED: {total_zh} product photos still contain Chinese text!")
        sys.exit(1)

    print("OCR AUDIT PASSED: 0 SVG product placeholders, 0 Chinese-flagged real product photos.")


if __name__ == "__main__":
    main()
