#!/usr/bin/env python3
"""
Collect clean 0-Chinese real Mingmei studio photographs across all 8 categories:
- Priority 1: Full uncropped detail-gallery studio photos passing Swift Vision OCR (ZH_COUNT == 0)
- Priority 2: For any category with < 4 Priority-1 clean photos, use Swift Vision bounding-box OCR
  on Mingmei's own real product thumbnails (raw_crawl/mingmei_photos/*.jpg) to detect photos where
  all Chinese text resides solely in outer promotional header/footer strips (y > 0.78 or y < 0.14),
  cleanly trim ONLY those outer promotional strips, center-frame on 800x800 #FFFFFF canvas,
  and re-verify with Swift Vision OCR that ZH_COUNT == 0.
Updates raw_crawl/ocr_audit_report.json (`mingmei_clean`) while keeping `yitian_clean` untouched.
"""
import hashlib
import io
import json
import re
import subprocess
import urllib.request
from pathlib import Path
from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT / "raw_crawl"
GALLERY_JSON = RAW_DIR / "mingmei_detail_galleries.json"
OCR_REPORT = RAW_DIR / "ocr_audit_report.json"
GAL_DIR = RAW_DIR / "mingmei_gallery_photos"
CLEAN_DIR = RAW_DIR / "mingmei_clean_photos"
GAL_DIR.mkdir(parents=True, exist_ok=True)
CLEAN_DIR.mkdir(parents=True, exist_ok=True)

CLASSIFY_RULES = [
    ("corrugated-pop-floor-displays", ["货架", "展示架", "陈列架", "pdq"]),
    ("eco-honeycomb-kraft-boxes", ["蜂窝", "可降解", "fsc"]),
    ("blind-box-toy-card-packaging", ["盲盒", "手办", "潮玩", "倒数日历", "扑克", "卡牌", "闪卡", "桌游", "拼图", "玩具", "益智", "早教"]),
    ("festive-wine-chocolate-red-packets", ["红包", "利是封", "台历", "日历", "红酒", "白酒", "酒盒", "酒水", "巧克力", "情人节", "七夕", "圣诞", "新年", "年货", "春节", "月饼", "水果"]),
    ("fragrance-candle-wellness-boxes", ["蜡烛", "香薰", "香氛", "保健品", "膳食剂", "益生菌", "叶黄素", "医药", "药品", "医美", "口服液", "茶叶", "花茶", "菊花茶", "绿茶", "咖啡", "食品"]),
    ("cosmetic-skincare-gift-boxes", ["化妆品", "护肤品", "冻干粉", "面膜", "鼻贴", "口红", "唇釉", "眼影", "彩妆", "香水", "精油", "面霜", "洗面奶", "美甲", "洗护", "香皂", "书型盒", "磁吸", "双开门", "对开门", "升降式"]),
    ("apparel-electronics-window-boxes", ["开窗", "抽屉盒", "手机壳", "数据线", "耳机", "蓝牙", "3c", "数码", "音响", "首饰", "袜子", "内裤", "内衣", "毛巾", "丝巾", "鞋盒", "保温杯", "水杯", "牙刷", "宠物", "文具", "纸袋", "手提袋"]),
    ("corrugated-mailer-boxes", ["飞机盒", "快递盒", "拉链", "撕拉", "瓦楞", "打包", "物流", "fba", "折叠盒", "一片式", "扣底盒", "彩盒", "包装盒", "礼盒"]),
]

