"""
Run this once to produce TaxFlow_AI_Bible.docx in the same directory.
  pip install python-docx
  python generate_doc.py
"""

from docx import Document
from docx.shared import Pt, RGBColor, Inches, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.style import WD_STYLE_TYPE
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import copy

doc = Document()

# ── Page margins ──────────────────────────────────────────────────────────────
section = doc.sections[0]
section.top_margin    = Cm(2.0)
section.bottom_margin = Cm(2.0)
section.left_margin   = Cm(2.5)
section.right_margin  = Cm(2.5)

# ── Style helpers ─────────────────────────────────────────────────────────────

def heading1(text):
    p = doc.add_heading(text, level=1)
    p.runs[0].font.color.rgb = RGBColor(0x1A, 0x56, 0xDB)
    doc.add_paragraph()          # breathing room

def heading2(text):
    p = doc.add_heading(text, level=2)
    p.runs[0].font.color.rgb = RGBColor(0x1E, 0x40, 0x9F)

def heading3(text):
    doc.add_heading(text, level=3)

def para(text, bold=False, italic=False, colour=None):
    p = doc.add_paragraph()
    r = p.add_run(text)
    r.bold   = bold
    r.italic = italic
    if colour:
        r.font.color.rgb = RGBColor(*colour)
    return p

def bullet(text, level=0):
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.left_indent = Inches(0.25 * (level + 1))
    r = p.add_run(text)
    r.font.size = Pt(10.5)
    return p

def subbullet(text):
    return bullet(text, level=1)

def note(text):
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Inches(0.3)
    r = p.add_run("NOTE: " + text)
    r.italic = True
    r.font.color.rgb = RGBColor(0xC0, 0x53, 0x21)
    r.font.size = Pt(10)

def divider():
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(2)
    pPr = p._p.get_or_add_pPr()
    pBdr = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), "6")
    bottom.set(qn("w:space"), "1")
    bottom.set(qn("w:color"), "AAAAAA")
    pBdr.append(bottom)
    pPr.append(pBdr)

def table_2col(rows, header=True):
    t = doc.add_table(rows=len(rows), cols=2)
    t.style = "Table Grid"
    for ri, row in enumerate(rows):
        cells = t.rows[ri].cells
        for ci, val in enumerate(row):
            cells[ci].text = str(val)
            run = cells[ci].paragraphs[0].runs[0] if cells[ci].paragraphs[0].runs else cells[ci].paragraphs[0].add_run(str(val))
            if ri == 0 and header:
                run.bold = True
                cells[ci].paragraphs[0].runs[0].font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
                tc = cells[ci]._tc
                tcPr = tc.get_or_add_tcPr()
                shd = OxmlElement("w:shd")
                shd.set(qn("w:val"), "clear")
                shd.set(qn("w:color"), "auto")
                shd.set(qn("w:fill"), "1E3A5F")
                tcPr.append(shd)
    doc.add_paragraph()
    return t

def table_3col(rows, header=True):
    t = doc.add_table(rows=len(rows), cols=3)
    t.style = "Table Grid"
    for ri, row in enumerate(rows):
        cells = t.rows[ri].cells
        for ci, val in enumerate(row):
            cells[ci].text = ""
            run = cells[ci].paragraphs[0].add_run(str(val))
            run.font.size = Pt(9.5)
            if ri == 0 and header:
                run.bold = True
                run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
                tc = cells[ci]._tc
                tcPr = tc.get_or_add_tcPr()
                shd = OxmlElement("w:shd")
                shd.set(qn("w:val"), "clear")
                shd.set(qn("w:color"), "auto")
                shd.set(qn("w:fill"), "1E3A5F")
                tcPr.append(shd)
    doc.add_paragraph()
    return t

def table_4col(rows, header=True):
    t = doc.add_table(rows=len(rows), cols=4)
    t.style = "Table Grid"
    for ri, row in enumerate(rows):
        cells = t.rows[ri].cells
        for ci, val in enumerate(row):
            cells[ci].text = ""
            run = cells[ci].paragraphs[0].add_run(str(val))
            run.font.size = Pt(9)
            if ri == 0 and header:
                run.bold = True
                run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
                tc = cells[ci]._tc
                tcPr = tc.get_or_add_tcPr()
                shd = OxmlElement("w:shd")
                shd.set(qn("w:val"), "clear")
                shd.set(qn("w:color"), "auto")
                shd.set(qn("w:fill"), "1E3A5F")
                tcPr.append(shd)
    doc.add_paragraph()
    return t

def code_block(text):
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Inches(0.3)
    p.paragraph_format.space_after = Pt(4)
    r = p.add_run(text)
    r.font.name = "Courier New"
    r.font.size = Pt(9)
    r.font.color.rgb = RGBColor(0x1A, 0x1A, 0x1A)

# ══════════════════════════════════════════════════════════════════════════════
#  COVER PAGE
# ══════════════════════════════════════════════════════════════════════════════

doc.add_paragraph()
doc.add_paragraph()
doc.add_paragraph()

title = doc.add_paragraph()
title.alignment = WD_ALIGN_PARAGRAPH.CENTER
tr = title.add_run("TaxFlow AI")
tr.bold = True
tr.font.size = Pt(36)
tr.font.color.rgb = RGBColor(0x1A, 0x56, 0xDB)

subtitle = doc.add_paragraph()
subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
sr = subtitle.add_run("Complete Project Bible")
sr.font.size = Pt(18)
sr.font.color.rgb = RGBColor(0x37, 0x47, 0x51)

doc.add_paragraph()
tagline = doc.add_paragraph()
tagline.alignment = WD_ALIGN_PARAGRAPH.CENTER
tagline.add_run("AI-Powered Tax Optimization Platform for Indian Taxpayers").font.size = Pt(13)

doc.add_paragraph()
doc.add_paragraph()

meta_lines = [
    ("Platform:", "TaxFlow AI v2.0"),
    ("Document type:", "Project Bible — Architecture, Features, Business Rules, Technical Reference"),
    ("Fiscal Year:", "FY 2025-26 (April 2025 – March 2026)"),
    ("Tax Regime:", "New Tax Regime (Budget 2024-25)"),
    ("Document Date:", "June 2026"),
    ("Currency:", "INR (Indian Rupee, ₹) throughout"),
]
for label, value in meta_lines:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r1 = p.add_run(label + "  ")
    r1.bold = True
    r1.font.size = Pt(11)
    r2 = p.add_run(value)
    r2.font.size = Pt(11)

doc.add_page_break()

# ══════════════════════════════════════════════════════════════════════════════
#  TABLE OF CONTENTS (manual)
# ══════════════════════════════════════════════════════════════════════════════

toc_title = doc.add_heading("Table of Contents", level=1)
toc_title.runs[0].font.color.rgb = RGBColor(0x1A, 0x56, 0xDB)

toc_entries = [
    ("1", "Project Vision & Overview"),
    ("2", "Target Users & Market"),
    ("3", "System Architecture"),
    ("4", "Technology Stack & Dependencies"),
    ("5", "Infrastructure & Deployment"),
    ("6", "Configuration & Environment Variables"),
    ("7", "Database Design — Models & Schema"),
    ("8", "Alembic Migrations"),
    ("9", "Backend Utilities"),
    ("10", "Backend Services — Business Logic"),
    ("11", "API Endpoints — Complete Reference"),
    ("12", "AI Integration — LLM & Vision Models"),
    ("13", "Tax Business Rules & Indian Tax Law"),
    ("14", "Frontend Architecture"),
    ("15", "Frontend Pages — Feature Detail"),
    ("16", "Security Architecture"),
    ("17", "File Upload & Processing Pipeline"),
    ("18", "PDF Report Generation"),
    ("19", "Key Constants & Configuration Values"),
    ("20", "Known Issues & Technical Debt (Pre-Session)"),
    ("21", "Development Workflow"),
    ("22", "Glossary"),
]
for num, title_text in toc_entries:
    p = doc.add_paragraph()
    r1 = p.add_run(f"  {num}. ")
    r1.bold = True
    r1.font.color.rgb = RGBColor(0x1A, 0x56, 0xDB)
    r2 = p.add_run(title_text)
    r2.font.size = Pt(11)

doc.add_page_break()

# ══════════════════════════════════════════════════════════════════════════════
#  SECTION 1 — PROJECT VISION & OVERVIEW
# ══════════════════════════════════════════════════════════════════════════════

heading1("1. Project Vision & Overview")

para(
    "TaxFlow AI is a full-stack, AI-powered tax optimization and compliance platform built "
    "specifically for Indian individual taxpayers. The product was born out of a real problem: "
    "Indian freelancers, directors, and self-employed professionals spend enormous time and money "
    "on manual bookkeeping, CA visits, and tax calculations — all of which can now be automated "
    "with modern AI tools and the Indian financial data APIs."
)
doc.add_paragraph()
para(
    "The platform ingests financial data (bank statements in CSV format, receipt images), "
    "automatically categorizes every transaction using keyword-based AI rules and vision OCR, "
    "computes income tax under FY 2025-26 New Regime slabs, tracks TDS credits against Form 26AS, "
    "monitors GST Input Tax Credit (ITC), computes advance tax installment schedules, and finally "
    "recommends the optimal ITR form (ITR-3 for actual expenses vs ITR-4 presumptive scheme) with "
    "a side-by-side tax comparison showing exactly how much money the user saves by choosing the "
    "right form."
)
doc.add_paragraph()

heading2("1.1 Core Value Propositions")
bullets = [
    "Zero-effort categorization — upload a bank CSV and every transaction is auto-tagged with category, deductibility, and tax section (80C, 80D, 37(1), etc.)",
    "Dual ITR optimization — side-by-side ITR-3 vs ITR-4 tax computation with a single-click recommendation and savings amount",
    "Section 87A awareness — the platform correctly applies the FY2025-26 rebate (income ≤ ₹12L → zero tax)",
    "AI tax advisor — a conversational chatbot powered by LLaMA 3.3 70B with full financial context injected into the system prompt",
    "Receipt OCR — drag-drop any receipt image; Qwen VL 72B extracts merchant, amount, date, GSTIN, and 80C/80D flags automatically",
    "TDS reconciliation — manually log Form 26AS TDS entries, view how much tax is already paid on your behalf",
    "Advance tax planner — four-installment schedule (Jun/Sep/Dec/Mar) with overdue/due-soon alerts",
    "Audit risk score — rule-based 0-100 score flagging patterns that attract Income Tax scrutiny",
    "Financial health score — composite score across deduction coverage, 80C utilization, TDS compliance, GST ITC",
    "PDF report — downloadable A4 report for accountants or personal records",
    "Google OAuth — sign in with Google, no password required",
]
for b in bullets:
    bullet(b)

doc.add_paragraph()
heading2("1.2 What the Platform Does NOT Do (Scope Boundaries)")
out_of_scope = [
    "It does not file ITR directly (no e-filing integration with Income Tax portal yet)",
    "It does not connect to bank accounts live (no Open Banking / Account Aggregator integration)",
    "It does not handle HUF, partnership firms, or company taxation (individual taxpayers only)",
    "It does not support Old Tax Regime computations in the current version",
    "It is not a licensed CA or tax advisor (outputs are guidance, not legal advice)",
]
for b in out_of_scope:
    bullet(b)

divider()
doc.add_page_break()

# ══════════════════════════════════════════════════════════════════════════════
#  SECTION 2 — TARGET USERS & MARKET
# ══════════════════════════════════════════════════════════════════════════════

heading1("2. Target Users & Market")

heading2("2.1 Primary User Personas")

