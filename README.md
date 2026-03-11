# 🚀 Sales Insight Automator

> **Rabbitt AI** — Upload sales data, get AI-generated executive briefings delivered to your inbox.

![Flow](https://img.shields.io/badge/Flow-Upload→AI→Email-7c63ff?style=for-the-badge)
![FastAPI](https://img.shields.io/badge/Backend-FastAPI-009688?style=flat-square)
![React](https://img.shields.io/badge/Frontend-React+Vite-61dafb?style=flat-square)
![Groq](https://img.shields.io/badge/AI-Groq_Llama_3.3-f55036?style=flat-square)
![Docker](https://img.shields.io/badge/Deploy-Docker-2496ed?style=flat-square)

---

## 📋 Table of Contents

- [Architecture](#architecture)
- [Quick Start (Docker)](#quick-start-docker)
- [Local Development](#local-development)
- [API Documentation](#api-documentation)
- [Security](#security)
- [CI/CD Pipeline](#cicd-pipeline)
- [Deployment](#deployment)
- [Environment Variables](#environment-variables)

---

## 🏗️ Architecture

```
┌──────────────┐     ┌──────────────────────────────────────────┐
│   Frontend   │     │              Backend (FastAPI)            │
│ React + Vite │────▶│                                          │
│   Port 3000  │     │  ┌─────────┐  ┌────────┐  ┌──────────┐  │
│              │     │  │ Parser  │─▶│  Groq  │─▶│  Resend  │  │
│  • File Upload│    │  │CSV/XLSX │  │ Llama  │  │  Mailer  │  │
│  • Email Input│    │  └─────────┘  │  3.3   │  └──────────┘  │
│  • Status UI  │    │               └────────┘        │       │
└──────────────┘     │                                 ▼       │
                     │                          📧 Email Sent   │
                     │                     Port 8000            │
                     └──────────────────────────────────────────┘
```

**End-to-End Flow:**
1. User uploads `.csv` / `.xlsx` file + enters recipient email
2. Backend validates file type, size, and rate limits
3. Parser extracts data structure, statistics, and preview
4. Groq (Llama 3.3 70B) generates an executive-style narrative summary
5. Resend delivers a professionally formatted HTML email

---

## 🐳 Quick Start (Docker)

```bash
# 1. Clone the repo
git clone https://github.com/your-username/sales-insight-automator.git
cd sales-insight-automator

# 2. Configure environment
cp .env.example .env
# Edit .env and add your GROQ_API_KEY and RESEND_API_KEY

# 3. Spin up the stack
docker-compose up --build

# 4. Open in browser
# Frontend:  http://localhost:3000
# Swagger:   http://localhost:8000/docs
# ReDoc:     http://localhost:8000/redoc
```

---

## 💻 Local Development

### Backend

```bash
cd backend
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # Mac/Linux

pip install -r requirements.txt
cp ../.env.example ../.env   # Configure your keys

uvicorn app.main:app --reload --port 8000
```

### Frontend

```bash
cd frontend
npm install
npm run dev    # Runs on http://localhost:3000
```

> The Vite dev server proxies `/api/*` requests to `http://localhost:8000` automatically.

---

## 📖 API Documentation

Once the backend is running, interactive docs are available at:

| Format | URL |
|--------|-----|
| **Swagger UI** | [http://localhost:8000/docs](http://localhost:8000/docs) |
| **ReDoc** | [http://localhost:8000/redoc](http://localhost:8000/redoc) |

### Key Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/v1/analyze` | Upload file + email → AI summary → email delivery |
| `GET` | `/api/v1/health` | Health check |
| `GET` | `/docs` | Swagger UI |

---

## 🔒 Security

| Layer | Measure | Details |
|-------|---------|---------|
| **Rate Limiting** | Per-IP throttling | 15 requests/minute (configurable) via `slowapi` |
| **CORS** | Origin whitelist | Only configured origins can make requests |
| **Input Validation** | Pydantic models | Email format, file type, and size validated server-side |
| **File Restrictions** | Type + size guards | Only `.csv`/`.xlsx`, max 10MB |
| **Error Handling** | No stack traces | Generic errors in production, no internal details leaked |
| **HTTP Headers** | Security headers | `X-Frame-Options`, `X-Content-Type-Options`, `X-XSS-Protection` via Nginx |
| **Container** | Non-root user | Backend runs as non-root `appuser` in Docker |
| **Dependencies** | Pinned versions | All deps version-locked in `requirements.txt` |

---

## ⚙️ CI/CD Pipeline

The GitHub Actions workflow (`.github/workflows/ci.yml`) triggers on PRs and pushes to `main`:

| Job | Description |
|-----|-------------|
| 🐍 Backend Lint | Ruff linter on Python code |
| 🧪 Backend Tests | Pytest unit tests |
| ⚛️ Frontend Build | Validates React/Vite production build |
| 🐳 Docker Build | Validates docker-compose config + builds both images |

---

## 🌐 Deployment

### Backend → Render

1. Create a new **Web Service** on [render.com](https://render.com)
2. Connect your GitHub repo
3. Set root directory to `backend`
4. Build command: `pip install -r requirements.txt`
5. Start command: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
6. Add environment variables from `.env.example`

### Frontend → Vercel

1. Import project on [vercel.com](https://vercel.com)
2. Set root directory to `frontend`
3. Framework preset: **Vite**
4. Add env variable: `VITE_API_URL=https://your-backend.onrender.com`

---

## 🔑 Environment Variables

See [`.env.example`](.env.example) for the full list:

| Variable | Required | Description |
|----------|----------|-------------|
| `GROQ_API_KEY` | ✅ | [console.groq.com](https://console.groq.com) |
| `RESEND_API_KEY` | ✅ | [resend.com](https://resend.com) |
| `ALLOWED_ORIGINS` | ❌ | CORS origins (default: `localhost:3000,5173`) |
| `MAX_FILE_SIZE_MB` | ❌ | Upload limit (default: `10`) |
| `RATE_LIMIT_PER_MINUTE` | ❌ | Per-IP rate limit (default: `15`) |
| `EMAIL_FROM` | ❌ | Sender address (default: `onboarding@resend.dev`) |
| `APP_ENV` | ❌ | `development` or `production` |

---

## 📄 License

MIT — Built with ❤️ by the Rabbitt AI Engineering Team.