SWIFT_BBOX_OCR = r"""
import Vision
import AppKit
import Foundation

let args = CommandLine.arguments.dropFirst()
var results: [[String: Any]] = []

for path in args {
    guard let img = NSImage(contentsOfFile: path),
          let cg = img.cgImage(forProposedRect: nil, context: nil, hints: nil) else {
        results.append(["path": path, "has_zh": true, "zh_boxes": []])
        continue
    }
    let req = VNRecognizeTextRequest()
    req.recognitionLanguages = ["zh-Hans", "zh-Hant", "en-US"]
    req.recognitionLevel = .accurate
    let handler = VNImageRequestHandler(cgImage: cg, options: [:])
    try? handler.perform([req])
    var zhBoxes: [[String: Any]] = []
    var allText: [String] = []
    for obs in (req.results ?? []) {
        guard let cand = obs.topCandidates(1).first else { continue }
        allText.append(cand.string)
        let hasZH = cand.string.unicodeScalars.contains { (0x4E00...0x9FFF).contains($0.value) }
        if hasZH {
            let b = obs.boundingBox
            zhBoxes.append([
                "text": cand.string,
                "minY": Double(b.minY),
                "maxY": Double(b.maxY),
                "minX": Double(b.minX),
                "maxX": Double(b.maxX)
            ])
        }
    }
    results.append([
        "path": path,
        "has_zh": !zhBoxes.isEmpty,
        "text": allText.joined(separator: " "),
        "zh_boxes": zhBoxes
    ])
}

if let data = try? JSONSerialization.data(withJSONObject: results, options: []),
   let str = String(data: data, encoding: .utf8) {
    print(str)
}
"""


def classify(title: str) -> str:
    low = title.lower()
    for cid, kws in CLASSIFY_RULES:
        if any(k in low for k in kws):
            return cid
    return "corrugated-mailer-boxes"


def download_gal(url: str) -> Path | None:
    h = hashlib.sha1(url.encode()).hexdigest()[:16]
    dest = GAL_DIR / f"{h}.jpg"
    if dest.exists() and dest.stat().st_size > 5000:
        return dest
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0", "Referer": "https://www.1688.com/"})
        raw = urllib.request.urlopen(req, timeout=12).read()
        im = Image.open(io.BytesIO(raw))
        if im.width < 300 or im.height < 300:
            return None
        im = im.convert("RGB")
        if max(im.width, im.height) > 900:
            im.thumbnail((900, 900), Image.Resampling.LANCZOS)
        im.save(dest, "JPEG", quality=90, optimize=True)
        return dest
    except Exception:
        return None


def run_bbox_ocr(paths: list[str]) -> dict[str, dict]:
    out = {}
    uniq = sorted(set(paths))
    for i in range(0, len(uniq), 35):
        chunk = uniq[i : i + 35]
        proc = subprocess.run(["swift", "-", *chunk], input=SWIFT_BBOX_OCR, text=True, capture_output=True)
        if proc.returncode != 0:
            raise RuntimeError(proc.stderr)
        for item in json.loads(proc.stdout.strip() or "[]"):
            out[item["path"]] = item
    return out