heading3("Persona A — The Freelancer")
para(
    "A software developer, designer, content creator, or consultant who earns project-based income. "
    "Typically files ITR-4 (presumptive) or ITR-3 (actual expenses). Pain points: tracking multiple "
    "client payments, categorizing business expenses (internet, software tools, co-working space), "
    "missing 80C investments, not knowing when advance tax is due. TaxFlow AI saves them 20+ hours "
    "per year and eliminates surprise tax bills."
)
heading3("Persona B — The Company Director")
para(
    "A startup founder or private limited director with director remuneration + dividends. Must file ITR-3. "
    "Complex income mix, potential audit exposure from large round-number transactions. TaxFlow AI's "
    "audit risk score and AI chat help them understand what flags their return."
)
heading3("Persona C — The Salaried Professional with Side Income")
para(
    "An employee with salary (Form 16 / TDS already done) plus freelance/rental income. May need "
    "ITR-2 or ITR-3. Uses TaxFlow AI primarily to track the side income, claim 80C/80D deductions, "
    "and reconcile TDS."
)

doc.add_paragraph()
heading2("2.2 Market Context")
bullets_mkt = [
    "India has 80+ million individual taxpayers filing ITR annually (FY2024-25 data: 8.65 crore returns filed)",
    "The New Tax Regime became the default from FY2023-24 onwards; FY2025-26 is the second full year",
    "Section 87A rebate extended to ₹12L for FY2025-26 (announced Budget July 2024) — making zero-tax planning for incomes up to ₹12.75L (with standard deduction) a major talking point",
    "CA fees for return filing: ₹1,500–₹15,000+ depending on complexity; TaxFlow AI targets the DIY segment",
    "Competitors: ClearTax, Quicko, H&R Block India — TaxFlow AI differentiates with AI chat and receipt OCR",
    "Agentic AI for financial tasks is a blue-ocean segment in India as of 2025-26",
]
for b in bullets_mkt:
    bullet(b)

divider()
doc.add_page_break()

# ══════════════════════════════════════════════════════════════════════════════
#  SECTION 3 — SYSTEM ARCHITECTURE
# ══════════════════════════════════════════════════════════════════════════════

heading1("3. System Architecture")

heading2("3.1 High-Level Architecture")
para(
    "TaxFlow AI is a three-tier application running in Docker Compose. The three containers are: "
    "a PostgreSQL 16 database, a Python FastAPI backend, and a React/Vite frontend. All three share "
    "a Docker network. The frontend proxies all /api/* calls to the backend — no CORS issue in "
    "production because requests appear same-origin from the browser's perspective."
)

doc.add_paragraph()
para("Architecture diagram (text representation):", bold=True)
code_block("Browser → [React/Vite :5173] → (Vite proxy /api/*) → [FastAPI :8000] → [PostgreSQL :5432]")
code_block("                                                     ↓")
code_block("                                              [OpenRouter API]")
code_block("                                         (LLaMA chat + Qwen OCR)")

doc.add_paragraph()
heading2("3.2 Monorepo Structure")
para(
    "The repository is a monorepo with two independently-Dockerized sub-projects: backend/ and frontend/. "
    "A root package.json proxies npm scripts into frontend/. A root requirements.txt holds all Python "
    "dependencies used by the backend container."
)

heading2("3.3 Request Flow for Bank Statement Upload")
steps = [
    "User uploads CSV via browser (POST /api/upload/bank-statement)",
    "FastAPI validates the file (multipart/form-data) and immediately returns {job_id, message}",
    "FastAPI fires a BackgroundTask (parser.parse_bank_csv) — user gets response while parsing runs",
    "Parser reads the CSV with pandas, auto-detects bank format (HDFC/SBI/ICICI/Axis/Kotak/Yes/IndusInd/Generic)",
    "Each row is categorized via keyword matching (categorize_narration) → category, deductible, section",
    "Transactions are bulk-inserted into the transactions table with user_id and financial_year",
    "User refreshes the dashboard and sees all transactions populated",
]
for i, s in enumerate(steps, 1):
    bullet(f"Step {i}: {s}")

doc.add_paragraph()
heading2("3.4 Request Flow for Receipt Upload & OCR")
steps_ocr = [
    "User uploads image via browser (POST /api/upload/receipt)",
    "FastAPI immediately returns {ok, message, receipt_id_placeholder}",
    "BackgroundTask: ocr.process_receipt_image fires async",
    "Image bytes are base64-encoded and sent to OpenRouter (Qwen VL 72B) with a JSON-extraction prompt",
    "OpenRouter returns JSON: {merchant_name, amount, date, gstin, gst_amount, expense_category, is_80c, is_80d}",
    "Receipt row is inserted into receipts table",
    "If OCR fails for any reason, a placeholder receipt is saved ('Unknown' merchant, 0 amount) — no crash",
]
for i, s in enumerate(steps_ocr, 1):
    bullet(f"Step {i}: {s}")

doc.add_paragraph()
heading2("3.5 Request Flow for AI Chat")
steps_chat = [
    "User sends {message, history[]} to POST /api/ai/chat",
    "Backend queries the user's transactions, TDS entries, and receipts from DB",
    "A financial context summary is built: total income, total expenses, 80C/80D deductions, taxable income, tax liability, TDS paid, GST ITC",
    "This context is injected as a system prompt into the LLM call",
    "OpenRouter meta-llama/llama-3.3-70b-instruct is called with the last 10 history messages",
    "Reply is returned as {reply, model, tokens_used}",
]
for i, s in enumerate(steps_chat, 1):
    bullet(f"Step {i}: {s}")

divider()
doc.add_page_break()

# ══════════════════════════════════════════════════════════════════════════════
#  SECTION 4 — TECHNOLOGY STACK
# ══════════════════════════════════════════════════════════════════════════════

heading1("4. Technology Stack & Dependencies")

heading2("4.1 Backend Stack")
table_3col([
    ["Package / Version", "Purpose", "Why chosen"],
    ["FastAPI >= 0.110", "HTTP framework, automatic OpenAPI docs", "Async-native, Pydantic v2 integration, fastest Python HTTP framework"],
    ["Uvicorn[standard] >= 0.27", "ASGI server", "De-facto standard for FastAPI production; websocket support ready"],
    ["SQLAlchemy >= 2.0 (async)", "ORM with async engine", "SQLAlchemy 2.0 native async API; type-safe Mapped[] columns"],
    ["asyncpg >= 0.29", "PostgreSQL async driver", "Fastest Python PostgreSQL driver; required by SQLAlchemy async"],
    ["Alembic >= 1.13", "Database migrations", "Standard SQLAlchemy migration tool; auto-generates migration scripts"],
    ["python-jose[cryptography] >= 3.3", "JWT creation & verification", "Supports HS256; industry standard for FastAPI JWT auth"],
    ["passlib[bcrypt] >= 1.7.4", "Password hashing", "bcrypt with work factor; time-safe verification"],
    ["bcrypt == 4.0.1", "Bcrypt primitive (pinned)", "Pinned to avoid passlib/bcrypt 4.1+ API breaking change"],
    ["httpx >= 0.27", "Async HTTP client", "Used for OpenRouter API calls (OCR, chat); also for Google OAuth token exchange"],
    ["pydantic >= 2.6", "Request/response validation", "v2 for performance; used in all Schemas"],
    ["pydantic-settings >= 2.2", "Settings from env file", "Type-safe .env loading; used for all config"],
    ["python-multipart >= 0.0.9", "File upload parsing", "Required by FastAPI for multipart/form-data (bank CSVs, receipt images)"],
    ["email-validator >= 2.1", "Email validation", "Required by pydantic EmailStr type in Register schema"],
    ["pandas >= 2.2", "CSV parsing", "Handles various bank CSV formats, encoding, thousands separators"],
    ["reportlab >= 4.0", "PDF generation", "Mature Python PDF library; A4 tables, styles, ReportLab Platypus framework"],
    ["slowapi >= 0.1.9", "Rate limiting", "SlowAPI wraps slowapi for FastAPI; uses redis or in-memory counter"],
])

heading2("4.2 Frontend Stack")
table_3col([
    ["Package / Version", "Purpose", "Why chosen"],
    ["React 18.3.1", "UI framework", "Concurrent mode, hooks; industry standard for SPAs"],
    ["React Router DOM 6.26", "Client-side routing", "v6 with createBrowserRouter / Routes; lazy loading ready"],
    ["Vite 5.4.2", "Build tool + dev server", "Sub-second HMR; native ESM; built-in proxy for /api forwarding"],
    ["Tailwind CSS 3.4.10", "Utility-first CSS", "No custom CSS files needed; JIT compiler; responsive utilities"],
    ["Axios 1.7.9", "HTTP client", "Interceptors for auth token injection; error normalization"],
    ["@vitejs/plugin-react 4.3", "Vite React plugin", "Babel-based HMR for React Fast Refresh"],
    ["PostCSS + Autoprefixer", "CSS processing", "Required by Tailwind; autoprefixes vendor-specific CSS"],
    ["ESLint 9.9", "Code linting", "Catches common React/JS mistakes during development"],
])

heading2("4.3 Database")
table_2col([
    ["Component", "Details"],
    ["Engine", "PostgreSQL 16-alpine (Docker image: postgres:16-alpine)"],
    ["Connection", "asyncpg driver via SQLAlchemy async engine"],
    ["Connection string", "postgresql+asyncpg://taxflow:taxflow_password@db:5432/taxflow"],
    ["Schema management", "Alembic migrations only (NOT create_all on startup)"],
    ["Primary keys", "UUID v4 (Python uuid.uuid4, stored as PostgreSQL UUID type)"],
    ["Money columns", "Numeric(14,2) — no float; avoids floating-point currency bugs"],
    ["Timestamps", "DateTime(timezone=True) with server_default=func.now()"],
    ["ORM relationships", "None — all joins done manually via user_id queries"],
])

heading2("4.4 AI / External APIs")
table_3col([
    ["Service", "Model", "Use case"],
    ["OpenRouter", "qwen/qwen2.5-vl-72b-instruct", "Receipt OCR — vision model extracts structured data from receipt images"],
    ["OpenRouter", "meta-llama/llama-3.3-70b-instruct", "AI Chat — conversational tax advisor with financial context"],
    ["Google OAuth 2.0", "—", "Sign-in-with-Google for passwordless authentication"],
])
note(
    "OpenRouter is used as a unified API gateway for both LLM calls. The API key is a single "
    "OPENROUTER_API_KEY environment variable. Both models are called via httpx async POST to "
    "https://openrouter.ai/api/v1/chat/completions with OpenAI-compatible message format."
)

heading2("4.5 Infrastructure")
table_2col([
    ["Component", "Details"],
    ["Backend container", "python:3.12-slim; installs requirements.txt; runs: alembic upgrade head && uvicorn ..."],
    ["Frontend container", "node:20-alpine; npm ci; runs: vite dev --host 0.0.0.0 --port 5173"],
    ["Database container", "postgres:16-alpine; env vars for POSTGRES_DB/USER/PASSWORD"],
    ["Orchestration", "Docker Compose (docker-compose.yml); services: db, backend, frontend"],
    ["Networking", "Docker internal network; backend depends_on db; frontend depends_on backend"],
    ["Volume", "Named volume 'postgres_data' for DB persistence"],
    ["Health check", "GET /health (backend) returns {status, app, version, currency}"],
])

divider()
doc.add_page_break()

# ══════════════════════════════════════════════════════════════════════════════
#  SECTION 5 — INFRASTRUCTURE & DEPLOYMENT
# ══════════════════════════════════════════════════════════════════════════════

heading1("5. Infrastructure & Deployment")

heading2("5.1 Docker Compose Services")
para("Three services are defined in docker-compose.yml:", bold=False)
bullet("db — PostgreSQL 16-alpine. Volumes: postgres_data. Env: POSTGRES_DB, POSTGRES_USER, POSTGRES_PASSWORD, POSTGRES_PORT.")
bullet("backend — Python 3.12-slim. Builds from backend/Dockerfile. Environment: all .env variables. Depends on db. Ports: 8000:8000.")
bullet("frontend — Node 20-alpine. Builds from frontend/Dockerfile. Env: VITE_API_BASE_URL. Depends on backend. Ports: 5173:5173.")

