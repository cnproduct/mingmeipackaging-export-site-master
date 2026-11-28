# Deployment, Domain Migration & Operations Guide

## 1. Domain & Email Migration
When binding the production domain and official inquiry email:
```bash
python3 scripts/migrate_domain.py --domain <your-domain> --email sales@<your-domain>
```
This regenerates `mingmei_site_config.json`, rebuilds all 498 Clean-URL HTML pages, sitemaps, `llms.txt`, and `ai/` JSON endpoints, and runs both `audit_site.py` and `verify_preflight_security.py`.

## 2. Nginx Clean-URL Configuration
Ensure Nginx serves directory indexes cleanly without `.html` extensions:
```nginx
server {
    listen 443 ssl http2;
    server_name <your-domain> www.<your-domain>;
    root /var/www/<your-domain>;
    index index.html;

    location / {
        try_files $uri $uri/index.html $uri/ =404;
    }
}
```

## 3. Deploy + IndexNow + Google Search Console
```bash
export DEPLOY_HOST=your-host DEPLOY_PORT=2222 DEPLOY_USER=your-user DEPLOY_PASS=your-ssh-password DEPLOY_PATH=/var/www/<your-domain>
export SITE_DOMAIN=<your-domain>
python3 scripts/deploy_and_submit_gsc.py --deploy --indexnow
ego-browser nodejs < scripts/gsc_submit_sitemaps.js
```
