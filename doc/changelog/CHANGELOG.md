# Changelog: SelectQuote Term Life Media-Generating Agent

All notable changes, architectural milestones, bug fixes, and feature additions are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/).

---

## [Unreleased]

### Planned
- Interactive bounding box selection for localized inpainting in the Web GUI.
- Direct BigQuery logging for generation seeds, QC scores, and user remediation telemetry.
- Multi-product profile extension (Final Expense, Auto & Home Insurance).

---

## [v0.5.2] - 2026-08-10 09:35 EDT

### Added
- **Google Sign-In & Enterprise SSO Authentication Portal**:
  - Created [`static/login.html`](static/login.html): Branded SelectQuote authentication portal featuring official Google Identity Services (GIS) One-Tap / popup Sign-In button and Google Cloud corporate SSO.
  - Added cryptographic HMAC-SHA256 session token management (`sq_session` HttpOnly cookie) with 7-day expiration.
  - Implemented `/login`, `/api/auth/google-login`, `/api/auth/corp-login`, `/api/auth/user-info`, and `/api/auth/logout` endpoints in [`api/app.py`](api/app.py).
  - Protected the main studio workbench (`/`) and all REST endpoints with automated redirect to `/login` for unauthenticated visitors.
  - Updated studio top navigation bar in [`static/index.html`](static/index.html) with active user avatar, email badge, and Sign Out button.

---

## [v0.5.1] - 2026-08-10 08:18 EDT

### Added
- **Google Cloud IAM & Authenticated Web Security Suite**:
  - Created [`scripts/launch_studio.sh`](scripts/launch_studio.sh): Automated launcher that verifies `gcloud auth`, establishes a secure proxy tunnel, and automatically opens the authenticated web application in the default browser.
  - Granted `roles/run.invoker` IAM permission to `user:admin@oscarmoore.altostrat.com` on Cloud Run service `selectquote-media-agent`.
  - Added [`doc/technical/gcp_auth_security_guide.md`](doc/technical/gcp_auth_security_guide.md) detailing IAM permissions for team members/groups, Identity-Aware Proxy (IAP), and identity token authorization.

---

## [v0.5.0] - 2026-08-09 20:35 EDT

### Added
- **Google Cloud Run Production Deployment Suite**:
  - Created [`Dockerfile`](Dockerfile) containerizing FastAPI, Google ADK Media Agent, and Web GUI listening on Cloud Run's dynamic `$PORT`.
  - Added [`.dockerignore`](.dockerignore) for clean, lightweight container builds.
  - Created 1-click deployment script [`scripts/deploy_cloud_run.sh`](scripts/deploy_cloud_run.sh) deploying to `olbm-demo` in `us-central1`.
  - Added [`doc/technical/cloud_run_deployment_guide.md`](doc/technical/cloud_run_deployment_guide.md) documenting environment variables, auto-scaling (0 to 10 instances), and custom domain mapping.
- **Google Corp MCP Configuration**:
  - Updated [`~/.gemini/config/mcp_config.json`](file:///Users/oscarmoore/.gemini/config/mcp_config.json) to wrap Node/npx tools with Google's official `gpkg` client to strictly adhere to Corp Airlock and `gcert` security policies.