doc.add_paragraph()
heading2("5.2 Backend Dockerfile")
para("The backend Dockerfile:")
code_block("FROM python:3.12-slim")
code_block("WORKDIR /app")
code_block("COPY requirements.txt .")
code_block("RUN pip install --no-cache-dir -r requirements.txt")
code_block("COPY . .")
code_block("CMD alembic upgrade head && uvicorn app.main:app --host 0.0.0.0 --port 8000")
note(
    "alembic upgrade head runs on EVERY container start. This is safe because Alembic is "
    "idempotent — it only applies unapplied migrations."
)

doc.add_paragraph()
heading2("5.3 Frontend Dockerfile")
para("Runs Vite development server (not a production build — suitable for demo/dev environments):")
code_block("FROM node:20-alpine")
code_block("WORKDIR /app")
code_block("COPY package*.json .")
code_block("RUN npm ci")
code_block("COPY . .")
code_block("CMD [\"npm\", \"run\", \"dev\", \"--\", \"--host\", \"0.0.0.0\", \"--port\", \"5173\"]")

doc.add_paragraph()
heading2("5.4 Vite Proxy Configuration")
para(
    "vite.config.js configures a dev-server proxy so /api/* requests from the browser are "
    "forwarded to the backend container. This avoids CORS issues entirely:"
)
code_block("proxy: { '/api': { target: process.env.VITE_API_BASE_URL || 'http://localhost:8000', changeOrigin: true } }")

doc.add_paragraph()
heading2("5.5 How to Run")
bullet("Step 1: cp .env.example .env and fill in JWT_SECRET and OPENROUTER_API_KEY")
bullet("Step 2: docker compose up --build")
bullet("Step 3: Backend live at http://localhost:8000 — Swagger docs at http://localhost:8000/docs")
bullet("Step 4: Frontend at http://localhost:5173")
bullet("Step 5: Health check at http://localhost:8000/health")

divider()
doc.add_page_break()

# ══════════════════════════════════════════════════════════════════════════════
#  SECTION 6 — CONFIGURATION & ENVIRONMENT
# ══════════════════════════════════════════════════════════════════════════════

heading1("6. Configuration & Environment Variables")

para(
    "All configuration is managed via a .env file, loaded by pydantic-settings "
    "(utils/settings.py). The Settings class uses env_file='.env' and extra='ignore'. "
    "A singleton instance named 'settings' is imported across the backend."
)

doc.add_paragraph()
table_4col([
    ["Variable", "Default / Example", "Required?", "Used by"],
    ["DATABASE_URL", "postgresql+asyncpg://taxflow:taxflow_password@db:5432/taxflow", "Yes", "utils/db.py"],
    ["JWT_SECRET", "(no default — must set)", "REQUIRED", "utils/security.py — signs all JWTs"],
    ["JWT_ALGORITHM", "HS256", "No", "utils/security.py"],
    ["JWT_ACCESS_TOKEN_EXPIRES_MINUTES", "60 (but hardcoded 15 in code — see note)", "No", "settings (partially unused)"],
    ["CORS_ORIGINS", "http://localhost:5173", "No", "main.py — comma-separated list"],
    ["GOOGLE_OAUTH_CLIENT_ID", "placeholder", "No (OAuth disabled without it)", "services/google_oauth.py"],
    ["GOOGLE_OAUTH_CLIENT_SECRET", "placeholder", "No", "services/google_oauth.py"],
    ["GOOGLE_OAUTH_REDIRECT_URI", "http://localhost:8000/api/auth/google/callback", "No", "services/google_oauth.py"],
    ["OPENROUTER_API_KEY", "sk-or-v1-...", "Yes (for AI/OCR)", "services/ocr.py, routes/ai_chat.py"],
    ["APP_NAME", "TaxFlow AI", "No", "settings, /health endpoint"],
    ["DEFAULT_CURRENCY", "INR", "No", "settings, /health endpoint"],
    ["VITE_API_BASE_URL", "http://backend:8000 (Docker) or http://localhost:8000", "No", "frontend vite.config.js proxy"],
    ["POSTGRES_DB", "taxflow", "No (Docker only)", "docker-compose.yml"],
    ["POSTGRES_USER", "taxflow", "No (Docker only)", "docker-compose.yml"],
    ["POSTGRES_PASSWORD", "taxflow_password", "No (Docker only)", "docker-compose.yml"],
])

note(
    "JWT_ACCESS_TOKEN_EXPIRES_MINUTES is read from settings but the actual security.py "
    "create_access_token() function hardcodes timedelta(minutes=15). The refresh token "
    "is hardcoded to 7 days. Before today's session this was an identified bug."
)

divider()
doc.add_page_break()

# ══════════════════════════════════════════════════════════════════════════════
#  SECTION 7 — DATABASE DESIGN
# ══════════════════════════════════════════════════════════════════════════════

heading1("7. Database Design — Models & Schema")

para(
    "TaxFlow AI uses SQLAlchemy 2.0 ORM with asyncpg for PostgreSQL. All models inherit "
    "from a shared Base = DeclarativeBase(). Every table uses UUID v4 primary keys. "
    "Money values use Numeric(14,2) or Numeric(12,2) — never float. "
    "Timestamps use DateTime(timezone=True) with server_default=func.now(). "
    "IMPORTANT: No SQLAlchemy relationships or foreign keys are defined. All cross-table "
    "queries are done by filtering on user_id."
)
doc.add_paragraph()

heading2("7.1 users Table")
table_3col([
    ["Column", "Type", "Notes"],
    ["id", "UUID (PK)", "uuid.uuid4 — primary key"],
    ["email", "String(320)", "Unique, indexed, not null — login identifier"],
    ["full_name", "String(200)", "Nullable — exposed as 'name' in API responses"],
    ["phone", "String(20)", "Nullable — optional contact field"],
    ["hashed_password", "String(255)", "Nullable — null for Google OAuth users who have no password"],
    ["is_active", "Boolean", "Default True — soft-disable account without deletion"],
    ["user_type", "String(20)", "Values: 'freelancer' | 'director' | 'salaried'"],
    ["itr_form", "String(30)", "Auto-set on registration: director→ITR-3, freelancer→'ITR-3 or ITR-4', salaried→ITR-1"],
    ["google_sub", "String(255)", "Unique, nullable — Google subject ID for OAuth login"],
    ["created_at", "DateTime(tz)", "server_default=func.now()"],
    ["updated_at", "DateTime(tz)", "server_default=func.now(), onupdate=func.now()"],
])

heading2("7.2 transactions Table")
table_3col([
    ["Column", "Type", "Notes"],
    ["id", "UUID (PK)", "uuid.uuid4"],
    ["user_id", "UUID", "Indexed, not null — owner reference"],
    ["txn_date", "Date", "Indexed — transaction date"],
    ["description", "String(500)", "Bank narration / user note — the text that gets categorized"],
    ["amount_inr", "Numeric(12,2)", "Signed: positive=income, negative=expense"],
    ["direction", "String(10)", "'in' (credit/income) or 'out' (debit/expense)"],
    ["category", "String(100)", "Nullable — e.g. 'Meals', 'Internet', 'Insurance-80C'"],
    ["deductible", "Boolean", "Default False — True if categorized as business expense or deduction"],
    ["section", "String(30)", "Tax section: '37(1)', '80C', '80D', or null"],
    ["financial_year", "String(9)", "Indexed — e.g. 'FY2025-26'"],
    ["merchant", "String(200)", "Nullable — extracted from narration or OCR"],
    ["created_at", "DateTime(tz)", "server_default=func.now()"],
])

heading2("7.3 receipts Table")
table_3col([
    ["Column", "Type", "Notes"],
    ["id", "UUID (PK)", "uuid.uuid4"],
    ["user_id", "UUID", "Indexed, not null"],
    ["financial_year", "String(20)", "e.g. 'FY2025-26'"],
    ["merchant", "String(200)", "Extracted by OCR or manual entry"],
    ["amount", "Numeric(12,2)", "Total bill amount"],
    ["date", "Date", "Transaction date of receipt"],
    ["gstin", "String(20)", "Vendor GSTIN — used for GST ITC calculation"],
    ["gst_amount", "Numeric(12,2)", "GST component of the bill"],
    ["category", "String(100)", "Expense category"],
    ["section_80c", "Boolean", "True if receipt proves an 80C investment (e.g. LIC premium)"],
    ["section_80d", "Boolean", "True if receipt proves an 80D expense (e.g. health insurance)"],
    ["created_at", "DateTime(tz)", "server_default=func.now()"],
])

heading2("7.4 tds_entries Table")
table_3col([
    ["Column", "Type", "Notes"],
    ["id", "UUID (PK)", "uuid.uuid4"],
    ["user_id", "UUID", "Indexed, not null"],
    ["deductor_name", "String(200)", "Name of the company/employer who deducted TDS"],
    ["tan", "String(20)", "Tax Deduction Account Number of deductor"],
    ["section", "String(20)", "TDS section: 194J (professional fees), 194C (contractor), 192 (salary)"],
    ["quarter", "String(2)", "Q1, Q2, Q3, or Q4 — the quarter in which TDS was deducted"],
    ["financial_year", "String(9)", "Indexed — e.g. 'FY2025-26'"],
    ["credited_date", "Date", "Date TDS was credited to government"],
    ["amount_credited_inr", "Numeric(12,2)", "Gross amount on which TDS was deducted"],
    ["tds_amount_inr", "Numeric(12,2)", "Actual TDS amount deducted (what's in Form 26AS)"],
    ["created_at", "DateTime(tz)", "server_default=func.now()"],
])

heading2("7.5 Derived / Aspirational Models (Not Written by Any Route)")
para(
    "The following five models exist as Python ORM classes but no route ever INSERTs into them. "
    "Their features are computed dynamically at query time from transactions and receipts. "
    "This is an intentional design trade-off: simpler reads, but the ORM definitions are "
    "aspirational (useful if persistence is added later)."
)
bullet("tax_reports — stores final tax computation output (regime, taxable income, liability, TDS credit, refund). Currently, /api/report/generate computes inline and streams PDF directly.")
bullet("advance_tax — stores paid installment records with challan references. Currently, /api/advance-tax/schedule computes the full schedule dynamically.")
bullet("gst_credits — stores GST ITC ledger entries by invoice. Currently, /api/gst/itc-summary reads from receipts table and groups by inferred rate.")
bullet("deductions_80 — stores 80C/80D entries with proof documents. Currently, /api/deductions/summary reads from transactions and receipts.")
bullet("matches — stores confirmed receipt-to-transaction links with match_score. Currently, /api/matches/auto computes matches live; /confirm was a no-op.")
bullet("notifications — stores notification records. Currently, /api/notifications generates them dynamically from rules + deadlines.")

divider()
doc.add_page_break()

# ══════════════════════════════════════════════════════════════════════════════
#  SECTION 8 — ALEMBIC MIGRATIONS
# ══════════════════════════════════════════════════════════════════════════════

heading1("8. Alembic Migrations")

heading2("8.1 Migration Chain")
table_3col([
    ["Revision ID", "Description", "Status"],
    ["0001_initial", "Creates all 11 tables (users, transactions, receipts, tds_entries, deductions_80, gst_credits, matches, notifications, tax_reports, advance_tax, and implicit system tables)", "Applied — BUT has drift vs ORM models for 5 tables"],
    ["0002_reconcile", "ALTER TABLE migrations fixing the 5 drifted tables", "Created in current session"],
    ["0003_revoked_tokens", "CREATE TABLE revoked_tokens for JWT logout revocation", "Created in current session"],
])

