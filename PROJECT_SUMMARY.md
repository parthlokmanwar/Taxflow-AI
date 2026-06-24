# TaxFlow AI — Project Summary

> **Purpose of this file:** Onboarding context for a fresh Claude Code session. Read this first to understand the entire project without re-exploring everything.

---

## 1. What This Project Is

**TaxFlow AI** is an AI-powered tax optimization platform for **Indian taxpayers** — freelancers, company directors, and salaried professionals. It ingests bank statements and receipts, categorizes transactions, tracks deductions, and recommends the optimal ITR filing strategy, with an AI advisor on top.

**Target tax year:** FY 2025-26 (New Regime defaults).

---

## 2. Architecture (Monorepo)

```
Taxflow-AI-main/
├── backend/                  # FastAPI (Python, async)
│   ├── app/
│   │   ├── models/           # SQLAlchemy ORM models (10 tables)
│   │   ├── routes/           # 11 domain routers
│   │   ├── services/         # OCR, CSV parser, PDF export, Google OAuth
│   │   └── utils/            # auth, db, security, settings, tax_calc
│   ├── alembic/              # DB migrations (0001_initial.py)
│   └── Dockerfile
├── frontend/                 # React 18 + Vite + Tailwind
│   ├── src/
│   │   ├── components/       # NavBar, ScreenShell, ProtectedRoute, HealthGauge
│   │   ├── pages/            # Dashboard, Upload, TaxOptimizer, AIChat, etc.
│   │   └── services/api.js   # Axios client w/ Bearer token interceptor
│   └── Dockerfile
├── docker-compose.yml        # Multi-container orchestration
├── requirements.txt          # Python deps
├── package.json              # Root npm config
└── test_*.py                 # Manual integration/demo scripts
```

---

## 3. Tech Stack

**Backend**
- FastAPI 0.110+ (async HTTP)
- SQLAlchemy 2.0+ async ORM (asyncpg driver)
- PostgreSQL
- Alembic (migrations)
- Pydantic (validation/settings)
- python-jose + bcrypt (JWT auth + password hashing)
- httpx (async client for OpenRouter)
- pandas (CSV parsing)
- reportlab (PDF generation)

**Frontend**
- React 18.3, Vite 5.4, react-router-dom 6.26
- Tailwind CSS 3.4
- Axios

**External Integrations**
- **OpenRouter API** — `qwen/qwen2.5-vl-72b-instruct` (receipt OCR/vision), `meta-llama/llama-3.3-70b-instruct` (AI chat). Needs `OPENROUTER_API_KEY`.
- **Google OAuth 2.0** — scaffold present, optional (needs `GOOGLE_OAUTH_*`).

**Infra**
- Docker + Docker Compose, Python 3.12 (slim), Node 20 (Alpine)

---

## 4. Entry Points & Running

| Component | Entry | Notes |
|---|---|---|
| Backend | `backend/app/main.py` | `alembic upgrade head && uvicorn app.main:app --host 0.0.0.0 --port 8000` |
| Frontend | `frontend/src/main.jsx` → `App.jsx` | Vite dev server port 5173, proxies `/api` → backend:8000 |
| Config | `.env` (template: `.env.example`) | `DATABASE_URL`, `JWT_SECRET`, `OPENROUTER_API_KEY`, `GOOGLE_OAUTH_*`, `CORS_ORIGINS`, `VITE_API_BASE_URL` |

---

## 5. Database Schema (PostgreSQL — 10 tables)

| Table | Purpose |
|---|---|
| `users` | Auth + profile (email, password hash, OAuth sub, user type, ITR form) |
| `transactions` | Bank txns (date, amount, direction, category, deductibility, section, FY) |
| `receipts` | OCR output (merchant, amount, GSTIN, GST, 80C/80D flags) |
| `tds_entries` | TDS deductions (deductor TAN, section, quarter, amount) |
| `tax_reports` | Generated summaries (taxable income, liability, TDS credit, refund/payable) |
| `advance_tax` | Quarterly instalments (due/paid dates, challan ref) |
| `gst_credits` | GST ITC claims (invoice date, vendor GSTIN, ITC eligibility) |
| `deductions_80` | Section 80C/80D items (section, instrument, proof URL) |
| `matches` | Receipt↔transaction pairings (match score, status) |
| `notifications` | User alerts (title, body, severity: info/warn/critical) |

---

## 6. API Routes

