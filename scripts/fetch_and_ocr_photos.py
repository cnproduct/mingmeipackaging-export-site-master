#!/usr/bin/env python3
"""
Download high-resolution real 1688 product photos for Yitian and Mingmei,
normalize via Pillow into valid RGB JPEGs, and run Apple macOS Swift Vision OCR
(`zh-Hans`, `zh-Hant`, `en-US`, accurate) to strictly filter OUT any photo
containing Chinese text.
"""
import hashlib
import io
import json
import re
import subprocess
import sys
import urllib.request
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT / "raw_crawl"
YITIAN_RAW = RAW_DIR / "yitian_raw_offers.json"
MINGMEI_RAW = RAW_DIR / "mingmei_raw_offers.json"
MINGMEI_SUPP = RAW_DIR / "mingmei_photo_urls.json"

YITIAN_PHOTO_DIR = RAW_DIR / "yitian_photos"
MINGMEI_PHOTO_DIR = RAW_DIR / "mingmei_photos"
YITIAN_PHOTO_DIR.mkdir(parents=True, exist_ok=True)
MINGMEI_PHOTO_DIR.mkdir(parents=True, exist_ok=True)

SWIFT_OCR_SCRIPT = r"""
import Vision
import AppKit
import Foundation

let args = CommandLine.arguments.dropFirst()
var results: [[String: Any]] = []

for path in args {
    guard let img = NSImage(contentsOfFile: path),
          let cg = img.cgImage(forProposedRect: nil, context: nil, hints: nil) else {
        results.append(["path": path, "error": "unreadable", "has_zh": true, "text": ""])
        continue
    }
    let req = VNRecognizeTextRequest()
    req.recognitionLanguages = ["zh-Hans", "zh-Hant", "en-US"]
    req.recognitionLevel = .accurate
    let handler = VNImageRequestHandler(cgImage: cg, options: [:])
    try? handler.perform([req])
    let text = (req.results ?? []).compactMap { $0.topCandidates(1).first?.string }.joined(separator: " ")
    let hasZH = text.unicodeScalars.contains { (0x4E00...0x9FFF).contains($0.value) }
    results.append([
        "path": path,
        "has_zh": hasZH,
        "text": String(text.prefix(240))
    ])
}

if let data = try? JSONSerialization.data(withJSONObject: results, options: []),
   let str = String(data: data, encoding: .utf8) {
    print(str)
}
"""


def normalize_url(url: str) -> str:
    if not url:
        return ""
    u = url.split("?")[0]
    u = re.sub(r"\.(?:310x310|220x220|400x400|460x460|summ|search)\.(jpe?g|png|webp)$", r".\1", u, flags=re.I)
    u = re.sub(r"_(?:310x310|220x220|400x400)\.(jpe?g|png|webp)$", r".\1", u, flags=re.I)
    return u


def download_photo(url: str, thumb_url: str, dest_dir: Path) -> Path | None:
    if not url and not thumb_url:
        return None
    candidates = []
    for u in (normalize_url(url), url, thumb_url):
        if u and "ibank" in u and "tps-" not in u and u not in candidates:
            candidates.append(u)
    if not candidates:
        return None

    key = hashlib.sha1(candidates[0].encode("utf-8")).hexdigest()[:16]
    dest = dest_dir / f"{key}.jpg"
    if dest.exists() and dest.stat().st_size > 4000:
        return dest

    headers = {
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36",
        "Referer": "https://www.1688.com/",
    }
    for cand in candidates:
        try:
            req = urllib.request.Request(cand, headers=headers)
            with urllib.request.urlopen(req, timeout=15) as resp:
                raw = resp.read()
            im = Image.open(io.BytesIO(raw))
            if im.width < 200 or im.height < 200:
                continue
            im = im.convert("RGB")
            if max(im.width, im.height) > 900:
                im.thumbnail((900, 900), Image.Resampling.LANCZOS)
            im.save(dest, "JPEG", quality=90, optimize=True)
            return dest
        except Exception:
            continue
    return None


