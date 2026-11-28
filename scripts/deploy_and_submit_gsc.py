#!/usr/bin/env python3
"""
Env-Driven Deployment, Pre-Flight Security Check, IndexNow Broadcast & GSC Sitemap Trigger
for Dongguan Mingmei Printing Products Co., Ltd. (MINGMEI).
"""
import argparse
import json
import os
import pty
import ssl
import subprocess
import sys
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(os.environ.get("SITE_ROOT", Path(__file__).resolve().parent.parent)).resolve()
DIST_DIR = ROOT / "site" / "dist"
if not DIST_DIR.exists():
    DIST_DIR = ROOT / "dist"

cfg_path = ROOT / "mingmei_site_config.json"
if not cfg_path.exists():
    cfg_path = ROOT / "templates" / "site_config.json"
CONFIG = json.loads(cfg_path.read_text(encoding="utf-8"))

DOMAIN = os.environ.get("SITE_DOMAIN", CONFIG["domain"])
BASE_URL = f"https://{DOMAIN}"
INDEXNOW_KEY = os.environ.get("INDEXNOW_KEY", CONFIG["indexnow_key"])


def run_pty(cmd: list[str], password: str) -> str:
    pid, fd = pty.fork()
    if pid == 0:
        os.execvp(cmd[0], cmd)
    out = b""
    sent = False
    while True:
        try:
            chunk = os.read(fd, 4096)
            if not chunk:
                break
            out += chunk
            if password and not sent and b"password:" in out.lower():
                os.write(fd, (password + "\n").encode("utf-8"))
                sent = True
        except OSError:
            break
    _, status = os.waitpid(pid, 0)
    os.close(fd)
    rc = os.waitstatus_to_exitcode(status)
    txt = out.decode("utf-8", errors="replace")
    if rc != 0:
        raise RuntimeError(f"Command failed ({rc}):\n{txt}")
    return txt


def preflight_gate():
    gate = Path(__file__).resolve().parent / "verify_preflight_security.py"
    if gate.exists():
        subprocess.run([sys.executable, str(gate)], check=True)


def deploy(dist_dir: Path):
    preflight_gate()
    host = os.environ["DEPLOY_HOST"]
    port = os.environ.get("DEPLOY_PORT", "22")
    user = os.environ["DEPLOY_USER"]
    pw = os.environ.get("DEPLOY_PASS", "")
    webroot = os.environ.get("DEPLOY_PATH", f"/var/www/{DOMAIN}")

    tar_path = Path("/tmp/mingmei_site_dist_upload.tar.gz")
    env = os.environ.copy()
    env["COPYFILE_DISABLE"] = "1"
    subprocess.run(["tar", "-czf", str(tar_path), "-C", str(dist_dir), "."], env=env, check=True)
    run_pty(["scp", "-P", port, "-o", "StrictHostKeyChecking=no", "-o", "PubkeyAuthentication=no", str(tar_path), f"{user}@{host}:/tmp/mingmei_site_dist_upload.tar.gz"], pw)
    remote = (
        f"mkdir -p {webroot} && rm -rf {webroot}/* && "
        f"tar -xzf /tmp/mingmei_site_dist_upload.tar.gz -C {webroot} && "
        f"find {webroot} -name '._*' -delete && "
        f"chown -R www-data:www-data {webroot} && chmod -R a+rX {webroot} && "
        f"rm -f /tmp/mingmei_site_dist_upload.tar.gz && nginx -t && systemctl reload nginx"
    )
    if pw:
        remote = f"echo '{pw}' | sudo -S bash -c \"{remote}\""
    print(run_pty(["ssh", "-p", port, "-o", "StrictHostKeyChecking=no", "-o", "PubkeyAuthentication=no", f"{user}@{host}", remote], pw))
    tar_path.unlink(missing_ok=True)


def push_indexnow(dist_dir: Path):
    urls = []
    for sm in ("sitemap.xml", "sitemap-dpp.xml"):
        p = dist_dir / sm
        if p.exists():
            root = ET.fromstring(p.read_text(encoding="utf-8"))
            for el in root.findall(".//{http://www.sitemaps.org/schemas/sitemap/0.9}loc"):
                if el.text and el.text not in urls:
                    urls.append(el.text)
    (dist_dir / f"{INDEXNOW_KEY}.txt").write_text(INDEXNOW_KEY + "\n", encoding="utf-8")
    payload = json.dumps({
        "host": DOMAIN,
        "key": INDEXNOW_KEY,
        "keyLocation": f"{BASE_URL}/{INDEXNOW_KEY}.txt",
        "urlList": urls,
    }).encode("utf-8")
    for ep in ("https://www.bing.com/indexnow", "https://api.indexnow.org/indexnow"):
        req = urllib.request.Request(
            ep,
            data=payload,
            headers={"Content-Type": "application/json; charset=utf-8"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=25, context=ssl.create_default_context()) as resp:
                print(f"IndexNow [{ep}] HTTP {resp.status}: pushed {len(urls)} URLs")
        except Exception as e:
            print(f"IndexNow [{ep}] note ({len(urls)} URLs prepared): {e}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--deploy", action="store_true")
    ap.add_argument("--indexnow", action="store_true")
    args = ap.parse_args()
    if args.deploy:
        deploy(DIST_DIR)
    if args.indexnow:
        push_indexnow(DIST_DIR)
    if not args.deploy and not args.indexnow:
        preflight_gate()


if __name__ == "__main__":
    main()
