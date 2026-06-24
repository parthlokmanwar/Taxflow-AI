# TaxFlow AI — Complete Project Reference

> **Purpose:** Exhaustive technical reference for a fresh Claude Code session. Every file, model field, endpoint, business rule, and known bug is documented here so the next session needs zero re-exploration.
>
> **Generated:** 2026-06-24 · **App version:** 2.0 (per `main.py`)

---

## Table of Contents
1. [Overview](#1-overview)
2. [Repository Layout (full file tree)](#2-repository-layout)
3. [Tech Stack & Dependencies](#3-tech-stack--dependencies)
4. [Configuration & Environment](#4-configuration--environment)
5. [Running the Project](#5-running-the-project)
6. [Database Models (field-by-field)](#6-database-models)
7. [Alembic Migration & SCHEMA DRIFT ⚠️](#7-alembic-migration--schema-drift)
8. [Backend Utilities](#8-backend-utilities)
9. [Backend Services (business logic)](#9-backend-services)
10. [API Endpoints (every route, in detail)](#10-api-endpoints)
11. [Frontend Structure](#11-frontend-structure)
12. [Key Business Rules & Constants](#12-key-business-rules--constants)
13. [Known Issues, Bugs & TODOs](#13-known-issues-bugs--todos)
14. [Tests & Fixtures](#14-tests--fixtures)

---

## 1. Overview

**TaxFlow AI** is an AI-powered tax optimization platform for **Indian taxpayers** — freelancers, company directors, and salaried professionals. It ingests bank statements (CSV) and receipts (images), auto-categorizes transactions, tracks deductions/TDS/GST, computes tax under the **FY 2025-26 New Regime**, recommends the optimal ITR form (ITR-3 vs ITR-4), and provides an AI tax advisor plus a downloadable PDF report.

- **Currency:** INR (₹) throughout
- **Tax year:** FY 2025-26 (hardcoded as default `FY2025-26`)
- **Architecture:** Monorepo — FastAPI backend + React/Vite frontend + PostgreSQL, all Dockerized
- **App title/version:** "TaxFlow AI" v2.0 (FastAPI), v0.1.0 (npm)

---

## 2. Repository Layout

```
Taxflow-AI-main/
├── .docker_logs.txt                 # captured docker logs (artifact)
├── .env.example                     # env template
├── .gitignore
├── README.md                        # minimal run instructions
├── docker-compose.yml               # db + backend + frontend orchestration
├── requirements.txt                 # Python deps (also used by backend Dockerfile)
├── package.json                     # root npm: proxies scripts to frontend/
├── create_test_files.py             # generates test_bank.csv + test_receipt.jpg
├── test_full_system.py              # end-to-end integration test script
├── test_upload.py                   # upload demo script
├── test_bank.csv                    # sample bank statement fixture
├── test_receipt.jpg                 # sample receipt fixture
├── fetch_results.json               # test artifact
├── tc_results.txt / test_results.txt# test output artifacts
├── PROJECT_SUMMARY.md               # short summary (already created)
├── PROJECT_DETAILS.md               # THIS FILE
│
├── backend/
│   ├── Dockerfile                   # python:3.12-slim; runs alembic upgrade + uvicorn
│   ├── alembic.ini
│   ├── alembic/
│   │   ├── env.py
│   │   ├── README
│   │   ├── script.py.mako
│   │   └── versions/0001_initial.py # initial schema (SEE DRIFT WARNING §7)
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py                  # FastAPI app, CORS, /health, lifespan
│   │   ├── models/                  # SQLAlchemy ORM (Base = DeclarativeBase)
│   │   │   ├── __init__.py          # imports/registers all models
│   │   │   ├── base.py              # Base class
│   │   │   ├── user.py              # User
│   │   │   ├── users.py             # DUPLICATE/alias of user.py (confusing)
│   │   │   ├── transaction.py       # Transaction
│   │   │   ├── receipt.py           # Receipt
│   │   │   ├── tds_entry.py         # TDSEntry
│   │   │   ├── tax_report.py        # TaxReport
│   │   │   ├── advance_tax.py       # AdvanceTax
│   │   │   ├── gst_credit.py        # GSTCredit
│   │   │   ├── deduction_80.py      # Deduction80
│   │   │   ├── match.py             # Match
│   │   │   └── notification.py      # Notification
│   │   ├── routes/
│   │   │   ├── __init__.py          # api_router aggregates all routers
│   │   │   ├── auth.py              # register/login/refresh/me + Google OAuth
│   │   │   ├── users.py             # /users/me placeholders (stub)
│   │   │   ├── transactions.py      # CRUD transactions
│   │   │   ├── receipts.py          # list/get/delete receipts
│   │   │   ├── matches.py           # auto-match receipts↔txns
│   │   │   ├── tds.py               # TDS CRUD + summary + import stub
│   │   │   ├── deductions.py        # 80C/80D summary
│   │   │   ├── tax.py               # optimize + audit-score + health-score
│   │   │   ├── gst.py               # GST ITC summary
│   │   │   ├── advance_tax.py       # advance tax schedule + due-soon
│   │   │   ├── upload.py            # bank-statement + receipt uploads
│   │   │   ├── report.py            # PDF report generation
│   │   │   ├── notifications.py     # statutory + data-driven notifications
│   │   │   └── ai_chat.py           # OpenRouter LLM chat
│   │   ├── services/
│   │   │   ├── parser.py            # bank CSV parsing + categorization
│   │   │   ├── ocr.py               # receipt OCR via OpenRouter Vision
│   │   │   ├── pdf_export.py        # ReportLab PDF builder
│   │   │   └── google_oauth.py      # Google OAuth helpers
│   │   └── utils/
│   │       ├── auth.py              # JWT dependency injection
│   │       ├── db.py                # async engine/session
│   │       ├── security.py          # bcrypt + JWT create/decode
│   │       ├── settings.py          # pydantic-settings from .env
│   │       └── tax_calc.py          # calculate_tax() (canonical copy)
│   ├── models/__init__.py           # empty legacy dirs (unused)
│   ├── routes/__init__.py
│   ├── services/__init__.py
│   └── utils/__init__.py
│
└── frontend/
    ├── Dockerfile                   # node:20-alpine; vite dev server
    ├── index.html
    ├── package.json / package-lock.json
    ├── postcss.config.js
    ├── tailwind.config.js
    ├── vite.config.js               # proxy /api → backend
    └── src/
        ├── main.jsx                 # React entry
        ├── App.jsx                  # routes (11 routes)
        ├── index.css
        ├── components/
        │   ├── NavBar.jsx
        │   ├── ScreenShell.jsx
        │   ├── ProtectedRoute.jsx
        │   ├── HealthGauge.jsx
        │   └── Spinner.jsx
        ├── pages/
        │   ├── Login.jsx
        │   ├── Register.jsx
        │   ├── Landing.jsx          # present but NOT routed in App.jsx
        │   ├── Onboarding.jsx       # present but NOT routed
        │   ├── Dashboard.jsx
        │   ├── Upload.jsx
        │   ├── TaxOptimizer.jsx
        │   ├── AuditRisk.jsx
        │   ├── TDSTracker.jsx
        │   ├── GSTTracker.jsx
        │   ├── Deductions.jsx
        │   ├── 80CTracker.jsx       # present but NOT routed
        │   ├── AdvanceTax.jsx
        │   ├── Notifications.jsx
        │   ├── ReportExport.jsx     # present but NOT routed
        │   └── AIChat.jsx
        └── services/api.js          # axios client, all API calls
```

---

## 3. Tech Stack & Dependencies

### Backend (`requirements.txt`)
| Package | Version | Use |
|---|---|---|
| fastapi | >=0.110.0 | HTTP framework |
| uvicorn[standard] | >=0.27.1 | ASGI server |
| python-dotenv | >=1.0.1 | env loading |
| SQLAlchemy | >=2.0.29 | async ORM |
| asyncpg | >=0.29.0 | Postgres async driver |
| alembic | >=1.13.1 | migrations |
| python-jose[cryptography] | >=3.3.0 | JWT |
| passlib[bcrypt] | >=1.7.4 | password hashing |
| bcrypt | ==4.0.1 | pinned (passlib compat) |
| httpx | >=0.27.0 | async HTTP (OpenRouter, Google) |
| pydantic | >=2.6.4 | validation |
| pydantic-settings | >=2.2.1 | settings |
| python-multipart | >=0.0.9 | file uploads |
| email-validator | >=2.1.0 | EmailStr |
| pandas | >=2.2.0 | CSV parsing |
| reportlab | >=4.0.0 | PDF generation |

### Frontend (`frontend/package.json`)
- **Runtime:** react 18.3.1, react-dom 18.3.1, react-router-dom 6.26.2, axios 1.7.9
- **Dev:** vite 5.4.2, @vitejs/plugin-react 4.3.1, tailwindcss 3.4.10, postcss, autoprefixer, eslint 9.9.1
- **Module type:** ESM (`"type": "module"`)

### Infra
- PostgreSQL 16-alpine
- Python 3.12-slim (backend image)
- Node 20-alpine (frontend image)

---

## 4. Configuration & Environment

All config via `.env` (template `.env.example`). Loaded by `pydantic-settings` (`utils/settings.py`, `extra="ignore"`).

| Variable | Default / Example | Used by |
|---|---|---|
| `DATABASE_URL` | `postgresql+asyncpg://taxflow:taxflow_password@db:5432/taxflow` | `utils/db.py` (also reads `os.getenv` directly) |
| `JWT_SECRET` | **required** (no default) | `security.py` |
| `JWT_ALGORITHM` | `HS256` | `security.py` |
| `JWT_ACCESS_TOKEN_EXPIRES_MINUTES` | `60` (but code hardcodes 15 min — see note) | settings only |
| `CORS_ORIGINS` | `http://localhost:5173` (comma-sep) | `main.py` |
| `GOOGLE_OAUTH_CLIENT_ID` | placeholder | `google_oauth.py` |
| `GOOGLE_OAUTH_CLIENT_SECRET` | placeholder | `google_oauth.py` |
| `GOOGLE_OAUTH_REDIRECT_URI` | `http://localhost:8000/api/auth/google/callback` | `google_oauth.py` |
| `OPENROUTER_API_KEY` | `sk-or-...` | `ocr.py`, `ai_chat.py` (read via `os.environ`) |
| `APP_NAME` | `TaxFlow AI` | settings/health |
| `DEFAULT_CURRENCY` | `INR` | settings/health |
| `VITE_API_BASE_URL` | `http://localhost:8000` (Docker: `http://backend:8000`) | vite proxy target |
| `POSTGRES_DB/USER/PASSWORD/PORT` | taxflow/taxflow/taxflow_password/5432 | docker-compose db |

**Note:** `settings.jwt_access_token_expires_minutes` (60) is **not actually used** — `security.create_access_token` hardcodes **15 minutes**, refresh hardcodes **7 days**.

---

## 5. Running the Project

**Docker (recommended):**
```bash
cp .env.example .env      # then edit secrets
docker compose up --build
```
- Backend: http://localhost:8000 — health at `/health`
- Frontend: http://localhost:5173
- DB: localhost:5432 (postgres 16)

**Backend container command:** `alembic upgrade head && uvicorn app.main:app --host 0.0.0.0 --port 8000`

**Frontend container command:** `npm run dev -- --host 0.0.0.0 --port 5173`

**Root npm scripts** (`package.json`): `dev`, `build`, `preview`, `lint` all proxy into `frontend/`.

**Important:** `db.py` does **NOT** auto-create tables on startup (`create_all` exists but is unused). Schema comes **only** from Alembic. So `alembic upgrade head` must run — and the migration is out of sync with models (see §7).

---

## 6. Database Models

All models use `Base = DeclarativeBase`, UUID primary keys (`uuid.uuid4`), `Numeric` for money, timezone-aware `created_at` via `func.now()`. **No foreign keys or relationships are defined** — all linkage is via `user_id` columns queried manually.

### User (`users`)
| Column | Type | Notes |
|---|---|---|
| id | UUID PK | |
| email | String(320) | unique, indexed, not null |
| full_name | String(200) | nullable — exposed as `name` in API |
| phone | String(20) | nullable |
| hashed_password | String(255) | nullable (null for OAuth users) |
| is_active | Boolean | default True |
| user_type | String(20) | `freelancer` \| `director` \| `salaried` |
| itr_form | String(30) | e.g. ITR-1, ITR-3, "ITR-3 or ITR-4" |
| google_sub | String(255) | unique, nullable |
| created_at / updated_at | DateTime(tz) | server defaults |

### Transaction (`transactions`)
| Column | Type | Notes |
|---|---|---|
| id | UUID PK | |
| user_id | UUID | indexed, not null |
| txn_date | Date | indexed |
| description | String(500) | the narration |
| amount_inr | Numeric(12,2) | signed (+ income / − expense) |
| direction | String(10) | `in` \| `out` |
| category | String(100) | nullable |
| deductible | Boolean | default False |
| section | String(30) | e.g. `37(1)`, `80C`, `80D` |
| financial_year | String(9) | indexed, e.g. `FY2025-26` |
| merchant | String(200) | nullable |
| created_at | DateTime(tz) | |

### Receipt (`receipts`)
id, user_id(idx), financial_year(String 20), merchant, amount(Numeric 12,2), date(Date), gstin(String 20), gst_amount(Numeric 12,2), category, section_80c(Bool), section_80d(Bool), created_at.

### TDSEntry (`tds_entries`)
id, user_id(idx), deductor_name, tan(String 20), section(String 20, e.g. 194J), quarter(String 2, Q1-Q4), financial_year(idx), credited_date(Date), **amount_credited_inr (Numeric 12,2, not null)**, **tds_amount_inr (Numeric 12,2, not null)**, created_at.

### TaxReport (`tax_reports`)
id, user_id(idx), financial_year(not null), regime(old\|new), taxable_income_inr, tax_liability_inr, tds_credit_inr, advance_tax_paid_inr, refund_or_payable_inr (all Numeric 14,2 default 0), generated_at, report_url(String 1000). **Note: model is never actually written to by any route.**

### AdvanceTax (`advance_tax`)
id, user_id(idx), financial_year(idx, not null), instalment_label(String 30), due_date, paid_date, amount_inr(Numeric 14,2 default 0), challan_ref(String 80), created_at. **Note: model never written — schedule route computes on the fly.**

### GSTCredit (`gst_credits`)
id, user_id(idx), invoice_date(idx), vendor_gstin, invoice_number, taxable_value_inr, gst_amount_inr (Numeric 14,2), itc_eligible(String 10, yes\|no), created_at. **Note: model never written — GST route reads from Receipt instead.**

### Deduction80 (`deductions_80`)
id, user_id(idx), section(String 20), instrument(String 200 — PPF/ELSS/Mediclaim), paid_date(idx), amount_inr(Numeric 12,2), proof_url(String 1000), created_at. **Note: model never written — deductions route reads Transactions + Receipts.**

### Match (`matches`)
id, user_id(idx), transaction_id(idx), receipt_id(idx), match_score(Numeric 5,4), status(String 30 default "suggested"), created_at. **Note: model never written — matching is computed live, `/confirm` is a no-op.**

### Notification (`notifications`)
id, user_id(idx), title(String 200), body(String 2000), severity(String 20, info\|warn\|critical), is_read(Bool), created_at. **Note: model never written — notifications route generates them dynamically.**

---

## 7. Alembic Migration & SCHEMA DRIFT

⚠️ **CRITICAL: `0001_initial.py` does NOT match the ORM models for 5 tables.** Since the runtime DB schema comes from Alembic (not `create_all`), the ORM definitions for these tables are effectively *dead*/aspirational. The app works **only because no route ever inserts into these tables** — they read from `transactions`/`receipts` instead.

Tables that MATCH the models (these are the live, working tables): **users, transactions, receipts, tds_entries** (tds amounts are `nullable=True` in migration vs `not null` in model — minor, harmless).

Tables that DRIFT (migration columns ≠ model columns):
| Table | Migration has | Model expects | Impact |
|---|---|---|---|
| `deductions_80` | `description`, `financial_year` | `instrument`, `paid_date`, `proof_url` | Inserting via `Deduction80` ORM would fail. Not used → no runtime error. |
| `gst_credits` | `receipt_id`, `itc_amount`, `gst_rate`, `period`, `claimed` | `invoice_date`, `vendor_gstin`, `invoice_number`, `taxable_value_inr`, `gst_amount_inr`, `itc_eligible` | ORM insert would fail. Not used. |
| `matches` | `status` only (no `match_score`) | `match_score` (not null) | ORM insert would fail. Not used. |
| `notifications` | `message`, `category` | `body`, `severity`, `is_read` | ORM insert would fail. Not used. |
| `tax_reports` | `total_income`, `total_deductions`, `taxable_income`, `tax_liability`, `recommendation`, `report_json` | `regime`, `taxable_income_inr`, `tax_liability_inr`, `tds_credit_inr`, `advance_tax_paid_inr`, `refund_or_payable_inr`, `report_url` | ORM insert would fail. Not used. |

**If you ever start persisting these models, fix the migration first (or add a new migration to reconcile).**

---

## 8. Backend Utilities

### `utils/settings.py`
Pydantic `Settings` (env_file=.env, extra ignored). `jwt_secret` is the only required field. Singleton `settings`.

### `utils/security.py`
- `pwd_context` = bcrypt
- `hash_password`, `verify_password`
- `create_access_token(subject)` → JWT, **15 min**, `type=access`
- `create_refresh_token(subject)` → JWT, **7 days**, `type=refresh`
- `decode_token(token)` → dict (raises on invalid)
- Payload: `{sub, type, iat, exp}`

### `utils/auth.py`
- `oauth2_scheme` = `OAuth2PasswordBearer(tokenUrl="/api/auth/login")`
- `get_current_user_id(token)` → validates `type==access`, returns `sub` (string UUID)
- `get_current_user(...)` → loads `User` from DB by id (401 if missing)
- `get_authed_db` → placeholder passthrough (reserved for future row-level auth)

### `utils/db.py`
- Reads `DATABASE_URL` (env first, then settings). Raises `RuntimeError` if unset.
- `async_engine` with `pool_pre_ping=True`
- `AsyncSessionLocal` (`expire_on_commit=False`)
- `get_db()` dependency (yield/close)
- `create_all()` exists but is **never called** (schema = Alembic only)

### `utils/tax_calc.py` — canonical `calculate_tax(income)`
FY 2025-26 New Regime + 4% cess. **Section 87A: income ≤ ₹12,00,000 → tax = 0.**
Slabs: 0–4L: 0% · 4–8L: 5% · 8–12L: 10% · 12–16L: 15% · 16–20L: 20% · 20–24L: 25% · >24L: 30%. Then ×1.04 cess.
**Duplicate copy exists in `routes/tax.py`** (`report.py` imports from there; `ai_chat.py`/`advance_tax.py` import from `utils/tax_calc.py`).

---

## 9. Backend Services

### `services/parser.py` — `parse_bank_csv(file_bytes, user_id, financial_year)`
1. Reads CSV with pandas (`thousands=","`), falls back to tab-separated.
2. Drops empty rows, strips column whitespace.
3. **`_detect_schema(df)`** auto-detects bank by column names:
   - **HDFC**: Date / Narration / Withdrawal Amt. / Deposit Amt.
   - **SBI**: Txn Date / Description / Debit / Credit
   - **ICICI**: Transaction Date / Transaction Remarks / Amount (INR) / Type (Dr/Cr)
   - **AXIS**: (Tran Date / PARTICULARS / DR / CR) or (Transaction Date / Transaction Details / Debit Amount / Credit Amount)
   - **KOTAK**: (Dt / Narration / Debit / Credit) or (Transaction Date / Description / Debit Amount / Credit Amount)
   - **YES**: Transaction Date / Transaction Details / Withdrawals / Deposits
   - **INDUSIND**: Value Date / Description / Narration / Debit / Credit
   - **GENERIC** fallback: fuzzy column-name matching (date/narr/amount)
4. Debit/credit banks → split columns; ICICI → Dr/Cr type; generic → single signed amount.
5. **`categorize_narration(narration)`** → `(category, deductible, section)` via keyword match:
   - Meals (Zomato/Swiggy…) → deductible, 37(1)
   - Internet (Airtel/Jio…) → 37(1)
   - LIC → 80C; Health insurance (Star Health/Niva Bupa…) → 80D
   - Travel (IRCTC/Ola/Uber…) → 37(1); Software/SaaS → 37(1)
   - Office supplies → 37(1); Investments (PPF/ELSS/NPS…) → 80C
   - Rent → 37(1); Professional fees → 37(1)
   - Shopping/Entertainment/Salary/ATM/EMI → NOT deductible
   - default → `("Uncategorized", False, None)`
6. Bulk inserts `Transaction` rows. Returns `{total, credits, debits, job_id, bank_detected}`.
7. Runs as a **BackgroundTask** (fire-and-forget) — uses its own `AsyncSessionLocal`.

### `services/ocr.py` — `process_receipt_image(image_bytes, user_id, financial_year)`
- Base64-encodes image, POSTs to OpenRouter `qwen/qwen2.5-vl-72b-instruct`.
- Prompt forces JSON: `merchant_name, amount, date(YYYY-MM-DD), gstin, gst_amount, expense_category, is_80c, is_80d`.
- **`_parse_json_safe`** strips markdown fences, regex-extracts `{...}`.
- On ANY exception → silently falls back to `_default_data()` (receipt still saved as "Unknown"/Uncategorized). 45s timeout.
- Inserts `Receipt`. Runs as BackgroundTask.

### `services/pdf_export.py` — `generate_tax_report_pdf(user, transactions, tax_data, audit_data, tds_data, health_data)`
ReportLab A4 PDF, returns `io.BytesIO`. Sections: 1) Income Summary, 2) ITR-3 vs ITR-4 table, 3) Audit Risk (score/zone/flags), 4) Health Score, 5) Transaction Summary (first **20** txns only). Uses "Rs" prefix (not ₹ glyph).

### `services/google_oauth.py`
- `build_google_auth_url()` — constructs consent URL (scopes: `openid email profile`, `access_type=offline`, `prompt=select_account`)
- `exchange_code_for_tokens(code)` — POST to Google token endpoint
- `get_google_user_info(access_token)` — GET userinfo
- `get_google_oauth_config()` — reads settings

---

## 10. API Endpoints

All under `/api`. Auth = JWT Bearer access token unless noted. `get_current_user` loads the User row; `get_current_user_id` just returns the UUID string.

### Auth (`/api/auth`) — `routes/auth.py`
| Method | Path | Auth | Body / Notes |
|---|---|---|---|
| POST | `/register` | no | `{name, email, password, user_type}` → returns access+refresh+user. Maps user_type→itr_form: director→ITR-3, freelancer→"ITR-3 or ITR-4", else ITR-1. 409 if email exists. |
| POST | `/login` | no | `{email, password}` → tokens+user. 401 on bad creds. |
| POST | `/refresh` | no | `{refresh_token}` → new access token. Validates `type==refresh`. |
| GET | `/me` | yes | returns user dict |
| GET | `/google/start` | no | returns `{auth_url, redirect_uri}`. 503 if OAuth unconfigured. |
| POST | `/google/callback?code=` | no | exchanges code, upserts user (by google_sub then email), returns tokens + `is_new_user`. |

### Users (`/api/users`) — `routes/users.py`
`GET /me`, `PUT /me` — **both stubs** ("Profile placeholder"). The real profile is `/auth/me`.

### Transactions (`/api/transactions`) — `routes/transactions.py`
| Method | Path | Notes |
|---|---|---|
| POST | `` | Create. Body `{date, narration, amount, direction, category?, deductible?, section?, financial_year=FY2025-26, merchant?}`. 400 if direction∉{in,out}. category defaults "Uncategorized". |
| GET | `` | List. Query: `financial_year?`, `direction?`, `limit=200 (≤500)`, `offset=0`. Ordered by date desc. |
| DELETE | `/{txn_id}` | 204. 404 if not owned. |

### Receipts (`/api/receipts`) — `routes/receipts.py`
| GET `` | list (filters: financial_year?, limit, offset) | GET `/{id}` single | DELETE `/{id}` |

### Upload (`/api/upload`) — `routes/upload.py`
| POST | `/bank-statement?financial_year=` | multipart `file`. Returns `{message, job_id, filename, financial_year, tip}`. Parsing happens in **background** — refresh later. |
| POST | `/receipt?financial_year=` | multipart `file`. OCR in background. |

### Tax (`/api/tax`) — `routes/tax.py`
| GET | `/optimize` | Computes income/expenses/80C(≤150k)/80D(≤25k) from transactions. **ITR-4** = tax on 50% of income (presumptive). **ITR-3** = tax on (income − expenses − 80C − 80D). Recommends lower-tax form, returns `savings`. |
| POST | `/report/generate` | **stub** ("placeholder") — NOT the real PDF (that's `/api/report/generate`). |
| GET | `/audit-score` | Rule-based 0–100 risk score. Signals: large inflows >₹50k (+25), deductions >60% income (+20), >2 high-value deductions >₹5k (+20), round numbers ÷50k (+15), large debits >₹2L (+10), single source >80% income (+10). Zone: ≤40 green, ≤70 orange, else red. Returns flagged_items + fixes. |
| GET | `/health-score` | 0–100 data-quality score from 5 components: deduction_coverage (30), audit_risk_inverted (25), 80c_utilization (20), advance_tax_compliance/TDS present (15), gst_itc (flat 5). Returns lowest-component tip. Zone: ≥70 green, ≥40 orange, else red. |

### TDS (`/api/tds`) — `routes/tds.py`
| POST | `/entry` | Body `{deductor_name, deductor_tan, amount, section∈{194J,194C,192}, quarter∈{Q1..Q4}, financial_year}`. Stores amount in `tds_amount_inr`; `amount_credited_inr=0`. |
| GET | `/summary` | Totals + breakdowns by_section / by_quarter / by_deductor + all entries. |
| GET | `` | list entries (date desc) |
| DELETE | `/{entry_id}` | 204 |
| POST | `/import` | **stub** — describes Form 26AS CSV format, does nothing. |

### Deductions (`/api/deductions`) — `routes/deductions.py`
| GET | `/summary?financial_year=` | Aggregates deductible transactions + receipt 80C/80D flags. 80C limit ₹150k, 80D ₹25k (senior ₹50k constant defined but unused). Returns per-section raw/effective/limit/remaining/utilization% + tips. |
| GET | `/80` | legacy list of 80C/80D transactions. |

### GST (`/api/gst`) — `routes/gst.py`
| GET | `/itc-summary` | Reads **Receipts** (not GSTCredit table). Sums gst_amount, infers rate bucket (5/12/18/28%) from gst÷base. Returns total_itc + by_rate + alert. |

### Advance Tax (`/api/advance-tax`) — `routes/advance_tax.py`
| GET | `/schedule?financial_year=` | Computes net tax payable (liability − TDS), splits into 4 instalments (15/45/75/100% cumulative, due 15-Jun/15-Sep/15-Dec/15-Mar). Flags overdue/due_soon (≤30d). `advance_tax_required` if net > ₹10,000. |
| GET | `/due-soon` | Instalments due within 45 days or overdue. |

### Matches (`/api/matches`) — `routes/matches.py`
| GET | `/auto` | Matches receipts→`out` transactions by amount within **2%** and date within **±3 days**. Greedy, one txn per receipt. Returns matched_pairs + unmatched + confidence (high if score<1). |
| POST | `/{match_id}/confirm` | **no-op** — returns success message, does NOT persist. |

### Report (`/api/report`) — `routes/report.py`
| GET | `/generate` | Builds all tax/audit/health data inline, calls `generate_tax_report_pdf`, returns **StreamingResponse** PDF (`taxflow_report_{user_id}.pdf`). Imports `calculate_tax` from `routes/tax.py`. |

### Notifications (`/api/notifications`) — `routes/notifications.py`
| GET | `` | Generates notifications dynamically (NOT from DB table). Combines: statutory deadlines (advance tax Q1-Q4, GSTR-1, ITR deadline 31-Jul-2026, Form 16, audit) within 30 days + data-driven alerts (80C under ₹100k, no TDS records, unclaimed GST ITC, no transactions). Sorted by status then priority. |

### AI Chat (`/api/ai`) — `routes/ai_chat.py`
| POST | `/chat` | Body `{message, history[], model?}`. Builds financial-context system prompt from user's txns/TDS/receipts (income, deductions, taxable income, liability, TDS, GST ITC). Calls OpenRouter `meta-llama/llama-3.3-70b-instruct` (temp 0.3, max_tokens 1024, last 10 history msgs). 503 if no API key; 504 timeout; 502 errors. Returns `{reply, model, tokens_used}`. |

---

## 11. Frontend Structure

- **Entry:** `main.jsx` → `App.jsx`. Router with 11 routes; everything except `/` (Login) and `/register` is wrapped in `ProtectedRoute`.
- **Routes:** `/`=Login, `/register`, `/dashboard`, `/upload`, `/tax`, `/audit`, `/tds`, `/gst`, `/deductions`, `/advance-tax`, `/notifications`, `/chat`. Unknown → redirect to `/`.
- **Unrouted pages (dead/unused):** `Landing.jsx`, `Onboarding.jsx`, `80CTracker.jsx`, `ReportExport.jsx` exist but aren't wired into `App.jsx`.
- **API client (`services/api.js`):** axios instance, `baseURL=""` (relies on Vite proxy). Token stored in `localStorage["taxflow_token"]`, injected via request interceptor as `Bearer`. Exposes: login, register, getTransactions, createTransaction, deleteTransaction, getReceipts, deleteReceipt, uploadBankStatement, uploadReceipt, getTaxOptimize, getAuditScore, getHealthScore, addTDSEntry, getTDSEntries (uses `/summary`), deleteTDSEntry, getGSTSummary, getDeductionsSummary, getAdvanceTaxSchedule, getMatches, getNotifications, sendAIChat, downloadReport (uses `fetch` + blob).
- **Vite proxy:** `/api` → `VITE_API_BASE_URL` or `http://localhost:8000`.
- **Token key mismatch note:** api.js uses `taxflow_token`; verify all pages use the same key.

---

## 12. Key Business Rules & Constants

| Rule | Value | Where |
|---|---|---|
| Tax regime | FY 2025-26 New Regime | `tax_calc.py`, `routes/tax.py` |
| Section 87A rebate | income ≤ ₹12,00,000 → tax 0 | `calculate_tax` |
| Cess | 4% (×1.04) | `calculate_tax` |
| 80C limit | ₹1,50,000 | tax/deductions/advance_tax/ai_chat |
| 80D limit | ₹25,000 (senior ₹50,000 constant unused) | deductions.py |
| Presumptive (ITR-4) | 50% of income taxable | tax/report |
| Advance tax threshold | net payable > ₹10,000 | advance_tax.py |
| Advance tax instalments | 15% / 45% / 75% / 100% cumulative | advance_tax.py, notifications.py |
| Advance tax due dates | 15-Jun, 15-Sep, 15-Dec-2025, 15-Mar-2026 | advance_tax.py |
| ITR filing deadline | 31-Jul-2026 | notifications.py |
| Receipt match window | ±3 days, amount within 2% | matches.py |
| Access token TTL | 15 min | security.py |
| Refresh token TTL | 7 days | security.py |
| Default FY string | `FY2025-26` | multiple |
| Transaction list cap | 200 default, 500 max | transactions/receipts |
| PDF transaction rows | first 20 only | pdf_export.py |
| AI model | meta-llama/llama-3.3-70b-instruct | ai_chat.py |
| OCR model | qwen/qwen2.5-vl-72b-instruct | ocr.py |

**Inconsistency:** `/api/tax/optimize` computes `total_expenses` excluding 80C/80D sections; but `ai_chat` and `advance_tax` compute expenses as all `deductible` out-txns (may double-count 80C/80D txns that are also marked deductible). Cross-check if reconciling numbers.

---

## 13. Known Issues, Bugs & TODOs

**Schema / data layer**
1. ⚠️ **Alembic migration drift** for `deductions_80`, `gst_credits`, `matches`, `notifications`, `tax_reports` (see §7). Models for these tables are unused; fix migration before persisting them.
2. **5 models are never written** (Deduction80, GSTCredit, Match, Notification, TaxReport) — features compute live from transactions/receipts.
3. **Duplicate model file** `models/users.py` alongside `user.py`.
4. **Empty legacy dirs** `backend/models|routes|services|utils/` (only `__init__.py`).
5. No foreign keys / relationships — referential integrity not enforced.

**Stubs / unfinished**
6. `/api/tds/import` (Form 26AS) — stub.
7. `/api/matches/{id}/confirm` — no-op, not persisted.
8. `/api/users/me` (GET/PUT) — placeholders.
9. `/api/tax/report/generate` (POST) — placeholder; real PDF is `/api/report/generate`.
10. No transaction/receipt **edit** endpoint (only create/delete).

**Frontend**
11. Unrouted dead pages: Landing, Onboarding, 80CTracker, ReportExport.
12. No pagination UI (limit/offset supported by API, frontend hardcodes 200).

**Logic / consistency**
13. Duplicate `calculate_tax` in `routes/tax.py` and `utils/tax_calc.py` — keep in sync.
14. Expense computation differs across optimize vs ai_chat vs advance_tax (see §12 note).
15. `jwt_access_token_expires_minutes` setting unused (code hardcodes 15 min).
16. Services swallow all exceptions (OCR, parser) → silent failures, hard to debug.
17. PDF uses "Rs" not ₹ (font limitation).

**Security / production-readiness**
18. JWT secret + DB password in plaintext `.env` (committed example has weak placeholder).
19. No rate limiting, no refresh-token rotation/revocation.
20. No automated test suite (only manual integration scripts).
21. CORS allows credentials; origins from env (fine, but `["*"]` fallback if unset).

---

## 14. Tests & Fixtures

- **`test_full_system.py`** — end-to-end script: health, register/login/me, bank upload + parse, receipt OCR, list txns, TDS summary, tax optimize, report gen, AI chat.
- **`test_upload.py`** — upload demo.
- **`create_test_files.py`** — generates `test_bank.csv` + `test_receipt.jpg`.
- **Fixtures:** `test_bank.csv`, `test_receipt.jpg`.
- **Artifacts:** `fetch_results.json`, `tc_results.txt`, `test_results.txt`, `.docker_logs.txt`.
- ❌ No pytest/unit tests, no CI config.

---

*End of reference. Keep this file updated as the project changes. See `PROJECT_SUMMARY.md` for the short version.*