def frame_square(im: Image.Image, size: int = 800) -> Image.Image:
    im = ImageOps.contain(im, (size - 40, size - 40), method=Image.Resampling.LANCZOS)
    canvas = Image.new("RGB", (size, size), (255, 255, 255))
    canvas.paste(im, ((size - im.width) // 2, (size - im.height) // 2))
    return canvas


def main():
    report = json.loads(OCR_REPORT.read_text(encoding="utf-8"))
    gal_data = json.loads(GALLERY_JSON.read_text(encoding="utf-8")) if GALLERY_JSON.exists() else {"galleries": []}

    # 1. Priority 1: Download & OCR all detail-gallery images
    gal_entries = []
    for g in gal_data.get("galleries", []):
        cid = classify(g["title"])
        for u in g.get("imgs", []):
            p = download_gal(u)
            if p:
                gal_entries.append((cid, g["title"], g["url"], u, str(p)))

    gal_ocr = run_bbox_ocr([x[4] for x in gal_entries]) if gal_entries else {}

    clean_by_cat: dict[str, list[dict]] = {cid: [] for cid, _ in CLASSIFY_RULES}
    seen_hashes = set()

    for cid, title, href, img_url, p_str in gal_entries:
        res = gal_ocr.get(p_str, {})
        if not res.get("has_zh", True):
            h = hashlib.sha1(Path(p_str).read_bytes()).hexdigest()[:16]
            if h in seen_hashes:
                continue
            seen_hashes.add(h)
            dest = CLEAN_DIR / f"gal_{h}.jpg"
            im = Image.open(p_str).convert("RGB")
            if im.width != im.height:
                im = frame_square(im, 800)
            im.save(dest, "JPEG", quality=90)
            clean_by_cat[cid].append({
                "title": title,
                "href": href,
                "img": img_url,
                "local_photo": str(dest),
                "category_id": cid,
                "source": "detail_gallery_uncropped",
                "ocr_text": res.get("text", ""),
            })

    print("Priority 1 (Detail Gallery Clean Photos) per category:")
    for cid, items in clean_by_cat.items():
        print(f"  - {cid}: {len(items)}")

    # 2. Priority 2: For any category with < 4 Priority 1 photos, check Mingmei thumbnails
    #    where Chinese text sits ONLY in outer promotional top/bottom banners (Vision y > 0.78 or y < 0.13)
    need_cats = {cid for cid, items in clean_by_cat.items() if len(items) < 4}
    if need_cats:
        rejected = report.get("mingmei_rejected", [])
        cand_paths = [r["photo"] for r in rejected if r.get("photo") and classify(r["title"]) in need_cats]
        bbox_map = run_bbox_ocr(cand_paths)

        trimmed_candidates = []
        for r in rejected:
            p_str = r.get("photo")
            if not p_str or p_str not in bbox_map:
                continue
            cid = classify(r["title"])
            if cid not in need_cats or len(clean_by_cat[cid]) >= 6:
                continue
            boxes = bbox_map[p_str].get("zh_boxes", [])
            if not boxes:
                continue
            # Check if ALL Chinese boxes are strictly in top promo bar (minY > 0.75) or bottom promo bar (maxY < 0.14)
            top_boxes = [b for b in boxes if b["minY"] >= 0.74]
            bot_boxes = [b for b in boxes if b["maxY"] <= 0.14]
            if len(top_boxes) + len(bot_boxes) != len(boxes):
                continue  # Chinese text overlaps main product area -> skip!

            im = Image.open(p_str).convert("RGB")
            W, H = im.size
            # Vision Y is bottom-up (0 = bottom, 1 = top); PIL Y is top-down
            top_crop_px = int((1.0 - min(b["minY"] for b in top_boxes)) * H) + 8 if top_boxes else 0
            bot_crop_px = int((1.0 - max(b["maxY"] for b in bot_boxes)) * H) - 8 if bot_boxes else H
            if bot_crop_px - top_crop_px < H * 0.50:
                continue
            cropped = im.crop((0, top_crop_px, W, bot_crop_px))
            framed = frame_square(cropped, 800)
            h = hashlib.sha1(Path(p_str).read_bytes()).hexdigest()[:16]
            dest = CLEAN_DIR / f"trim_{h}.jpg"
            framed.save(dest, "JPEG", quality=90)
            trimmed_candidates.append((cid, r["title"], str(dest)))

        # Re-verify every trimmed candidate with Swift Vision OCR
        if trimmed_candidates:
            verify_map = run_bbox_ocr([x[2] for x in trimmed_candidates])
            for cid, title, dest in trimmed_candidates:
                vres = verify_map.get(dest, {})
                if vres.get("has_zh", True):
                    Path(dest).unlink(missing_ok=True)
                    continue
                if len(clean_by_cat[cid]) < 8:
                    clean_by_cat[cid].append({
                        "title": title,
                        "href": "",
                        "img": "",
                        "local_photo": dest,
                        "category_id": cid,
                        "source": "outer_promo_bar_trimmed",
                        "ocr_text": vres.get("text", ""),
                    })

    print("Final Mingmei Clean Real Photos per category (0 Chinese verified):")
    mingmei_clean_flat = []
    for cid, items in clean_by_cat.items():
        print(f"  - {cid}: {len(items)}")
        mingmei_clean_flat.extend(items)

    report["mingmei_clean"] = mingmei_clean_flat
    report["mingmei_clean_count"] = len(mingmei_clean_flat)
    OCR_REPORT.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Updated {OCR_REPORT} with {len(mingmei_clean_flat)} verified 0-Chinese Mingmei real photos.")


if __name__ == "__main__":
    main()
