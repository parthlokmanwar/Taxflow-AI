# TaxFlow AI — Session Summary
**Date:** 24 June 2026  
**GitHub:** https://github.com/parthlokmanwar/Taxflow-AI  
**Owner:** parthlokmanwar (parthlokmanwar@gmail.com)  
**Project dir:** `C:\Users\POSIVIEW\Downloads\Taxflow-AI-main\Taxflow-AI-main`

---

## What This Project Is

**TaxFlow AI** is a full-stack AI-powered tax optimization platform for Indian taxpayers (freelancers, directors, salaried professionals). It ingests bank statement CSVs and receipt images, auto-categorizes transactions, computes FY 2025-26 New Regime income tax (with Section 87A rebate), recommends ITR-3 vs ITR-4, tracks TDS/GST/advance tax, and provides an AI tax advisor chatbot.

**Stack:** FastAPI + asyncpg + PostgreSQL 16 (backend) · React 18 + Vite 5 + Tailwind CSS 3.4 (frontend) · Docker Compose · OpenRouter API (Qwen VL 72B for OCR, LLaMA 3.3 70B for chat)

---

## Session 1 (Earlier — Context Compacted Before This Session)

The first session did a full project analysis and implemented all 21 identified issues:

### Backend Fixes
1. `utils/security.py` — JWT expiry now reads from `settings.jwt_access_token_expires_minutes`; added unique `jti` (JWT ID) to every token payload
2. `models/revoked_token.py` — NEW model: `RevokedToken(id, jti, expires_at, revoked_at)` for logout revocation
3. `models/__init__.py` — Added RevokedToken import
4. `utils/auth.py` — Now async; checks `jti` against `revoked_tokens` table on every request
5. `routes/auth.py` — Added `POST /api/auth/logout` endpoint: decodes token, saves jti to revoked_tokens, returns `{ok, message}`
6. `routes/tax.py` — Removed duplicate `calculate_tax` function; now imports from `utils/tax_calc` (single source of truth)
7. `routes/report.py` — Fixed import: was `from routes.tax import calculate_tax`, now `from utils.tax_calc import calculate_tax`
8. `routes/ai_chat.py` — Fixed expense double-count: 80C/80D transactions now excluded from business expenses sum
9. `routes/advance_tax.py` — Same double-count fix applied
10. `routes/transactions.py` — Added `TransactionUpdate` Pydantic model (all fields Optional) + `PATCH /{id}` endpoint + `BulkDeleteIn` + `DELETE /bulk` endpoint
11. `routes/tds.py` — Implemented real Form 26AS CSV import (was a stub); uses pandas with flexible column detection
12. `routes/matches.py` — Fixed `POST /confirm` to actually persist to DB (was a no-op); accepts `{transaction_id, receipt_id}`, verifies ownership, computes score, writes to matches table
13. `routes/users.py` — Fully rewritten: `GET /api/users/me` returns full profile; `PUT /api/users/me` with `ProfileUpdate(name, phone, user_type)` recalculates itr_form
14. `services/ocr.py` — Structured error handling: `httpx.TimeoutException` / `HTTPStatusError` / generic Exception all return informative `ocr_warning` in response
15. `services/parser.py` — Added logging and better error messages
16. `requirements.txt` — Added `slowapi>=0.1.9`, `pytest>=8.0.0`, `pytest-asyncio>=0.23.0`, `httpx>=0.27.0`
17. `main.py` — Added rate limiting: `slowapi` 120 req/min globally via `SlowAPIMiddleware`

---

## Session 2 (This Session — Continuation After Context Compaction)

### Backend — Alembic Migrations Created

**`backend/alembic/versions/0002_reconcile.py`**  
Fixes the 5 tables where `0001_initial.py` migration didn't match ORM models (schema drift):
- `deductions_80`: renamed `description→instrument`, added `paid_date`, `proof_url`
- `gst_credits`: dropped old columns (receipt_id, itc_amount, gst_rate, period, claimed); added model columns (invoice_date, vendor_gstin, invoice_number, taxable_value_inr, gst_amount_inr, itc_eligible)
- `matches`: added `match_score Numeric(5,4)` column + indexes
- `notifications`: renamed `message→body`, added `severity`
- `tax_reports`: dropped old columns; added (regime, taxable_income_inr, tax_liability_inr, tds_credit_inr, advance_tax_paid_inr, refund_or_payable_inr, report_url); renamed `created_at→generated_at`