heading2("8.2 Schema Drift (Pre-Session Issue)")
para(
    "The original 0001_initial.py migration created columns that do not match the SQLAlchemy ORM "
    "model definitions for 5 tables. Because no route ever INSERTs into these tables, there was "
    "no runtime error — but attempting to use the ORM to insert would have failed."
)
table_4col([
    ["Table", "Migration had", "ORM model expected", "Impact"],
    ["deductions_80", "description, financial_year", "instrument, paid_date, proof_url", "ORM insert would fail; feature reads txns instead"],
    ["gst_credits", "receipt_id, itc_amount, gst_rate, period, claimed", "invoice_date, vendor_gstin, invoice_number, taxable_value_inr, gst_amount_inr, itc_eligible", "ORM insert would fail"],
    ["matches", "status only (no match_score)", "match_score Numeric(5,4) not null", "ORM insert would fail"],
    ["notifications", "message, category", "body, severity, is_read", "ORM insert would fail"],
    ["tax_reports", "total_income, total_deductions, taxable_income, tax_liability, recommendation, report_json", "regime, taxable_income_inr, tax_liability_inr, tds_credit_inr, advance_tax_paid_inr, refund_or_payable_inr, report_url", "ORM insert would fail"],
])

divider()
doc.add_page_break()

# ══════════════════════════════════════════════════════════════════════════════
#  SECTION 9 — BACKEND UTILITIES
# ══════════════════════════════════════════════════════════════════════════════

heading1("9. Backend Utilities")

heading2("9.1 utils/settings.py — Application Configuration")
para(
    "A Pydantic Settings class that reads from .env with extra='ignore'. "
    "The only required field is jwt_secret. All other fields have defaults. "
    "A singleton instance named 'settings' is used throughout the backend."
)
bullet("Fields: jwt_secret (str), jwt_algorithm='HS256', jwt_access_token_expires_minutes=60, cors_origins, google_oauth_client_id/secret/redirect_uri, app_name='TaxFlow AI', default_currency='INR'")
bullet("Parsed cors_origins: comma-separated string split into list (supports multiple allowed origins)")

doc.add_paragraph()
heading2("9.2 utils/security.py — JWT & Password Security")
bullet("pwd_context = CryptContext(schemes=['bcrypt'], deprecated='auto') — bcrypt hashing with automatic work factor")
bullet("hash_password(password: str) → str — bcrypt hash")
bullet("verify_password(plain: str, hashed: str) → bool — time-safe bcrypt verify")
bullet("_create_token(subject, token_type, expires_delta) → str — core JWT builder. Payload: {sub, type, jti, iat, exp}")
bullet("create_access_token(subject) → str — 'access' type, TTL from settings.jwt_access_token_expires_minutes")
bullet("create_refresh_token(subject) → str — 'refresh' type, TTL 7 days")
bullet("decode_token(token) → dict — verifies signature, returns payload dict; raises JWTError on invalid")
note("jti (JWT ID) is a unique UUID in every token — enables per-token revocation via the revoked_tokens table")

doc.add_paragraph()
heading2("9.3 utils/auth.py — FastAPI Auth Dependencies")
bullet("oauth2_scheme = OAuth2PasswordBearer(tokenUrl='/api/auth/login') — extracts Bearer token")
bullet("get_current_user_id(token, db) → str — validates token type=='access', checks jti against revoked_tokens table, returns sub (UUID string)")
bullet("get_current_user(token, db) → User — calls get_current_user_id then loads User row from DB; 401 if user not found or inactive")
bullet("get_authed_db(...) → (str, AsyncSession) — convenience dependency returning (user_id, db)")

doc.add_paragraph()
heading2("9.4 utils/db.py — Database Engine & Session")
bullet("Reads DATABASE_URL from env (direct os.getenv first, then settings) — raises RuntimeError if unset")
bullet("async_engine = create_async_engine(DATABASE_URL, pool_pre_ping=True) — pool_pre_ping handles stale connections")
bullet("AsyncSessionLocal = async_sessionmaker(engine, expire_on_commit=False) — expire_on_commit=False prevents AttributeError after commit")
bullet("get_db() — async generator dependency: yields session, closes on exit. Used in every route via Depends(get_db)")
bullet("create_all() — exists but is NEVER called; schema comes from Alembic only")

doc.add_paragraph()
heading2("9.5 utils/tax_calc.py — Canonical Tax Calculator")
para(
    "This is the single authoritative implementation of Indian income tax calculation "
    "for FY 2025-26 New Regime. The function is:"
)
code_block("def calculate_tax(income: float) -> float")
para("Algorithm:")
bullet("If income <= 0: return 0.0")
bullet("Apply FY2025-26 New Regime slabs progressively:")
subbullet("0 – 4,00,000: 0%")
subbullet("4,00,001 – 8,00,000: 5%")
subbullet("8,00,001 – 12,00,000: 10%")
subbullet("12,00,001 – 16,00,000: 15%")
subbullet("16,00,001 – 20,00,000: 20%")
subbullet("20,00,001 – 24,00,000: 25%")
subbullet("24,00,001+: 30%")
bullet("Section 87A rebate: if income <= 12,00,000 then tax = 0 (regardless of slab computation)")
bullet("Apply 4% Health & Education Cess: final_tax = tax * 1.04")
bullet("Returns rounded float")
note(
    "A duplicate copy of calculate_tax existed in routes/tax.py before this session. "
    "The canonical source is utils/tax_calc.py. Any new code should import from there."
)

divider()
doc.add_page_break()

# ══════════════════════════════════════════════════════════════════════════════
#  SECTION 10 — BACKEND SERVICES
# ══════════════════════════════════════════════════════════════════════════════

heading1("10. Backend Services — Business Logic")

heading2("10.1 services/parser.py — Bank CSV Parser")

para(
    "The parser is the core data ingestion engine. It converts raw bank statement CSVs "
    "into structured Transaction rows in the database."
)
doc.add_paragraph()

heading3("10.1.1 Bank Format Detection (_detect_schema)")
para(
    "The parser uses column-name pattern matching to detect which bank's CSV format was uploaded. "
    "It normalizes column names (lowercase, strip) before comparison."
)
table_3col([
    ["Bank", "Detected by columns", "Amount columns"],
    ["HDFC", "Narration + Withdrawal Amt.", "Withdrawal Amt. (debit) / Deposit Amt. (credit)"],
    ["SBI", "Txn Date + Description + Debit", "Debit / Credit (separate)"],
    ["ICICI", "Transaction Remarks + Type (Dr/Cr)", "Amount (INR) + Type column for direction"],
    ["Axis Bank (format A)", "PARTICULARS + DR + CR", "DR / CR (separate)"],
    ["Axis Bank (format B)", "Transaction Details + Debit Amount", "Debit Amount / Credit Amount"],
    ["Kotak (format A)", "Dt + Narration + Debit + Credit", "Debit / Credit"],
    ["Kotak (format B)", "Transaction Date + Description + Debit Amount", "Debit Amount / Credit Amount"],
    ["Yes Bank", "Transaction Details + Withdrawals + Deposits", "Withdrawals / Deposits"],
    ["IndusInd", "Narration + Debit + Credit (fuzzy match)", "Debit / Credit"],
    ["GENERIC fallback", "Fuzzy match: any date-like, narration-like, amount-like column", "Single signed amount or debit/credit"],
])

doc.add_paragraph()
heading3("10.1.2 Transaction Categorization (categorize_narration)")
para("Maps transaction narration text to (category, deductible, section) via keyword matching:")
table_3col([
    ["Keywords", "Category", "Tax Section"],
    ["Zomato, Swiggy, Dunzo, Uber Eats", "Meals", "37(1) — business deductible"],
    ["Airtel, Jio, BSNL, internet, broadband, wifi", "Internet", "37(1)"],
    ["LIC, life insurance, term plan", "Insurance-80C", "80C"],
    ["Star Health, Niva Bupa, Max Bupa, health insurance, mediclaim", "Insurance-80D", "80D"],
    ["IRCTC, Ola, Uber, Make My Trip, flight", "Travel", "37(1)"],
    ["AWS, Azure, GCP, Adobe, Notion, GitHub, Slack, software, SaaS", "Software/SaaS", "37(1)"],
    ["Office, stationery, furniture", "Office Supplies", "37(1)"],
    ["PPF, ELSS, NSC, NPS, Sukanya", "Investment-80C", "80C"],
    ["Rent, lease, co-working", "Rent", "37(1)"],
    ["CA, lawyer, consultant, professional", "Professional Fees", "37(1)"],
    ["Amazon, Flipkart, Myntra, shopping", "Shopping", "NOT deductible"],
    ["Netflix, Prime, Hotstar, gaming", "Entertainment", "NOT deductible"],
    ["Salary, payroll", "Salary Received", "NOT deductible (income)"],
    ["ATM, cash withdrawal", "ATM Withdrawal", "NOT deductible"],
    ["EMI, loan, home loan", "Loan EMI", "NOT deductible"],
    ["(no match)", "Uncategorized", "None"],
])

doc.add_paragraph()
heading3("10.1.3 Processing Pipeline")
bullet("1. Read CSV with pandas (encoding='utf-8', then 'latin1' fallback; thousands=',' to handle Indian number formats)")
bullet("2. Try comma-separated; if only 1 column, retry with tab separator")
bullet("3. Drop fully-empty rows, strip column name whitespace")
bullet("4. Detect schema → get date/narration/debit/credit column names")
bullet("5. For each row: parse date (multiple formats tried), compute amount_inr (positive=credit/in, negative=debit/out), call categorize_narration")
bullet("6. Build list of Transaction ORM objects")
bullet("7. Bulk add and commit via AsyncSessionLocal (its own session, not the request session)")
bullet("8. Return {total, credits, debits, job_id, bank_detected}")
note("The parser runs as a FastAPI BackgroundTask. It uses its own database session because the request session closes before the background task completes.")

doc.add_paragraph()
heading2("10.2 services/ocr.py — Receipt OCR Engine")

para(
    "Processes uploaded receipt images using OpenRouter's Qwen VL 72B vision-language model "
    "to extract structured financial data."
)
bullet("Input: image bytes (JPEG/PNG/WebP), user_id, financial_year")
bullet("Process: base64-encode image → POST to OpenRouter with vision model → parse JSON response")
bullet("Output: Receipt row inserted in DB")

doc.add_paragraph()
para("OCR Prompt sent to the model:", bold=True)
code_block("Extract the following from this receipt image as JSON:")
code_block("{merchant_name, amount (number), date (YYYY-MM-DD), gstin (or null),")
code_block(" gst_amount (number or 0), expense_category, is_80c (bool), is_80d (bool)}")

doc.add_paragraph()
para("Error handling strategy:", bold=True)
bullet("httpx.TimeoutException → saves placeholder receipt with 'OCR timed out' warning in response")
bullet("httpx.HTTPStatusError → logs error code, saves placeholder receipt")
bullet("JSON parse failure → _parse_json_safe strips markdown fences and retries regex extraction")
bullet("Any other exception → logs stack trace, saves placeholder receipt")
note("OCR never crashes the upload endpoint. The receipt is always saved; the OCR warning is returned to the frontend as 'ocr_warning' field.")

doc.add_paragraph()
heading2("10.3 services/google_oauth.py — Google Sign-In")
bullet("build_google_auth_url() — generates Google consent URL with scopes: openid, email, profile. access_type=offline for refresh tokens.")
bullet("exchange_code_for_tokens(code) — POST to Google token endpoint, returns {access_token, id_token, ...}")
bullet("get_google_user_info(access_token) — GET https://www.googleapis.com/oauth2/v3/userinfo")
bullet("Auth route uses this to upsert user: find by google_sub, then by email, else create new account")

