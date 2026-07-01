# The Malware Whisperer · AI-Powered Active Deception Platform

An advanced, high-fidelity cybersecurity platform built for active deception, static malware analysis, live command-and-control (C2) monitoring, and forensic reporting.

---

## 🏗️ Platform Architecture

```mermaid
graph TD
    A[React Frontend - SPA Router] -->|REST API & WS Client| B[FastAPI Backend - Single Process]
    B -->|Static Analysis| C[Androguard Engine]
    B -->|State & Telemetry| D[(SQLite Database)]
    B -->|Network Traffic Simulation| E[DNS Sinkhole]
    B -->|Reports| F[ReportLab PDF Generator]
    G[Live Malware / curl Client] -->|Traffic Intercept| H[Fake C2 Endpoint /c2/*]
    H -->|Persist event| D
    H -->|Broadcast via WS| A
```

The application is structured into two main components:
1. **Frontend (`malware-whisperer-frontend`)**: A React + Vite SPA using TypeScript, Tailwind CSS, and Framer Motion for high-fidelity animations and telemetry display.
2. **Backend (`malware-whisperer-backend`)**: A FastAPI Python service that runs static analysis (using Androguard), intercepts C2 traffic, spoof-sinks DNS logs, and generates forensic reports.

---

## ⚡ Quick Start

### 1. Prerequisites
- **Python**: version `3.12+`
- **Node.js**: version `20+` or `22+` (and npm)

### 2. Backend Setup
Navigate to the `malware-whisperer-backend` folder:
```bash
cd malware-whisperer-backend
cp .env.local.example .env.local   # then edit keys in .env.local
```

- **Run Dev Server (Automatic script)**:
  ```cmd
  run.bat
  ```
  *This will automatically configure a Python virtual environment (`venv`), install the required dependencies from `requirements.txt` / `requirements-dev.txt`, and boot the Uvicorn server on `http://localhost:8000`.*

- **Manual Startup**:
  ```bash
  python -m venv venv
  source venv/bin/activate  # Or .\venv\Scripts\activate on Windows
  pip install -r requirements.txt
  uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
  ```

### 3. Frontend Setup
Navigate to the `malware-whisperer-frontend` folder:
```bash
cd malware-whisperer-frontend
npm install
npm run dev
```
*The local development server opens at `http://localhost:5173`.*

---

## 📁 Workspace Structure

```
├── malware-whisperer-backend/
│   ├── app/
│   │   ├── main.py           # FastAPI server startup, middleware, & route declarations
│   │   ├── db.py             # SQLite structural JSON mapping & schema definitions
│   │   ├── analysis.py       # Androguard static scanner logic
│   │   ├── dns_sinkhole.py   # Active DNS sinkhole simulator
│   │   ├── pcap_parser.py    # PCAP parsing logic & traffic metrics
│   │   └── reports.py        # ReportLab PDF report generation
│   ├── tests/                # Pytest suite (140+ unit tests)
│   ├── run.bat               # Automated launcher script for Windows
│   └── requirements.txt      # Core backend dependencies
│
├── malware-whisperer-frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── analysis/     # Split modular Static Analysis panels
│   │   │   ├── auth/         # AuthGate with boot sequence loading panel
│   │   │   ├── deception/    # Live monitor panels (C2, DNS, Beacon)
│   │   │   └── layout/       # Sidebar nav & footer status bar
│   │   ├── pages/            # View pages (Upload, Deception, Kill Chain, CID)
│   │   ├── lib/
│   │   │   ├── api.ts        # Typed client wrapper for FastAPI requests
│   │   │   └── derive.ts     # IOC threat & correlation rules
│   │   ├── main.tsx          # Wrapped in SPA HashRouter
│   │   └── App.tsx           # Global routing & Layout framework
│   ├── index.html            # Main markup with custom SVG Favicon & SEO tags
│   └── package.json          # Node scripts and dev dependencies
```

---

## 🛡️ Security Hardening

To support production-grade requirements, the platform enforces strict security guidelines:
- **Production Secrets Validation**: Prevents boot-up with default secrets in production (enforces `ADMIN_ACCESS_KEY`, `JWT_SECRET_KEY`, and `AUDIT_HMAC_KEY`).
- **Timing-Safe Login Verification**: Employs `secrets.compare_digest` for verification in `/api/auth/login` to thwart side-channel attacks.
- **Secure Sessions**: Issues secure `auth_session` HTTP-Only cookies with configurable `SameSite` values (defaults to `Secure=True` in production).
- **Authentication Gate**: Enforces JWT verification checks across all `/api/*` endpoints except for public paths (`/health` and `/api/auth/login`).
- **CSRF Defense**: Enforces strict `Origin`/`Referer` validation matching for state-changing routes (`POST`, `DELETE`, `PUT`).
- **ZIP Bomb Archive Defenses**: Restricts compression extraction ratios (maximum 50x) and checks summed uncompressed size bounds during APK extraction.
- **Path Traversal Protection**: Sanitizes uploaded filenames to strip directory traversals (e.g. `../../` or backslashes `\\`).
- **SQLite JSON Security**: Employs exact-matching array patterns with `json_each(json_extract(analysis_json, '$.iocs.domains'))` in `db.py` to prevent SQL substring leakage.