**`backend/alembic/versions/0003_revoked_tokens.py`**  
Creates the `revoked_tokens` table: `(id UUID PK, jti String(36) unique+indexed, expires_at DateTime(tz), revoked_at DateTime(tz) server_default=now())`

Migration chain: `0001_initial → 0002_reconcile → 0003_revoked_tokens`

---

### Backend — Pytest Test Suite Created

**`backend/tests/__init__.py`** — empty init

**`backend/tests/test_tax_calc.py`** — 9 unit tests (no DB):
- `test_rebate_zero_income`, `test_rebate_at_12_lakh`, `test_rebate_just_below_12_lakh`
- `test_above_12_lakh_gets_taxed`
- `test_slab_15_pct_range` (₹13L income → ₹15,600 expected)
- `test_slab_20_pct_range` (₹17L income → ₹83,200 expected)
- `test_highest_slab_30_pct`, `test_negative_income_treated_as_zero`, `test_very_high_income`

**`backend/tests/test_parser.py`** — tests for `categorize_narration`, `_to_float`, `_detect_schema`:
- Zomato→Meals/37(1), LIC→80C, Star Health→80D, PPF→80C, Netflix→not deductible
- `_to_float` with commas, ₹ prefix, None, NaN, invalid string
- `_detect_schema` detects HDFC / SBI / ICICI / AXIS / GENERIC

**`backend/tests/test_security.py`** — JWT + password tests:
- bcrypt hash/verify, wrong password fails
- access token type=='access', refresh token type=='refresh'
- tokens have unique jti, invalid token raises JWTError
- expiry matches settings value (±5s tolerance)

**`backend/pytest.ini`**:
```ini
[pytest]
testpaths = tests
asyncio_mode = auto
```

Run tests: `cd backend && pytest tests/ -v`

---

### Backend — PDF Export Improved

**`backend/app/services/pdf_export.py`** — rewritten with:
- Unicode ₹ font detection: tries DejaVuSans, NotoSans, Arial Unicode at common Linux/Mac paths; falls back to "INR " prefix if not found
- Added TDS Already Deducted row to income summary table
- Added savings column to ITR comparison table
- FY shown in report header (from `tax_data.get("financial_year", "FY 2025-26")`)
- Shared `_TABLE_HEADER` style constant (DRY)
- Colored zone text in audit risk section

---

### Frontend — All Changes

**`frontend/src/App.jsx`** — Complete rewrite. All 15 routes wired:
- Public: `/` (Landing), `/login`, `/register`
- Protected (wrapped in `<ProtectedRoute>`): `/onboarding`, `/dashboard`, `/upload`, `/tax`, `/audit`, `/tds`, `/gst`, `/deductions`, `/advance-tax`, `/notifications`, `/report`, `/chat`
- Fallback: `*` → `<Navigate to="/" replace />`

**`frontend/src/components/NavBar.jsx`** — Rewritten:
- All 11 pages linked (Dashboard, Upload, Tax Optimizer, Audit Risk, TDS, GST ITC, Deductions, Advance Tax, Alerts, Report, AI Chat)
- Logout: calls `logout()` from api.js (hits `POST /api/auth/logout`) THEN clears localStorage THEN redirects `/login`
- Active page highlighted in blue; AI Chat link always blue

**`frontend/src/components/ScreenShell.jsx`** — Now accepts optional `title` and `subtitle` props; renders them as `<h1>` + `<p>` above children

**`frontend/src/pages/Dashboard.jsx`** — Rewritten:
- FY selector dropdown: `["FY2025-26", "FY2024-25", "FY2023-24", "FY2022-23"]`
- Re-fetches on FY change, resets to page 0
- Client-side pagination: `PAGE_SIZE = 20`, Previous/Next + page number buttons
- KPI cards computed from fetched data (totalIncome, deductibleExpenses, count)
- Delete per row with loading state
- Empty state message with link to `/upload`

**`frontend/src/pages/Landing.jsx`** — Dark gradient hero (slate-900→slate-800):
- "Get started free" → `/register`, "Sign in" → `/login`
- Feature grid: 8 Banks, Auto OCR, ITR-3 vs 4, AI Chat

**`frontend/src/pages/ReportExport.jsx`** — Proper implementation:
- Lists what's in the report (5 bullet points)
- Download button → `api.downloadReport()`
- Loading / success / error states
- "Coming Soon" section (JSON export, ITR schedule, 80C proof pack)

**`frontend/src/services/api.js`** — Added functions:
```js
logout()                           // POST /api/auth/logout → clears token
getProfile()                       // GET /api/users/me
updateProfile(payload)             // PUT /api/users/me
editTransaction(id, payload)       // PATCH /api/transactions/:id
bulkDeleteTransactions(ids)        // DELETE /api/transactions/bulk {ids:[...]}
```