doc.add_paragraph()
heading2("10.4 services/pdf_export.py — Report PDF Builder")
para(
    "Uses ReportLab Platypus framework to generate an A4 PDF with 5 sections. "
    "Returns an io.BytesIO buffer streamed directly to the client."
)
bullet("Section 1 — Income Summary: table of total income, total expenses, 80C, 80D, TDS already deducted")
bullet("Section 2 — Tax Optimization: side-by-side ITR-4 (presumptive) vs ITR-3 (actual) with recommendation and savings")
bullet("Section 3 — Audit Risk: score/100, zone (GREEN/ORANGE/RED), flagged items list")
bullet("Section 4 — Financial Health Score: composite score and tip")
bullet("Section 5 — Transaction Summary: first 20 transactions in a compact table")
note("The rupee symbol '₹' uses a Unicode font auto-detection mechanism. If DejaVuSans or NotoSans is present on the system, ₹ renders correctly. Otherwise falls back to 'INR' prefix.")

divider()
doc.add_page_break()

# ══════════════════════════════════════════════════════════════════════════════
#  SECTION 11 — API ENDPOINTS
# ══════════════════════════════════════════════════════════════════════════════

heading1("11. API Endpoints — Complete Reference")

para(
    "All endpoints are prefixed with /api. Authentication uses JWT Bearer tokens "
    "(Authorization: Bearer <access_token>). The FastAPI app is at http://localhost:8000. "
    "Swagger UI is available at /docs. All response bodies are JSON unless otherwise noted."
)

doc.add_paragraph()
heading2("11.1 Auth Endpoints (/api/auth)")

table_4col([
    ["Method + Path", "Auth?", "Request Body / Params", "Response"],
    ["POST /register", "No", "{name, email, password, user_type: freelancer|director|salaried}", "{access_token, refresh_token, token_type, user: {id, email, name, itr_form, user_type}}"],
    ["POST /login", "No", "{email, password}", "{access_token, refresh_token, token_type, user}; 401 on bad credentials"],
    ["POST /refresh", "No", "{refresh_token}", "{access_token, token_type}; validates type==refresh"],
    ["GET /me", "Yes", "—", "{id, email, name, user_type, itr_form, created_at}"],
    ["POST /logout", "Yes", "—", "{ok: true, message}; revokes access token JTI in DB"],
    ["GET /google/start", "No", "—", "{auth_url, redirect_uri}; 503 if OAuth not configured"],
    ["POST /google/callback?code=", "No", "code in query param", "{access_token, refresh_token, user, is_new_user}; upserts user by google_sub then email"],
])

doc.add_paragraph()
heading2("11.2 User Profile Endpoints (/api/users)")

table_4col([
    ["Method + Path", "Auth?", "Request Body", "Response"],
    ["GET /me", "Yes", "—", "{id, email, name, phone, user_type, itr_form, created_at}"],
    ["PUT /me", "Yes", "{name?, phone?, user_type?}", "Updated user profile; recalculates itr_form if user_type changes"],
])

doc.add_paragraph()
heading2("11.3 Transaction Endpoints (/api/transactions)")

table_4col([
    ["Method + Path", "Auth?", "Request / Params", "Response"],
    ["POST /", "Yes", "{date, narration, amount, direction: in|out, category?, deductible?, section?, financial_year?, merchant?}", "Created transaction with id; 400 if direction invalid"],
    ["GET /", "Yes", "?financial_year=&direction=&limit=200&offset=0", "{items: [...], total} — ordered by txn_date desc; max limit 500"],
    ["PATCH /{txn_id}", "Yes", "Any subset of transaction fields (all optional)", "Updated transaction; 404 if not owned"],
    ["DELETE /{txn_id}", "Yes", "—", "204 No Content; 404 if not owned"],
    ["DELETE /bulk", "Yes", "{ids: [uuid, ...]}", "{deleted: N}; silently skips unowned IDs"],
])

doc.add_paragraph()
heading2("11.4 Receipt Endpoints (/api/receipts)")
table_4col([
    ["Method + Path", "Auth?", "Params", "Response"],
    ["GET /", "Yes", "?financial_year=&limit=&offset=", "{items: [...], total}"],
    ["GET /{receipt_id}", "Yes", "—", "Single receipt; 404 if not owned"],
    ["DELETE /{receipt_id}", "Yes", "—", "204 No Content"],
])

doc.add_paragraph()
heading2("11.5 Upload Endpoints (/api/upload)")
table_4col([
    ["Method + Path", "Auth?", "Params", "Response"],
    ["POST /bank-statement", "Yes", "?financial_year=FY2025-26; multipart file", "{message, job_id, filename, financial_year, tip}; parsing in background"],
    ["POST /receipt", "Yes", "?financial_year=FY2025-26; multipart image", "{ok, message, financial_year}; OCR in background"],
])

doc.add_paragraph()
heading2("11.6 Tax Endpoints (/api/tax)")
table_4col([
    ["Method + Path", "Auth?", "Params", "Response"],
    ["GET /optimize", "Yes", "—", "{itr3: {taxable_income, tax, method}, itr4: {...}, recommendation: 'ITR-3'|'ITR-4', savings, total_income, total_expenses, deduction_80c, deduction_80d, financial_year}"],
    ["GET /audit-score", "Yes", "—", "{score: 0-100, zone: green|orange|red, flagged_items: [...], recommended_fixes: [...]}"],
    ["GET /health-score", "Yes", "—", "{score: 0-100, zone: green|orange|red, components: {...}, tip: string}"],
])
note("POST /tax/report/generate is a placeholder — NOT the real PDF route. Real PDF is GET /api/report/generate.")

doc.add_paragraph()
heading2("11.7 TDS Endpoints (/api/tds)")
table_4col([
    ["Method + Path", "Auth?", "Request", "Response"],
    ["POST /entry", "Yes", "{deductor_name, deductor_tan, amount, section: 194J|194C|192, quarter: Q1-Q4, financial_year}", "Created TDS entry"],
    ["GET /summary", "Yes", "—", "{total_tds, total_credited, by_section: {...}, by_quarter: {...}, by_deductor: [...], entries: [...]}"],
    ["GET /", "Yes", "—", "List of TDS entries ordered by credited_date desc"],
    ["DELETE /{entry_id}", "Yes", "—", "204 No Content"],
    ["POST /import", "Yes", "CSV file (Form 26AS format)", "Parses CSV, imports entries; returns {ok, imported, errors, total_rows, message}"],
])

doc.add_paragraph()
heading2("11.8 Deduction Endpoints (/api/deductions)")
table_4col([
    ["Method + Path", "Auth?", "Params", "Response"],
    ["GET /summary", "Yes", "?financial_year=", "{total_80c, total_80d, by_section: {80C: {raw, effective, limit, remaining, utilization_pct, entries:[]}, 80D: {...}}, tips: [...]}"],
    ["GET /80", "Yes", "—", "Legacy list of all 80C/80D tagged transactions"],
])

doc.add_paragraph()
heading2("11.9 GST Endpoints (/api/gst)")
table_4col([
    ["Method + Path", "Auth?", "Params", "Response"],
    ["GET /itc-summary", "Yes", "—", "{total_gst_paid, total_itc_eligible, by_rate: {5: amount, 12: amount, 18: amount, 28: amount}, receipts_count, alert: string}"],
])

doc.add_paragraph()
heading2("11.10 Advance Tax Endpoints (/api/advance-tax)")
table_4col([
    ["Method + Path", "Auth?", "Params", "Response"],
    ["GET /schedule", "Yes", "?financial_year=", "{advance_tax_required: bool, net_tax_payable, instalments: [{label, due_date, cumulative_pct, amount_due, status: overdue|due_soon|upcoming|completed}], financial_year}"],
    ["GET /due-soon", "Yes", "—", "Instalments due within 45 days or overdue"],
])

doc.add_paragraph()
heading2("11.11 Match Endpoints (/api/matches)")
table_4col([
    ["Method + Path", "Auth?", "Params", "Response"],
    ["GET /auto", "Yes", "—", "{matched_pairs: [{transaction, receipt, match_score, confidence}], unmatched_receipts: [...], unmatched_transactions: [...], summary: {total_receipts, matched, unmatched, match_rate}}"],
    ["POST /confirm", "Yes", "{transaction_id, receipt_id}", "Verifies ownership, computes match score, persists to matches table; {ok, match_id, match_score}"],
])

doc.add_paragraph()
heading2("11.12 Report Endpoint (/api/report)")
table_4col([
    ["Method + Path", "Auth?", "Params", "Response"],
    ["GET /generate", "Yes", "—", "StreamingResponse: application/pdf file named taxflow_report_{user_id}.pdf"],
])

doc.add_paragraph()
heading2("11.13 Notification Endpoint (/api/notifications)")
table_4col([
    ["Method + Path", "Auth?", "Params", "Response"],
    ["GET /", "Yes", "—", "[{title, body, severity: info|warn|critical, type, status: upcoming|overdue|active, created_at}] — dynamically generated from rules + deadlines"],
])
para("Notification sources (all computed, not stored in DB):", bold=True)
bullet("Statutory deadlines: Advance Tax Q1 (15 Jun), Q2 (15 Sep), Q3 (15 Dec), Q4 (15 Mar); GSTR-1 (20th monthly); ITR filing (31 Jul 2026)")
bullet("Form 16 reminder, tax audit deadline")
bullet("Data-driven: 80C under ₹1L (under-invested), no TDS records found, unclaimed GST ITC, no transactions uploaded yet")

doc.add_paragraph()
heading2("11.14 AI Chat Endpoint (/api/ai)")
table_4col([
    ["Method + Path", "Auth?", "Request", "Response"],
    ["POST /chat", "Yes", "{message: string, history: [{role, content}], model?: string}", "{reply: string, model: string, tokens_used: int}"],
])
para("System prompt injected context:", bold=True)
bullet("Total income (sum of 'in' transactions)")
bullet("Total deductible business expenses (sum of deductible 'out', excluding 80C/80D)")
bullet("80C deductions total (capped at ₹1.5L)")
bullet("80D deductions total (capped at ₹25K)")
bullet("Taxable income (income - expenses - 80C - 80D, floored at 0)")
bullet("Tax liability via calculate_tax()")
bullet("TDS already paid (sum of tds_amount_inr)")
bullet("GST ITC available (sum of receipt gst_amounts)")
note("503 if OPENROUTER_API_KEY not set. 504 on timeout. 502 on non-200 from OpenRouter.")

divider()
doc.add_page_break()

# ══════════════════════════════════════════════════════════════════════════════
#  SECTION 12 — AI INTEGRATION
# ══════════════════════════════════════════════════════════════════════════════

heading1("12. AI Integration — LLM & Vision Models")

heading2("12.1 OpenRouter as API Gateway")
para(
    "Both AI features route through OpenRouter (https://openrouter.ai), which provides "
    "a unified OpenAI-compatible API for hundreds of models. TaxFlow AI uses a single "
    "OPENROUTER_API_KEY for both the vision (OCR) and language (chat) models."
)

heading2("12.2 Receipt OCR — Qwen VL 72B")
bullet("Model: qwen/qwen2.5-vl-72b-instruct")
bullet("Type: Vision-Language Model (multimodal) — accepts base64-encoded images")
bullet("Prompt strategy: zero-shot JSON extraction — the model is told exactly which fields to return and in what format")
bullet("Timeout: 45 seconds (receipts can be high-resolution)")
bullet("Fallback: if OCR fails (any reason), a placeholder Receipt row is saved and the frontend receives an 'ocr_warning' message — upload never crashes")
bullet("Why Qwen VL: state-of-the-art performance on document/receipt understanding benchmarks; available on OpenRouter at competitive pricing")

