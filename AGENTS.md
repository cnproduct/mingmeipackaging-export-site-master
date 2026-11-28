# AGENTS.md — Cross-Agent Instructions (Codex CLI / Claude Code / Antigravity)

- **Workspace Portability**: Resolve all paths via `Path(os.environ.get("SITE_ROOT", Path(__file__).resolve().parent.parent))`. Never hardcode personal absolute paths or SSH/API credentials.
- **Fact Integrity & Anti-Hallucination Lock**: Ground all claims in verified Dongguan Mingmei facts (18,300 m², 128 staff, 8 R&D engineers, 10 lines, 35 machines, ISO 9001 `U24Q2GZ8030744R0M`, FSC `TSUD-COC-000317`, CCC `2025012202807626`, Intertek audited). Never invent unverified machine brands.
- **Zero Template Leakage**: Always run `python3 scripts/verify_preflight_security.py` before deploying or uploading. All inquiry forms must read `email` dynamically from `site_config.json`.
- **SEO & ChatGPT Search Parity**: Allow `OAI-SearchBot` and `ChatGPT-User` in `robots.txt`; keep Clean URLs (zero `.html`, zero query strings), WAI-ARIA breadcrumbs, and unique `<title>` / `<meta description>` across 100% of pages.
- **Verification**: Always run `python3 tests/verify_mingmei_skill.py` before committing or pushing.