---

### Documentation — TaxFlow AI Bible

**`TaxFlow_AI_Bible.docx`** — 22-section Word document (69KB), generated by `generate_doc.py` using `python-docx`.

Sections:
1. Project Vision & Overview
2. Target Users & Market (3 personas, Indian market context)
3. System Architecture (3-tier, upload/OCR/chat flows)
4. Technology Stack (full tables with versions and reasons)
5. Infrastructure & Deployment (Docker, Dockerfiles, Vite proxy)
6. Configuration & Environment Variables
7. Database Design (all 10 tables, every column)
8. Alembic Migrations (chain + drift explanation)
9. Backend Utilities (settings, security, auth, db, tax_calc)
10. Backend Services (parser: 8 banks, all keyword categories; OCR; Google OAuth; PDF)
11. API Endpoints (all 30+ endpoints with method/auth/request/response)
12. AI Integration (OpenRouter, Qwen VL 72B, LLaMA 3.3 70B, privacy notes)
13. Tax Business Rules (FY2025-26 slabs, 87A, 80C, 80D, 37(1), ITR-3 vs 4, advance tax, audit signals)
14. Frontend Architecture
15. Frontend Pages (all 15 pages described)
16. Security Architecture (JWT revocation, bcrypt, rate limiting, CORS, gaps)
17. File Upload & Processing Pipeline
18. PDF Report Generation
19. Key Constants & Configuration Values
20. Known Issues (all 21 pre-session issues documented)
21. Development Workflow
22. Glossary (35 terms)

Generate it anytime: `python generate_doc.py` (needs `pip install python-docx`)

---

### GitHub Push

- Repo: https://github.com/parthlokmanwar/Taxflow-AI
- Branch: `main` (only branch)
- Commits: 1 commit — "Initial commit — TaxFlow AI v2.0"
- Author: `parthlokmanwar <parthlokmanwar@gmail.com>` (solo — no co-authors)
- 104 files, 13,109 insertions
- `.env` excluded by `.gitignore` ✓
- Old dhruv-dosh history wiped by force-push ✓

---

## Current File Structure (Key Files)

```
Taxflow-AI-main/
├── .env.example                    ← copy to .env and fill secrets
├── docker-compose.yml
├── requirements.txt                ← includes slowapi, pytest, pytest-asyncio
├── PROJECT_DETAILS.md              ← exhaustive 14-section technical reference
├── TaxFlow_AI_Bible.docx           ← 22-section Word document bible
├── generate_doc.py                 ← regenerates TaxFlow_AI_Bible.docx
├── SESSION_SUMMARY_2026_06_24.md   ← THIS FILE
│
├── backend/
│   ├── pytest.ini
│   ├── alembic/versions/
│   │   ├── 0001_initial.py         ← original schema
│   │   ├── 0002_reconcile.py       ← NEW: fixes 5 drifted tables
│   │   └── 0003_revoked_tokens.py  ← NEW: creates revoked_tokens table
│   ├── app/
│   │   ├── main.py                 ← rate limiting (slowapi 120/min)
│   │   ├── models/
│   │   │   └── revoked_token.py    ← NEW: RevokedToken ORM model
│   │   ├── routes/
│   │   │   ├── auth.py             ← NEW: POST /logout endpoint
│   │   │   ├── transactions.py     ← NEW: PATCH /{id}, DELETE /bulk
│   │   │   ├── tds.py              ← NEW: real POST /import (Form 26AS)
│   │   │   ├── matches.py          ← FIXED: /confirm now persists
│   │   │   ├── users.py            ← FIXED: real GET/PUT /me
│   │   │   ├── tax.py              ← FIXED: no duplicate calculate_tax
│   │   │   ├── report.py           ← FIXED: correct import
│   │   │   ├── ai_chat.py          ← FIXED: no 80C/80D double-count
│   │   │   └── advance_tax.py      ← FIXED: no 80C/80D double-count
│   │   ├── services/
│   │   │   ├── ocr.py              ← FIXED: structured error handling
│   │   │   └── pdf_export.py       ← IMPROVED: ₹ font, TDS row, savings
│   │   └── utils/
│   │       ├── security.py         ← FIXED: jti in tokens, uses settings
│   │       └── auth.py             ← FIXED: async, checks revoked_tokens
│   └── tests/
│       ├── test_tax_calc.py        ← NEW: 9 unit tests
│       ├── test_parser.py          ← NEW: categorizer + schema detection
│       └── test_security.py        ← NEW: JWT + password tests
│
└── frontend/src/
    ├── App.jsx                     ← REWRITTEN: all 15 routes wired
    ├── components/
    │   ├── NavBar.jsx              ← REWRITTEN: logout calls API, all links
    │   └── ScreenShell.jsx         ← UPDATED: title/subtitle props
    ├── pages/
    │   ├── Dashboard.jsx           ← REWRITTEN: FY selector + pagination
    │   ├── Landing.jsx             ← REWRITTEN: dark hero page
    │   └── ReportExport.jsx        ← REWRITTEN: real PDF download UI
    └── services/api.js             ← UPDATED: logout, edit, bulk delete, profile
```