| Route | Method | Purpose |
|---|---|---|
| `/health` | GET | Health check |
| `/api/auth/register` | POST | Register |
| `/api/auth/login` | POST | Email/password login |
| `/api/auth/refresh` | POST | JWT refresh |
| `/api/auth/me` | GET | Current user |
| `/api/auth/google/start` | GET | Google OAuth URL |
| `/api/auth/google/callback` | POST | OAuth code exchange |
| `/api/transactions` | GET, POST | List/create transactions |
| `/api/transactions/{id}` | DELETE | Remove transaction |
| `/api/receipts` | GET | List receipts |
| `/api/receipts/{id}` | GET, DELETE | View/remove receipt |
| `/api/upload/bank-statement` | POST | Upload bank CSV (background parse) |
| `/api/upload/receipt` | POST | Upload receipt image (background OCR) |
| `/api/tax/optimize` | GET | ITR-3 vs ITR-4 comparison |
| `/api/tax/audit-score` | GET | Audit risk assessment |
| `/api/tax/health-score` | GET | Data quality score |
| `/api/tds/entry` | POST | Add TDS entry |
| `/api/tds/summary` | GET | TDS summary |
| `/api/tds` | GET | List TDS entries |
| `/api/tds/{id}` | DELETE | Remove TDS entry |
| `/api/tds/import` | POST | **STUB** — Form 26AS import (not implemented) |
| `/api/gst/itc-summary` | GET | GST ITC summary by rate |
| `/api/deductions/summary` | GET | 80C/80D summary |
| `/api/advance-tax/schedule` | GET | Quarterly advance tax schedule |
| `/api/matches/auto` | GET | Auto-match receipts↔transactions |
| `/api/matches/{id}/confirm` | POST | Confirm match (**not persisted**) |
| `/api/notifications` | GET | List notifications |
| `/api/ai/chat` | POST | AI advisor (financial context injected) |
| `/api/report/generate` | GET | Download tax report PDF |

---

## 7. Key Business Logic

- **Tax calc** (`utils/tax_calc.py`): FY 2025-26 new regime, ₹12L Section 87A rebate (hardcoded), 4% cess.
- **CSV parser** (`services/parser.py`): auto-detects 8 bank formats (HDFC, SBI, ICICI, Axis, Kotak, Yes Bank, IndusInd + generic fallback); keyword-based category & deductibility tagging.
- **OCR** (`services/ocr.py`): receipt image → OpenRouter Vision → structured JSON.
- **Matching** (`routes/matches.py`): date proximity ±3 days + amount tolerance 2%, score-based.
- **AI chat** (`routes/ai_chat.py`): injects user's transaction summary as system-prompt context.
- **Auth** (`utils/security.py`): 15-min access token, 7-day refresh token.
- **Hardcoded limits**: 80C = ₹150,000; 80D = ₹25,000.

---

## 8. Known Issues / TODOs

1. `/api/tds/import` (Form 26AS) is a **stub** — no implementation.
2. Receipt↔transaction matches **not persisted** after `/confirm`.
3. No transaction **edit** endpoint (only delete; corrections need re-entry).
4. No pagination UI — frontend hardcodes 200 rows despite limit/offset support.
5. **No automated test suite** — only manual integration scripts (`test_full_system.py`, `test_upload.py`).
6. `app/models/users.py` is a duplicate/alias of `user.py` — potential confusion.
7. Section 87A rebate (₹12L) hardcoded — no flexibility for rule changes.
8. No rate limiting on API.
9. Multi-year FY support missing (defaults to FY2025-26).
10. Services swallow exceptions and fall back to defaults — weak error surfacing.

---

## 9. Testing

- `test_full_system.py` — integration suite (health, auth, upload, OCR, txns, TDS, optimize, report, AI chat)
- `test_upload.py` — upload demo
- `create_test_files.py` — generate test data
- `test_bank.csv`, `test_receipt.jpg` — sample fixtures

---

## 10. Quick Orientation for New Session

- **Backend logic lives in** `backend/app/routes/` (endpoints) + `backend/app/services/` (heavy lifting).
- **Frontend pages** map 1:1 to features in `frontend/src/pages/`.
- **API contract** is centralized in `frontend/src/services/api.js`.
- **DB changes** go through Alembic (`backend/alembic/versions/`).
- Project is clean, async-first, well-separated. Main weak spots: no real tests, several stubbed/non-persisted features.

---

*Generated 2026-06-24. Update this file as the project evolves.*
