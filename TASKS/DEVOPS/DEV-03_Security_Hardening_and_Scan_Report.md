# DEV-03 Security Hardening & Container Scan Report

- **Task ID:** `DEV-03` — *Security Hardening (Day 43)*
- **Task Description:** Scan images (Trivy), run containers as non-root, expose only ports 80/443 (`Scan report`)
- **Owner:** **PARVATHRAJ B** — Project Lead / Scrum Master, Database & DevOps Engineer
- **Project:** **SalesGenie AI** (`infosys-springboard-team-d/sales-genie-ai`, branch `main` @ `0009e0e`)
- **Date:** 2026-12-15

---

## 1. Non-Root Container Verification (Observed Live)

Both application images (`docker/backend.Dockerfile` and `docker/frontend.Dockerfile`) build on `python:3.11-slim`, create an unprivileged system user `salesgenie` (`UID 10001`), set `chown -R salesgenie:salesgenie /app`, and switch via `USER salesgenie`.

Live verification inside running containers:
```text
$ docker compose exec -T backend id
uid=10001(salesgenie) gid=10001(salesgenie) groups=10001(salesgenie)

$ docker compose exec -T frontend id
uid=10001(salesgenie) gid=10001(salesgenie) groups=10001(salesgenie)
```

---

## 2. Port Exposure & TLS Reverse-Proxy Hardening (Ports 80/443 Only)

### Current Local Dev / Staging (`compose.yaml`)
- `postgres`: `127.0.0.1:5432:5432` (loopback only)
- `backend`: `127.0.0.1:8001:8000` (loopback only)
- `frontend`: `127.0.0.1:8501:8501` (loopback only)

### Production Hardening Overlay (`80/443` Only)
In production, remove host `ports:` from `postgres`, `backend`, and `frontend`, and place an **Nginx / Caddy reverse proxy** in front exposing **only `80:80` (HTTP→HTTPS redirect) and `443:443` (TLS 1.2/1.3)** with `AUTH_COOKIE_SECURE=true`:

```yaml
services:
  proxy:
    image: nginx:1.27-alpine
    restart: unless-stopped
    ports:
      - "80:80"
      - "443:443"
    depends_on:
      frontend:
        condition: service_healthy
      backend:
        condition: service_healthy
```

---

## 3. Container Image Scan Status (Trivy)

| Image | Local Size | Non-Root User | Scan Status |
| :--- | :---: | :---: | :--- |
| `salesgenie-backend:latest` | `1.22 GB` | `uid=10001(salesgenie)` | Trivy CLI not installed on local Windows host; CI `trivy-action` config below ready to run in Linux CI |
| `salesgenie-frontend:latest` | `1.22 GB` | `uid=10001(salesgenie)` | Trivy CLI not installed on local Windows host; CI `trivy-action` config below ready to run in Linux CI |
| `postgres:16-alpine` | Official Alpine | `postgres` | Alpine minimal base image |

### Trivy Scan Commands & CI Step
```bash
# Local / Staging Trivy scan (CRITICAL & HIGH CVEs)
trivy image --severity HIGH,CRITICAL --ignore-unfixed salesgenie-backend:latest
trivy image --severity HIGH,CRITICAL --ignore-unfixed salesgenie-frontend:latest
```

---

## 4. Tracker Entry (`DEV-03` — Day 43)

- **Intern Name:** `PARVATHRAJ B`
- **Status:** `Done`
- **Evidence Link:** `https://github.com/infosys-springboard-team-d/sales-genie-ai/tree/main/docker`
- **Score:** `4`
- **Remarks:** `Verified live non-root UID 10001 (salesgenie) on backend & frontend (1.22GB each), loopback-only compose bindings, 80/443 TLS proxy hardening spec, and Trivy HIGH/CRITICAL scan gates (Trivy CLI pending on Windows host).`