---

## Key Business Logic (Quick Reference)

### Tax Calculation (utils/tax_calc.py)
```
FY 2025-26 New Regime slabs:
  0–4L: 0%  |  4–8L: 5%  |  8–12L: 10%  |  12–16L: 15%
  16–20L: 20%  |  20–24L: 25%  |  >24L: 30%
Section 87A: income ≤ ₹12,00,000 → tax = 0
Cess: tax × 1.04
```

### ITR Decision Logic (routes/tax.py)
```
ITR-4 taxable = income × 0.50
ITR-3 taxable = max(0, income − expenses − min(80C,150000) − min(80D,25000))
Recommend whichever gives lower tax
savings = |itr3_tax − itr4_tax|
```

### Expense Double-Count Fix (ai_chat.py, advance_tax.py)
```python
# WRONG (old):
total_expenses = sum(abs(t.amount_inr) for t in txns if t.direction=="out" and t.deductible)
# CORRECT (fixed):
total_expenses = sum(abs(t.amount_inr) for t in txns
                     if t.direction=="out" and t.deductible
                     and (t.section or "") not in ("80C", "80D"))
```

### JWT Revocation Flow
```
Login  → create_access_token() embeds unique jti (UUID)
Request → get_current_user_id() checks jti NOT in revoked_tokens table
Logout → POST /api/auth/logout → saves jti to revoked_tokens → token dead instantly
```

---

## Important Notes for Next Session

1. **Run migrations before anything else** after pulling: `alembic upgrade head` inside the backend container (applies 0002 + 0003 on a fresh DB, or reconciles existing)

2. **The 5 derived models** (Deduction80, GSTCredit, Match, Notification, TaxReport) are still never written to by routes — features compute dynamically from transactions/receipts. The 0002 migration just aligns their table schemas with ORM definitions so future persistence is possible.

3. **Token in localStorage key:** `"taxflow_token"` — used consistently across all frontend files

4. **OpenRouter API key** in `.env` as `OPENROUTER_API_KEY` — needed for OCR and AI chat. Without it: OCR saves placeholder receipts, chat returns 503.

5. **Pytest runs without DB** for the 3 current test files (tax_calc, parser, security are all pure unit tests). Integration tests would need a real DB.

6. **The `generate_doc.py` script** needs `python-docx` installed: `pip install python-docx`, then `python generate_doc.py` from project root.

7. **GitHub push credentials:** Remote URL is `https://parthlokmanwar@github.com/parthlokmanwar/Taxflow-AI.git`. Windows Credential Manager stores the token for `parthlokmanwar@gmail.com` after first successful push.

8. **Frontend dev:** No build step needed — `docker compose up` runs Vite dev server. For local without Docker: `cd frontend && npm run dev`.

---

## What Could Come Next (Future Session Ideas)

- **Profile settings UI page** — API exists (`GET/PUT /api/users/me`), no frontend page yet
- **Transaction edit UI** — `PATCH /api/transactions/:id` exists in backend, not wired in frontend
- **Bulk select + delete** — `DELETE /api/transactions/bulk` exists, no frontend multi-select UI
- **Multi-year FY on other pages** — Only Dashboard has FY selector; TaxOptimizer, AdvanceTax, Deductions are hardcoded to FY2025-26
- **Old Tax Regime support** — Currently only New Regime is computed
- **ITR-1 flow** — Salaried users get ITR-1 but no simplified view exists
- **80CTracker.jsx** — Exists as a file, not routed; could be integrated into Deductions page
- **Account Aggregator / bank API integration** — Replace CSV upload with live feed
- **e-Filing integration** — Direct ITR submission to Income Tax portal
- **Production build** — Currently runs Vite dev server in Docker; needs `vite build` + Nginx for production