heading2("12.3 AI Chat — LLaMA 3.3 70B")
bullet("Model: meta-llama/llama-3.3-70b-instruct")
bullet("Type: Instruction-following LLM")
bullet("Temperature: 0.3 (deterministic enough for financial advice, slightly creative for suggestions)")
bullet("Max tokens: 1024 per response")
bullet("Context: last 10 messages from history are sent (oldest messages dropped beyond 10)")
bullet("Why LLaMA 3.3 70B: best open-weight model for instruction following as of FY2025-26; cost-effective on OpenRouter; no usage restrictions for commercial use")
bullet("Financial context injection: before every message, a system prompt is built from the user's live DB data (income, expenses, deductions, tax liability, TDS, GST) so the model always has accurate numbers")

heading2("12.4 Privacy Considerations")
bullet("User transaction data is sent to OpenRouter for the chat feature — users should be aware in a production privacy policy")
bullet("Receipt images are sent to OpenRouter for OCR — raw image data leaves the server")
bullet("No data is permanently stored by OpenRouter (per their privacy policy)")
bullet("In production, consider: on-premise LLM (Ollama), redacting PII before sending, user consent screens")

divider()
doc.add_page_break()

# ══════════════════════════════════════════════════════════════════════════════
#  SECTION 13 — TAX BUSINESS RULES
# ══════════════════════════════════════════════════════════════════════════════

heading1("13. Tax Business Rules & Indian Tax Law (FY 2025-26)")

heading2("13.1 New Tax Regime — FY 2025-26 Slabs")
para(
    "The New Tax Regime was made the default regime from FY2023-24. For FY2025-26 "
    "(Budget announced July 2024), the slabs were revised:"
)
table_2col([
    ["Income Slab (₹)", "Tax Rate"],
    ["0 – 4,00,000", "Nil (0%)"],
    ["4,00,001 – 8,00,000", "5%"],
    ["8,00,001 – 12,00,000", "10%"],
    ["12,00,001 – 16,00,000", "15%"],
    ["16,00,001 – 20,00,000", "20%"],
    ["20,00,001 – 24,00,000", "25%"],
    ["24,00,001 and above", "30%"],
])
note("Health & Education Cess: 4% on the computed tax (multiply tax × 1.04)")

doc.add_paragraph()
heading2("13.2 Section 87A Rebate (FY 2025-26)")
para(
    "For FY2025-26, if total income does not exceed ₹12,00,000, the taxpayer gets a rebate "
    "under Section 87A equal to the tax payable. Effective result: ZERO tax for income up to ₹12L. "
    "Combined with the standard deduction of ₹75,000 for salaried persons, effective zero-tax "
    "threshold is ₹12,75,000."
)
para("TaxFlow AI implementation: if income <= 1200000, calculate_tax returns 0.0", bold=True)

doc.add_paragraph()
heading2("13.3 Section 80C Deductions")
para(
    "Maximum deduction ₹1,50,000 per year. Eligible investments:"
)
bullet("Life Insurance premiums (LIC or private insurer)")
bullet("Public Provident Fund (PPF) contributions")
bullet("ELSS (Equity Linked Savings Scheme) mutual funds")
bullet("NSC (National Savings Certificate)")
bullet("5-year bank fixed deposits")
bullet("Principal repayment of home loan")
bullet("Tuition fees for children")
bullet("NPS (National Pension System) — Tier 1")
bullet("Sukanya Samriddhi Yojana")
note("In the New Tax Regime, 80C deductions are NOT allowed (as per Income Tax Act). However, TaxFlow AI models them for ITR-3 actual expenses comparison. This is a known design choice — revisit if Old Regime is added.")

doc.add_paragraph()
heading2("13.4 Section 80D Deductions")
para("Maximum deduction ₹25,000 for self/family (₹50,000 if self is senior citizen). Eligible expenses:")
bullet("Health insurance premiums (Mediclaim) for self, spouse, children")
bullet("Preventive health check-up (up to ₹5,000 within the 80D limit)")
bullet("Health insurance for parents: additional ₹25,000 (₹50,000 if parents are senior citizens)")
note("TaxFlow AI caps 80D at ₹25,000. The ₹50,000 senior citizen limit constant is defined in deductions.py but the logic always uses ₹25,000. This is a known simplification.")

doc.add_paragraph()
heading2("13.5 Section 37(1) — Business Expenses")
para(
    "Under ITR-3, a taxpayer can deduct all genuine business expenses. These are tracked via "
    "the 'deductible' flag and section='37(1)' on transactions. Categories that map to 37(1):"
)
bullet("Internet and broadband (Airtel/Jio/BSNL)")
bullet("Meals and entertainment (Zomato/Swiggy/Dunzo)")
bullet("Travel (Uber/Ola/IRCTC/MakeMyTrip)")
bullet("Software subscriptions (AWS/Adobe/GitHub/Notion/Slack)")
bullet("Office supplies and equipment")
bullet("Professional fees (CA, lawyer, consultant payments)")
bullet("Co-working space / office rent")

doc.add_paragraph()
heading2("13.6 ITR Form Selection Logic")
table_3col([
    ["User Type (registration)", "Default itr_form", "Reasoning"],
    ["director", "ITR-3", "Company directors must file ITR-3 (business income from directorship fees/dividends)"],
    ["freelancer", "ITR-3 or ITR-4", "Can choose: ITR-4 (presumptive, simpler) or ITR-3 (actual expenses, potentially lower tax)"],
    ["salaried", "ITR-1", "Salary only → ITR-1; changes to ITR-3 if side income detected"],
])
para("TaxFlow AI's /api/tax/optimize endpoint computes BOTH ITR-3 and ITR-4 tax amounts and recommends the one with lower tax.", bold=True)

doc.add_paragraph()
heading2("13.7 ITR-4 Presumptive Scheme (Section 44ADA / 44AD)")
para(
    "Under ITR-4, professionals (Section 44ADA) and small businesses (Section 44AD) can declare "
    "50% of gross receipts as taxable income, without needing to prove actual expenses. "
    "This simplifies filing and audit risk."
)
para("TaxFlow AI implementation:", bold=True)
bullet("ITR-4 taxable income = total_income * 0.50")
bullet("ITR-4 tax = calculate_tax(itr4_taxable_income)")
bullet("ITR-3 taxable income = max(0, income - business_expenses - 80C_eff - 80D_eff)")
bullet("ITR-3 tax = calculate_tax(itr3_taxable_income)")
bullet("Recommendation: whichever gives lower tax")
bullet("Savings = abs(itr3_tax - itr4_tax)")

doc.add_paragraph()
heading2("13.8 Advance Tax — Four Installment Schedule")
para(
    "Taxpayers whose estimated tax liability exceeds ₹10,000 after TDS credit must pay advance tax "
    "in four installments to avoid interest under Sections 234B and 234C."
)
table_3col([
    ["Installment", "Due Date", "Cumulative % of Tax"],
    ["Q1", "15 June 2025", "15%"],
    ["Q2", "15 September 2025", "45%"],
    ["Q3", "15 December 2025", "75%"],
    ["Q4", "15 March 2026", "100%"],
])
para("TaxFlow AI computation:", bold=True)
bullet("Net tax payable = calculate_tax(taxable_income) - total_TDS")
bullet("If net_tax_payable > 10000: advance_tax_required = True")
bullet("Each installment amount = cumulative_pct × net_tax_payable - previously_paid")
bullet("Status: 'overdue' if due_date < today, 'due_soon' if due_date within 30 days, 'upcoming' otherwise")

doc.add_paragraph()
heading2("13.9 Audit Risk Signals")
para("The audit-score endpoint applies rule-based scoring. Higher score = higher audit risk:")
table_3col([
    ["Signal", "Points Added", "Rationale"],
    ["Single inflow > ₹50,000 (large cash-equivalent)", "+25", "Large single credits attract scrutiny under Annual Information Return"],
    ["Total deductions > 60% of gross income", "+20", "Unusually high deduction ratio is a red flag"],
    ["More than 2 deductible transactions > ₹5,000 each", "+20", "Frequent high-value deductions without receipts suggest fabrication"],
    ["Round-number transactions (divisible by ₹50,000)", "+15", "Round numbers suggest estimated/undocumented amounts"],
    ["Any single debit > ₹2,00,000", "+10", "High-value single payments may indicate unreported income"],
    ["Single income source > 80% of total", "+10", "Concentration risk — undiversified income harder to verify"],
])

divider()
doc.add_page_break()

# ══════════════════════════════════════════════════════════════════════════════
#  SECTION 14 — FRONTEND ARCHITECTURE
# ══════════════════════════════════════════════════════════════════════════════

heading1("14. Frontend Architecture")

heading2("14.1 Technology Choices")
para(
    "The frontend is a React 18 Single-Page Application (SPA) built with Vite 5. "
    "All styling is done with Tailwind CSS utility classes — no custom CSS files. "
    "React Router DOM v6 handles client-side routing with a BrowserRouter. "
    "Axios handles all HTTP calls with a request interceptor that automatically "
    "injects the JWT Bearer token from localStorage."
)

heading2("14.2 Project Structure")
code_block("frontend/src/")
code_block("  main.jsx             → React app entry point, wraps in BrowserRouter")
code_block("  App.jsx              → Route definitions (15 routes)")
code_block("  index.css            → Tailwind CSS @tailwind directives")
code_block("  components/")
code_block("    NavBar.jsx         → Navigation bar with all page links + logout")
code_block("    ScreenShell.jsx    → Layout wrapper: NavBar + max-width content area")
code_block("    ProtectedRoute.jsx → Redirects to /login if no token in localStorage")
code_block("    HealthGauge.jsx    → Financial health score visual gauge component")
code_block("    Spinner.jsx        → Loading spinner used across pages")
code_block("  pages/               → One file per page/route")
code_block("  services/api.js      → Centralized axios client with all API functions")

doc.add_paragraph()
heading2("14.3 Authentication Flow (Frontend)")
bullet("ProtectedRoute checks localStorage for 'taxflow_token'")
bullet("If missing: redirects to /login")
bullet("Login/Register pages call api.js functions → on success, token stored in localStorage")
bullet("NavBar Logout: calls POST /api/auth/logout (revokes token in DB), then removes token from localStorage, then redirects to /login")
bullet("All axios requests: interceptor reads token from localStorage, adds 'Authorization: Bearer <token>' header")

doc.add_paragraph()
heading2("14.4 API Service Layer (services/api.js)")
para("All API calls go through a centralized axios instance with:")
bullet("baseURL = '' (empty — relies on Vite proxy for /api/* forwarding)")
bullet("Request interceptor: injects Bearer token automatically")
bullet("errorMessage() helper: extracts human-readable error from axios error (detail, message, or generic fallback)")

heading2("14.5 Vite Proxy")
para(
    "In vite.config.js, all /api/* requests are proxied to the backend. "
    "In Docker: target = http://backend:8000. Locally: target = http://localhost:8000. "
    "The proxy rewrites the request so the browser sees it as same-origin — no CORS preflight."
)

divider()
doc.add_page_break()

# ══════════════════════════════════════════════════════════════════════════════
#  SECTION 15 — FRONTEND PAGES
# ══════════════════════════════════════════════════════════════════════════════

heading1("15. Frontend Pages — Feature Detail")

heading2("15.1 Landing Page (/)")
para("Dark gradient hero page for marketing. Features grid (8 banks, OCR, ITR-3 vs 4, AI Chat). CTA buttons: Get started free → /register, Sign in → /login.")

heading2("15.2 Login Page (/login)")
para("Email + password form. Calls api.login(). On success: stores token, redirects to /dashboard. Error shown inline. Link to /register.")

heading2("15.3 Register Page (/register)")
para("Name, email, password, user_type (freelancer/director/salaried) fields. Calls api.register(). Stores token on success, redirects to /dashboard.")

