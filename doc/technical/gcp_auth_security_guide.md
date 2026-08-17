# Google Cloud Authentication & Web Security Guide

This guide explains how to secure and access the **SelectQuote Media Studio** on Google Cloud using **Google Cloud Authentication (`gcloud auth`, IAM, and Identity-Aware Proxy)** without exposing the application publicly.

---

## 🏛️ Security Architecture Overview

Because Google Cloud enforces **Domain Restricted Sharing** and principle of least privilege, access to the Media Studio is secured so only authenticated corporate accounts (`@oscarmoore.altostrat.com` or authorized Google Workspace users) can invoke the application.

```mermaid
flowchart TD
    subgraph "Authentication Methods"
        M1["Method 1: Google Auth Proxy Tunnel<br/><i>(scripts/launch_studio.sh)</i>"]
        M2["Method 2: Identity-Aware Proxy (IAP)<br/><i>(Enterprise HTTPS Load Balancer)</i>"]
        M3["Method 3: OAuth2 Google Sign-In<br/><i>(FastAPI Web Middleware)</i>"]
    end

    subgraph "Google Cloud Security Perimeter"
        IAM["Cloud Run IAM Verification<br/><code>roles/run.invoker</code>"]
        CloudRun["Google Cloud Run Service<br/><code>selectquote-media-agent</code>"]
    end

    M1 -->|"Local Authenticated Tunnel"| IAM
    M2 -->|"Google SSO Redirect"| IAM
    M3 -->|"OAuth2 Bearer Token"| IAM
    IAM --> CloudRun
```

---

## 🚀 Access Methods

### 1. Fast Authenticated Launcher (Recommended for Internal Teams)

For analysts, developers, and internal stakeholders who have `gcloud` installed, use the automated launcher:

```bash
./scripts/launch_studio.sh
```

**How it works:**
1. Checks your active `gcloud auth` account (`admin@oscarmoore.altostrat.com`).
2. Opens an encrypted local proxy tunnel on port `8080`.
3. Injects your Google identity tokens into all web requests automatically.
4. Opens **`http://localhost:8080/`** directly in your default browser.

---

### 2. Granting Team Members Access (IAM)

To allow colleagues or team members to access the service with their Google Cloud accounts:

```bash
gcloud run services add-iam-policy-binding selectquote-media-agent \
    --project=olbm-demo \
    --region=us-central1 \
    --member="user:colleague@oscarmoore.altostrat.com" \
    --role="roles/run.invoker"
```

To grant access to an entire Google Group or Google Workspace domain:
```bash
# Entire Google Group
gcloud run services add-iam-policy-binding selectquote-media-agent \
    --project=olbm-demo \
    --region=us-central1 \
    --member="group:marketing-team@oscarmoore.altostrat.com" \
    --role="roles/run.invoker"

# Entire Domain
gcloud run services add-iam-policy-binding selectquote-media-agent \
    --project=olbm-demo \
    --region=us-central1 \
    --member="domain:oscarmoore.altostrat.com" \
    --role="roles/run.invoker"
```

---

### 3. Enterprise Web Access via Identity-Aware Proxy (IAP)

For web-only users who do not use terminal CLI tools, Google Cloud provides **Identity-Aware Proxy (IAP)** in front of Cloud Run:

1. **Create a Serverless Network Endpoint Group (NEG)** pointing to `selectquote-media-agent`.
2. **Attach to an External Application Load Balancer**.
3. **Enable Cloud IAP**:
   * Prompts users with a standard Google Sign-In page (`accounts.google.com`).
   * Verifies group/user permissions before granting access to Cloud Run.
   * Eliminates the need for any local CLI tools.

---

### 4. Direct API Invocations with Identity Tokens

To invoke backend endpoints securely from scripts or automated pipelines:

```bash
# Get fresh Google Identity Token
TOKEN=$(gcloud auth print-identity-token)

# Query configuration status
curl -H "Authorization: Bearer ${TOKEN}" \
  https://selectquote-media-agent-814314551827.us-central1.run.app/api/config-status
```