---

## 🧪 Testing

### Backend Unit Tests
The backend has comprehensive unit tests covering security validations, database mapping, static scanner, and fake C2 behavior.
```bash
cd malware-whisperer-backend
.\venv\Scripts\pytest
```

---

## 🚀 Deployment

### Backend (Render Deployment)
The backend is designed for direct containerized hosting on Render using the `render.yaml` blueprint.
- Connected remote repository: `https://github.com/rohanambati-bot/cid-`
- Deployment uses the Docker runtime inside `malware-whisperer-backend/Dockerfile`.

### Frontend (Vercel Deployment)
The frontend is hosted as a serverless static bundle on Vercel.
- Live Web App: [https://malware-whisperer-frontend.vercel.app/](https://malware-whisperer-frontend.vercel.app/)
- Uses Hash Routing (`/#/...`) to prevent server routing conflicts and support browser refresh/navigation on deep-linked views.

**Render environment variables (production backend):**
- `ADMIN_ACCESS_KEY` — strong random admin login key (required)
- `JWT_SECRET_KEY` — JWT signing secret (required)
- `AUDIT_HMAC_KEY` — HMAC key for evidence ledger (required)
- `GEMINI_API_KEY` — enables AI officer briefs (optional; template fallback works)
- `DEMO_MODE=true` — enables read-only demo auth and pre-loaded demo case
- `ALLOWED_ORIGINS` — comma-separated frontend URLs (e.g. `https://malware-whisperer-frontend.vercel.app`)

Use [UptimeRobot](https://uptimerobot.com) or similar to ping `/health` every 10 minutes to avoid Render free-tier cold starts during judging.

---

## Demo Mode (For Judges)

1. Open the deployed app landing page.
2. Click **Launch Command Dashboard** to enter the workspace interface.
3. The platform automatically loads the latest analyzed package to display threat score dial, permissions, and decompilation.
4. Navigate to the **Deception** tab and click **Time Warp** or **Fire Test Beacon** to simulate a live active deception scenario with incoming C2 network logs, DNS redirections, and device fingerprints in real-time.

No access key or credentials required.

---

## Active Deception Setup (Local)

Live deception requires redirecting malware DNS to this backend. **Render cannot bind port 53** — run locally or on a VPS:

1. Start backend with DNS sinkhole: set `DNS_SINKHOLE_PORT=53` and run with admin/sudo privileges (or use port `5353` for testing).
2. Point the test device/emulator DNS to the backend machine IP.
3. Install a sample APK that beacons to a sinkholed domain; observe events on the **Live Deception** dashboard.

For hackathon demos without live malware, click the **Time Warp** button on the deception page.

---

## ⚠️ Known Limitations

- **Honeypot Port Mapping:** The fake C2 server listens only on the FastAPI backend port. Real malware traffic attempting to reach `80` or `443` will fail unless redirected to the FastAPI port via a local reverse proxy.
- **TLS/HTTPS Interception:** Plaintext HTTP C2 traffic is captured seamlessly. However, HTTPS C2 traffic cannot be intercepted by simple DNS sinkholing due to certificate trust boundary rules. (TLS-based behaviors must instead be analyzed via Frida SSL-pinning bypass scripts during runtime sandbox execution).
- **Static vs. Live Disconnection:** Uploading and statically analyzing an APK does not generate live deception traffic. The static scanner reads file structure and permissions offline, whereas the Deception interface requires real network telemetry (which is simulated via Time Warp/Test Beacon).
- **Unauthenticated Case ID:** The `case_id` query parameter and `x-case-id` header used for classifying intercepted C2 events are client-supplied and unauthenticated. They should not be treated as cryptographically bound or secure evidence of origin.
- **Port 53 Binding Requirements:** The DNS Sinkhole UDP server requires root/administrator privileges to bind to port 53. If not run as admin, it falls back to port `5353`, requiring client resolvers to support non-standard DNS ports.

---

## Roadmap

| Month | Focus |
|-------|--------|
| 1 | Multi-user analyst accounts, case management, per-analyst evidence attribution |
| 2 | Real dynamic sandbox (CAPE v2 / cloud emulator integration) |
| 3 | MISP / OpenCTI threat-intel feed integration |
| 4 | Court-admissible evidence packaging + legal review workflow |

---

## Creator & Team

| Name | Role | Notes |
|------|------|-------|
| Rohan Ambathi | Creator / full-stack platform lead | Project owner for the CID Hackathon submission |
| *(Add teammates)* | *(Role)* | *(Add contribution)* |

Implementation note: AI coding assistance was used for parts of implementation,
testing, repair, and documentation. The project ownership and submission
direction remain with Rohan Ambathi.

---

## Pitch Video

*(Add unlisted YouTube URL after recording — 90s: problem → architecture → demo → roadmap)*