heading2("15.4 Onboarding Page (/onboarding)")
para("Post-registration walkthrough introducing the platform features. Guides user to upload first bank statement.")

heading2("15.5 Dashboard (/dashboard)")
para("Primary page. Shows:")
bullet("FY selector dropdown (FY2025-26, FY2024-25, FY2023-24, FY2022-23)")
bullet("Financial Health Gauge (HealthGauge component)")
bullet("3 KPI cards: Total Income, Deductible Expenses, Transaction count")
bullet("Full transaction table with pagination (20 per page), FY filter, delete per row")
bullet("Download PDF button → calls api.downloadReport()")
bullet("Upload CSV link")

heading2("15.6 Upload Page (/upload)")
para("Two upload zones: Bank Statement CSV and Receipt Image. FY selector. Calls uploadBankStatement() / uploadReceipt(). Shows processing status.")

heading2("15.7 Tax Optimizer (/tax)")
para("Shows ITR-3 vs ITR-4 comparison. Reads /api/tax/optimize. Displays: income, expenses, deductions, both taxable incomes, both tax amounts, recommendation banner with savings amount.")

heading2("15.8 Audit Risk (/audit)")
para("Shows audit risk score gauge (0-100), zone (green/orange/red), list of flagged items, and recommended fixes to reduce risk.")

heading2("15.9 TDS Tracker (/tds)")
para("Manual TDS entry form (deductor name, TAN, section, quarter, amount). Summary panel: total TDS, by-section, by-quarter breakdown. CSV import button (Form 26AS).")

heading2("15.10 GST Tracker (/gst)")
para("Shows GST ITC summary from uploaded receipts. Total GST paid, eligible ITC, breakdown by rate (5/12/18/28%). Alert if ITC unclaimed.")

heading2("15.11 Deductions (/deductions)")
para("80C and 80D progress bars showing utilization vs limit (₹1.5L and ₹25K). List of qualifying transactions per section. Savings tips.")

heading2("15.12 Advance Tax (/advance-tax)")
para("Four-installment schedule table. Shows due date, amount, cumulative %, and status (overdue/due_soon/upcoming). Due-soon alerts panel.")

heading2("15.13 Notifications (/notifications)")
para("Notification feed from /api/notifications. Color-coded by severity (critical=red, warn=orange, info=blue). Includes advance tax deadlines, filing deadline, data-driven alerts.")

heading2("15.14 Report Export (/report)")
para("PDF download page. Lists what's included in the report (income, ITR comparison, audit risk, health score, 20 transactions). Download button triggers GET /api/report/generate → saves PDF.")

heading2("15.15 AI Chat (/chat)")
para("Chat interface with message history. Sends {message, history} to /api/ai/chat. Displays AI response with model name. Shows loading state. Context-aware: the LLM knows the user's financials.")

divider()
doc.add_page_break()

# ══════════════════════════════════════════════════════════════════════════════
#  SECTION 16 — SECURITY ARCHITECTURE
# ══════════════════════════════════════════════════════════════════════════════

heading1("16. Security Architecture")

heading2("16.1 Authentication")
bullet("Mechanism: JWT (JSON Web Token) — stateless, Bearer token in Authorization header")
bullet("Algorithm: HS256 (HMAC-SHA256 with shared secret JWT_SECRET)")
bullet("Access token TTL: 15 minutes (short — reduces window for token theft)")
bullet("Refresh token TTL: 7 days (longer — used to get new access tokens without re-login)")
bullet("Every token includes a unique 'jti' (JWT ID) — enables per-token revocation")
bullet("Logout: records jti in revoked_tokens table; auth middleware checks this table on every request")

heading2("16.2 Password Security")
bullet("Algorithm: bcrypt (passlib CryptContext, 12 rounds work factor)")
bullet("Passwords are never stored in plaintext")
bullet("Time-safe comparison via passlib.verify() — prevents timing attacks")
bullet("Null password for Google OAuth users — they have no password to steal")

heading2("16.3 Rate Limiting")
bullet("Library: slowapi (FastAPI-compatible wrapper around python-limits)")
bullet("Default limit: 120 requests per minute per IP address")
bullet("Applied globally via SlowAPIMiddleware on all routes")
bullet("Returns 429 Too Many Requests when limit exceeded")

heading2("16.4 CORS Configuration")
bullet("FastAPI CORSMiddleware allows only origins listed in CORS_ORIGINS env variable")
bullet("allow_credentials=True (for Cookie-based flows if added later)")
bullet("allow_methods=['*'] and allow_headers=['*'] — broad within the origin restriction")
note("In production: restrict CORS_ORIGINS to the exact deployed frontend domain.")

heading2("16.5 Data Isolation")
bullet("Every DB query filters by user_id from the authenticated JWT")
bullet("No cross-user data leakage possible through the API layer")
bullet("No row-level security at the DB level — isolation is enforced in application code")

heading2("16.6 Production Security Gaps (known)")
bullet("JWT_SECRET should be a cryptographically random 256-bit string (not a simple phrase)")
bullet("Refresh token rotation not implemented (stolen refresh token valid for 7 days)")
bullet("No HTTPS enforcement (must be added via reverse proxy like Nginx/Caddy in production)")
bullet("No input sanitization beyond Pydantic validation (SQL injection risk minimal via SQLAlchemy parameterized queries)")

divider()
doc.add_page_break()

# ══════════════════════════════════════════════════════════════════════════════
#  SECTION 17 — FILE UPLOAD & PROCESSING
# ══════════════════════════════════════════════════════════════════════════════

heading1("17. File Upload & Processing Pipeline")

heading2("17.1 Bank Statement Upload")
table_2col([
    ["Step", "Details"],
    ["Endpoint", "POST /api/upload/bank-statement?financial_year=FY2025-26"],
    ["File format", "CSV (comma-separated, any encoding — UTF-8 or Latin-1 fallback)"],
    ["Supported banks", "HDFC, SBI, ICICI, Axis (2 formats), Kotak (2 formats), Yes Bank, IndusInd, Generic fallback"],
    ["Processing", "FastAPI BackgroundTask — returns immediately, parses in background"],
    ["Response", "{message, job_id (UUID), filename, financial_year, tip}"],
    ["Error handling", "Background failures logged — no way to query job status (no status endpoint)"],
    ["Result", "Transactions appear in /api/transactions when done — user refreshes"],
])

doc.add_paragraph()
heading2("17.2 Receipt Image Upload")
table_2col([
    ["Step", "Details"],
    ["Endpoint", "POST /api/upload/receipt?financial_year=FY2025-26"],
    ["File format", "JPEG, PNG, WebP, GIF (any format Qwen VL can handle)"],
    ["Processing", "FastAPI BackgroundTask — OCR runs async"],
    ["Response", "{ok, message, financial_year}"],
    ["OCR model", "qwen/qwen2.5-vl-72b-instruct via OpenRouter"],
    ["On success", "Receipt row saved with merchant, amount, date, gstin, gst_amount, section_80c/80d"],
    ["On failure", "Placeholder receipt saved ('Unknown' merchant, ₹0) — never crashes"],
])

heading2("17.3 Form 26AS TDS CSV Import")
para("The /api/tds/import endpoint accepts Form 26AS CSVs downloaded from the Income Tax Portal:")
bullet("Parses with pandas — flexible column detection (multiple column name variants supported)")
bullet("Maps to deductor_name, TAN, amount, section, quarter")
bullet("Validates section codes (194J, 194C, 192) and quarter codes (Q1-Q4)")
bullet("Returns {ok, imported, errors, total_rows, message}")

divider()
doc.add_page_break()

# ══════════════════════════════════════════════════════════════════════════════
#  SECTION 18 — PDF REPORT
# ══════════════════════════════════════════════════════════════════════════════

heading1("18. PDF Report Generation")

heading2("18.1 Report Contents")
para("The PDF report (GET /api/report/generate) contains five sections:")
bullet("Section 1 — Income Summary: Total income, total business expenses, 80C (effective), 80D (effective), TDS already deducted")
bullet("Section 2 — Tax Optimization: ITR-4 vs ITR-3 comparison table with taxable income, tax amount, recommendation, and savings")
bullet("Section 3 — Audit Risk: Score/100, zone (GREEN/ORANGE/RED), list of flagged items with color-coded zone")
bullet("Section 4 — Financial Health Score: Composite score, zone, and the lowest-scoring component tip")
bullet("Section 5 — Transaction Summary: First 20 transactions in a compact table (date, narration, amount, category, deductible)")

heading2("18.2 Technical Implementation")
bullet("Library: ReportLab 4.x (Platypus framework for document layout)")
bullet("Page size: A4 portrait, 2cm margins")
bullet("Styles: Dark navy (#2d3748) table headers, alternating row colors, Helvetica fonts")
bullet("Rupee symbol: auto-detects Unicode fonts (DejaVuSans/NotoSans); falls back to 'INR' prefix if not found")
bullet("Returns: io.BytesIO buffer → StreamingResponse with Content-Disposition: attachment")

heading2("18.3 Data Assembly")
para("The route assembles data from multiple DB queries:")
bullet("1. User profile (name, itr_form) from users table")
bullet("2. All transactions for FY2025-26 filtered by user_id")
bullet("3. All TDS entries for FY2025-26")
bullet("4. Runs the same audit-score and health-score logic as the respective endpoints")
bullet("5. Calls generate_tax_report_pdf() with all assembled data")

divider()
doc.add_page_break()

# ══════════════════════════════════════════════════════════════════════════════
#  SECTION 19 — KEY CONSTANTS
# ══════════════════════════════════════════════════════════════════════════════

heading1("19. Key Constants & Configuration Values")

table_2col([
    ["Constant / Value", "Where Used"],
    ["Default FY: 'FY2025-26'", "Upload endpoints, transaction queries, deductions, advance tax, multiple routes"],
    ["Transaction list default limit: 200", "GET /api/transactions default"],
    ["Transaction list max limit: 500", "GET /api/transactions enforced cap"],
    ["80C cap: ₹1,50,000 per year", "tax/optimize, deductions/summary, ai_chat, advance_tax"],
    ["80D cap: ₹25,000 per year", "deductions/summary, ai_chat, advance_tax"],
    ["Presumptive income rate (ITR-4): 50%", "tax/optimize, report/generate"],
    ["Advance tax threshold: ₹10,000", "advance_tax.py"],
    ["Advance tax Q1 due: 15 June 2025", "advance_tax.py, notifications.py"],
    ["Advance tax Q2 due: 15 September 2025", "advance_tax.py, notifications.py"],
    ["Advance tax Q3 due: 15 December 2025", "advance_tax.py, notifications.py"],
    ["Advance tax Q4 due: 15 March 2026", "advance_tax.py, notifications.py"],
    ["ITR filing deadline: 31 July 2026", "notifications.py"],
    ["Receipt-to-transaction date window: ±3 days", "matches.py auto-match algorithm"],
    ["Receipt-to-transaction amount tolerance: 2%", "matches.py auto-match algorithm"],
    ["Access token TTL: 15 minutes", "utils/security.py create_access_token"],
    ["Refresh token TTL: 7 days", "utils/security.py create_refresh_token"],
    ["OCR request timeout: 45 seconds", "services/ocr.py httpx timeout"],
    ["AI chat max history: last 10 messages", "routes/ai_chat.py"],
    ["AI chat max tokens: 1024", "routes/ai_chat.py"],
    ["AI chat temperature: 0.3", "routes/ai_chat.py"],
    ["PDF transaction rows: first 20 only", "services/pdf_export.py"],
    ["Rate limit: 120 requests/minute/IP", "main.py slowapi"],
    ["Health score deduction_coverage weight: 30%", "routes/tax.py health_score"],
    ["Health score audit_risk_inverted weight: 25%", "routes/tax.py health_score"],
    ["Health score 80c_utilization weight: 20%", "routes/tax.py health_score"],
    ["Health score advance_tax/TDS weight: 15%", "routes/tax.py health_score"],
    ["Health score GST ITC weight: 5%", "routes/tax.py health_score"],
    ["Audit risk: green ≤40, orange ≤70, red >70", "routes/tax.py audit_score"],
    ["Health score: green ≥70, orange ≥40, red <40", "routes/tax.py health_score"],
])