def batch_swift_ocr(paths: list[Path]) -> dict[str, dict]:
    out_map: dict[str, dict] = {}
    unique_paths = sorted({str(p) for p in paths if p and p.exists()})
    batch_size = 40
    for i in range(0, len(unique_paths), batch_size):
        chunk = unique_paths[i : i + batch_size]
        proc = subprocess.run(["swift", "-", *chunk], input=SWIFT_OCR_SCRIPT, text=True, capture_output=True)
        if proc.returncode != 0:
            raise RuntimeError(f"Swift OCR failed: {proc.stderr}")
        items = json.loads(proc.stdout.strip() or "[]")
        for it in items:
            out_map[it["path"]] = it
    return out_map


def main():
    yitian_data = json.loads(YITIAN_RAW.read_text(encoding="utf-8"))
    mingmei_data = json.loads(MINGMEI_RAW.read_text(encoding="utf-8"))
    mingmei_supp = json.loads(MINGMEI_SUPP.read_text(encoding="utf-8")) if MINGMEI_SUPP.exists() else {"offers": []}

    # Use full 246-offer Mingmei crawl if available, otherwise fall back to original raw
    mingmei_offers = mingmei_supp.get("offers") or mingmei_data.get("offers", [])

    print(f"Downloading Yitian photos ({len(yitian_data['offers'])} offers)...")
    yitian_downloaded = []
    for o in yitian_data["offers"]:
        p = download_photo(o.get("img", ""), o.get("thumb_img", ""), YITIAN_PHOTO_DIR)
        yitian_downloaded.append((o, p))

    print(f"Downloading Mingmei photos ({len(mingmei_offers)} offers)...")
    mingmei_downloaded = []
    for o in mingmei_offers:
        p = download_photo(o.get("img", ""), o.get("thumb_img", ""), MINGMEI_PHOTO_DIR)
        mingmei_downloaded.append((o, p))

    all_paths = [p for _, p in yitian_downloaded + mingmei_downloaded if p is not None]
    print(f"Running Apple Swift Vision OCR on {len(set(all_paths))} unique downloaded photos...")
    ocr_map = batch_swift_ocr(all_paths)

    yitian_clean, yitian_rejected = [], []
    for o, p in yitian_downloaded:
        if not p or str(p) not in ocr_map:
            yitian_rejected.append({"title": o["title"], "reason": "no_photo_or_unreadable"})
            continue
        res = ocr_map[str(p)]
        if res["has_zh"]:
            yitian_rejected.append({"title": o["title"], "photo": str(p), "ocr_text": res["text"], "reason": "chinese_text_detected"})
        else:
            entry = dict(o)
            entry["local_photo"] = str(p)
            entry["ocr_text"] = res["text"]
            yitian_clean.append(entry)

    mingmei_clean, mingmei_rejected = [], []
    for o, p in mingmei_downloaded:
        if not p or str(p) not in ocr_map:
            mingmei_rejected.append({"title": o["title"], "reason": "no_photo_or_unreadable"})
            continue
        res = ocr_map[str(p)]
        if res["has_zh"]:
            mingmei_rejected.append({"title": o["title"], "photo": str(p), "ocr_text": res["text"], "reason": "chinese_text_detected"})
        else:
            entry = dict(o)
            entry["local_photo"] = str(p)
            entry["ocr_text"] = res["text"]
            mingmei_clean.append(entry)

    report = {
        "yitian_total": len(yitian_downloaded),
        "yitian_clean_count": len(yitian_clean),
        "yitian_rejected_count": len(yitian_rejected),
        "mingmei_total": len(mingmei_downloaded),
        "mingmei_clean_count": len(mingmei_clean),
        "mingmei_rejected_count": len(mingmei_rejected),
        "yitian_clean": yitian_clean,
        "yitian_rejected": yitian_rejected,
        "mingmei_clean": mingmei_clean,
        "mingmei_rejected": mingmei_rejected,
    }
    report_path = RAW_DIR / "ocr_audit_report.json"
    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"YITIAN  -> Total: {report['yitian_total']} | Clean (0 Chinese): {report['yitian_clean_count']} | Rejected: {report['yitian_rejected_count']}")
    print(f"MINGMEI -> Total: {report['mingmei_total']} | Clean (0 Chinese): {report['mingmei_clean_count']} | Rejected: {report['mingmei_rejected_count']}")
    print(f"Report saved -> {report_path}")


if __name__ == "__main__":
    main()