divider()
doc.add_page_break()

# ══════════════════════════════════════════════════════════════════════════════
#  SECTION 20 — KNOWN ISSUES (PRE-SESSION)
# ══════════════════════════════════════════════════════════════════════════════

heading1("20. Known Issues & Technical Debt (Pre-Session State)")

para(
    "The following 21 issues were identified during the project analysis and fixed in the "
    "June 2026 development session. They are documented here as historical record of the "
    "technical debt that existed before that session."
)

doc.add_paragraph()
heading2("20.1 Schema & Database Issues")
bullet("Issue 1: Alembic migration 0001_initial.py did not match ORM models for 5 tables (deductions_80, gst_credits, matches, notifications, tax_reports). ORM inserts into these tables would have failed at runtime.")
bullet("Issue 2: No migration existed for the revoked_tokens table (needed for JWT logout/revocation).")
bullet("Issue 3: Duplicate model file — models/users.py and models/user.py both existed, causing confusion about which was authoritative.")
bullet("Issue 4: 5 models (Deduction80, GSTCredit, Match, Notification, TaxReport) were never written to by any route — features were computed dynamically without persistence.")
bullet("Issue 5: No foreign keys or DB-level referential integrity — all enforced only in application code.")
bullet("Issue 6: Empty legacy directories: backend/models/, backend/routes/, backend/services/, backend/utils/ (all just __init__.py with no content).")

heading2("20.2 API Stubs & Unimplemented Features")
bullet("Issue 7: POST /api/tds/import was a stub — it described what it would do but didn't actually parse or import any CSV data.")
bullet("Issue 8: POST /api/matches/{match_id}/confirm was a no-op — it returned a success message but did not write anything to the database.")
bullet("Issue 9: GET/PUT /api/users/me were placeholder stubs returning hardcoded placeholder responses.")
bullet("Issue 10: POST /api/tax/report/generate was a placeholder that returned a stub message, not a PDF.")
bullet("Issue 11: No PATCH (edit) endpoint for transactions — only create and delete.")
bullet("Issue 12: No bulk delete endpoint for transactions.")

heading2("20.3 Frontend Issues")
bullet("Issue 13: Four pages existed in frontend/src/pages/ but were never routed in App.jsx: Landing.jsx, Onboarding.jsx, 80CTracker.jsx, ReportExport.jsx.")
bullet("Issue 14: No pagination in the Dashboard transaction table — limit/offset supported by API but frontend hardcoded limit=200.")
bullet("Issue 15: NavBar logout only cleared localStorage but did NOT call the backend logout endpoint (token remained valid until expiry).")
bullet("Issue 16: api.js was missing logout(), editTransaction(), bulkDeleteTransactions(), getProfile(), updateProfile() functions.")

heading2("20.4 Logic & Consistency Issues")
bullet("Issue 17: Duplicate calculate_tax function — existed in both routes/tax.py and utils/tax_calc.py with potential to diverge.")
bullet("Issue 18: Expense double-count bug — in ai_chat.py and advance_tax.py, 80C/80D transactions (LIC premiums, PPF) were counted BOTH as business expenses AND as 80C/80D deductions, causing lower taxable income than correct.")
bullet("Issue 19: jwt_access_token_expires_minutes setting existed in pydantic Settings but was not used — create_access_token() hardcoded 15 minutes.")
bullet("Issue 20: OCR service swallowed all exceptions silently with no structured error reporting — timeouts and API errors produced identical placeholder receipts with no diagnostic information returned to frontend.")

heading2("20.5 Production Readiness")
bullet("Issue 21: No rate limiting on any endpoint — application vulnerable to brute-force and resource exhaustion attacks.")

divider()
doc.add_page_break()

# ══════════════════════════════════════════════════════════════════════════════
#  SECTION 21 — DEVELOPMENT WORKFLOW
# ══════════════════════════════════════════════════════════════════════════════

heading1("21. Development Workflow")

heading2("21.1 Local Setup")
code_block("git clone <repo>")
code_block("cp .env.example .env")
code_block("# Edit .env: set JWT_SECRET and OPENROUTER_API_KEY")
code_block("docker compose up --build")
code_block("# Backend: http://localhost:8000 | Frontend: http://localhost:5173")

heading2("21.2 Backend Development (without Docker)")
code_block("cd backend")
code_block("python -m venv venv && source venv/bin/activate  # or venv\\Scripts\\activate on Windows")
code_block("pip install -r ../requirements.txt")
code_block("# Set DATABASE_URL in .env pointing to local Postgres")
code_block("alembic upgrade head")
code_block("uvicorn app.main:app --reload --port 8000")

heading2("21.3 Running Tests")
code_block("cd backend")
code_block("pytest tests/          # runs all unit tests (no DB needed for tax_calc and security tests)")
code_block("pytest tests/test_tax_calc.py -v    # specific test file")

heading2("21.4 Creating New Alembic Migrations")
code_block("cd backend")
code_block("alembic revision -m 'describe_the_change'")
code_block("# Edit the generated file in alembic/versions/")
code_block("alembic upgrade head   # apply")
code_block("alembic downgrade -1   # rollback one step")

heading2("21.5 Adding a New API Route")
bullet("1. Create routes/new_feature.py with an APIRouter")
bullet("2. Add Pydantic request/response schemas in the route file (or models/schemas.py)")
bullet("3. Import and include the router in routes/__init__.py")
bullet("4. The prefix is set in routes/__init__.py: api_router.include_router(new_router, prefix='/new-feature')")
bullet("5. Add corresponding function in frontend/src/services/api.js")
bullet("6. Create or update the relevant frontend page")

heading2("21.6 Test Files & Fixtures")
bullet("create_test_files.py — generates test_bank.csv (sample HDFC format) and test_receipt.jpg")
bullet("test_full_system.py — end-to-end integration script: register → login → upload → parse → list → chat → report")
bullet("test_upload.py — upload-only demo script")
bullet("backend/tests/ — pytest unit tests (tax_calc, parser, security)")

divider()
doc.add_page_break()

# ══════════════════════════════════════════════════════════════════════════════
#  SECTION 22 — GLOSSARY
# ══════════════════════════════════════════════════════════════════════════════

heading1("22. Glossary")

table_2col([
    ["Term", "Definition"],
    ["87A Rebate", "Section 87A of Income Tax Act: if total income ≤ ₹12L (FY2025-26), entire tax liability is rebated to zero"],
    ["80C", "Section 80C: deductions for investments (LIC, PPF, ELSS, NSC, etc.) up to ₹1.5L — not applicable in New Regime but tracked for reference"],
    ["80D", "Section 80D: deductions for health insurance premiums up to ₹25,000 (₹50,000 for senior citizens)"],
    ["37(1)", "Section 37(1): business expenses deductible under ITR-3 — any expense wholly for business purposes"],
    ["Advance Tax", "Tax paid in advance during the financial year in 4 installments (Jun/Sep/Dec/Mar) when estimated liability >₹10,000"],
    ["Alembic", "Python database migration tool for SQLAlchemy — manages schema version history"],
    ["asyncpg", "Asynchronous PostgreSQL driver for Python — used with SQLAlchemy 2.0 async engine"],
    ["BackgroundTask", "FastAPI feature for running code after sending an HTTP response — used for CSV parsing and OCR"],
    ["Cess", "Health & Education Cess: 4% surcharge on income tax — applied on top of all tax computations"],
    ["Director", "Company director who receives director remuneration/salary — must file ITR-3"],
    ["FastAPI", "Modern Python HTTP framework based on Starlette — auto-generates OpenAPI docs, supports async"],
    ["Form 26AS", "Annual Information Statement from Income Tax portal — shows TDS deducted, advance tax paid, high-value transactions"],
    ["Form 16", "Certificate issued by employer showing salary paid and TDS deducted — proof of employment income"],
    ["FY", "Financial Year — in India, runs April 1 to March 31. FY2025-26 = April 2025 to March 2026"],
    ["GST", "Goods and Services Tax — indirect tax in India. Rate slabs: 5%, 12%, 18%, 28%"],
    ["GSTIN", "GST Identification Number — 15-digit unique ID assigned to businesses registered under GST"],
    ["ITC", "Input Tax Credit — GST paid on business purchases that can be offset against GST collected on sales"],
    ["ITR-1 (Sahaj)", "Simplest ITR form for salaried individuals with income from salary, one house property, and other sources"],
    ["ITR-3", "Income Tax Return form for individuals with income from business/profession — actual expense method"],
    ["ITR-4 (Sugam)", "ITR form for presumptive taxation — declares 50% of professional receipts as taxable income"],
    ["JTI / jti", "JWT ID — a unique UUID embedded in every JWT token, enabling per-token revocation via the revoked_tokens table"],
    ["New Regime", "Optional (now default) tax regime from FY2020-21 — lower rates, fewer deductions allowed"],
    ["OCR", "Optical Character Recognition — extracting text/data from images; TaxFlow AI uses Qwen VL 72B for receipt OCR"],
    ["OpenRouter", "API gateway for LLM models — unified endpoint for 100+ models including LLaMA and Qwen VL"],
    ["Pydantic", "Python data validation library — used for all request/response schemas and settings management"],
    ["ReportLab", "Python PDF generation library — used to build the downloadable tax summary report"],
    ["Section 44ADA", "Presumptive taxation for professionals (doctors, CA, engineers, etc.) — 50% of receipts declared as income"],
    ["Section 44AD", "Presumptive taxation for small businesses — 8% of turnover (6% for digital receipts) declared as income"],
    ["slowapi", "Rate limiting library for FastAPI — wraps python-limits to enforce per-IP request throttling"],
    ["SQLAlchemy 2.0", "Python ORM — version 2.0 introduced native async support via async_sessionmaker"],
    ["TAN", "Tax Deduction Account Number — 10-digit alphanumeric ID of the entity deducting TDS"],
    ["TDS", "Tax Deducted at Source — tax deducted by payer before crediting payment to receiver; recorded in Form 26AS"],
    ["Uvicorn", "ASGI server for Python — runs FastAPI in production; 'standard' extras add HTTP/2 and WebSocket support"],
    ["Vite", "Next-generation build tool for frontend — handles HMR (Hot Module Replacement) and bundling"],
])

doc.add_page_break()

# ── Final page ─────────────────────────────────────────────────────────────────
doc.add_paragraph()
doc.add_paragraph()
doc.add_paragraph()
end_p = doc.add_paragraph()
end_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
er = end_p.add_run("— End of TaxFlow AI Project Bible —")
er.bold = True
er.font.color.rgb = RGBColor(0x37, 0x47, 0x51)
er.font.size = Pt(14)

note_p = doc.add_paragraph()
note_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
nr = note_p.add_run(
    "This document covers the project state as of June 2026.\n"
    "For live code, refer to the repository. For session-specific changes, see PROJECT_DETAILS.md."
)
nr.font.size = Pt(10)
nr.italic = True
nr.font.color.rgb = RGBColor(0x88, 0x88, 0x88)

# ── Save ────────────────────────────────────────────────────────────────────────
output_path = "TaxFlow_AI_Bible.docx"
doc.save(output_path)
print(f"\nDone! Document saved: {output_path}")
print(f"  Open with Microsoft Word or LibreOffice Writer.")
