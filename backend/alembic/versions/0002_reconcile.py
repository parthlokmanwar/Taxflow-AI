"""Reconcile ORM models with initial migration — fix schema drift in 5 tables.

Revision ID: 0002_reconcile
Revises: 0001_initial
Create Date: 2026-06-24

Tables fixed:
  deductions_80   — rename description→instrument, add paid_date, proof_url
  gst_credits     — full redesign to match GSTCredit model
  matches         — add match_score column
  notifications   — rename message→body, add severity
  tax_reports     — full redesign to match TaxReport model
"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "0002_reconcile"
down_revision: Union[str, None] = "0001_initial"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # ── deductions_80 ──────────────────────────────────────────────────────────
    # rename description → instrument
    op.alter_column("deductions_80", "description", new_column_name="instrument")
    # add paid_date and proof_url (nullable so existing rows aren't affected)
    op.add_column("deductions_80", sa.Column("paid_date", sa.Date(), nullable=True))
    op.add_column("deductions_80", sa.Column("proof_url", sa.String(1000), nullable=True))
    # financial_year column stays (kept for backward compat; model ignores it)

    # ── gst_credits ────────────────────────────────────────────────────────────
    # Drop old columns that don't exist in the model
    op.drop_column("gst_credits", "receipt_id")
    op.drop_column("gst_credits", "gstin")
    op.drop_column("gst_credits", "itc_amount")
    op.drop_column("gst_credits", "gst_rate")
    op.drop_column("gst_credits", "period")
    op.drop_column("gst_credits", "claimed")
    # Add model columns
    op.add_column("gst_credits", sa.Column("invoice_date", sa.Date(), nullable=True))
    op.add_column("gst_credits", sa.Column("vendor_gstin", sa.String(20), nullable=True))
    op.add_column("gst_credits", sa.Column("invoice_number", sa.String(50), nullable=True))
    op.add_column("gst_credits", sa.Column("taxable_value_inr", sa.Numeric(14, 2), nullable=False, server_default="0"))
    op.add_column("gst_credits", sa.Column("gst_amount_inr", sa.Numeric(14, 2), nullable=False, server_default="0"))
    op.add_column("gst_credits", sa.Column("itc_eligible", sa.String(10), nullable=False, server_default="yes"))
    op.create_index("ix_gst_credits_invoice_date", "gst_credits", ["invoice_date"])

    # ── matches ────────────────────────────────────────────────────────────────
    op.add_column("matches", sa.Column("match_score", sa.Numeric(5, 4), nullable=False, server_default="0.0000"))
    op.create_index("ix_matches_transaction_id", "matches", ["transaction_id"])
    op.create_index("ix_matches_receipt_id", "matches", ["receipt_id"])

    # ── notifications ──────────────────────────────────────────────────────────
    # rename message → body
    op.alter_column("notifications", "message", new_column_name="body")
    op.add_column("notifications", sa.Column("severity", sa.String(20), nullable=False, server_default="info"))
    # category column stays as nullable extra

    # ── tax_reports ────────────────────────────────────────────────────────────
    # Drop old columns
    op.drop_column("tax_reports", "total_income")
    op.drop_column("tax_reports", "total_deductions")
    op.drop_column("tax_reports", "taxable_income")
    op.drop_column("tax_reports", "tax_liability")
    op.drop_column("tax_reports", "recommendation")
    op.drop_column("tax_reports", "report_json")
    # Add model columns
    op.add_column("tax_reports", sa.Column("regime", sa.String(20), nullable=False, server_default="new"))
    op.add_column("tax_reports", sa.Column("taxable_income_inr", sa.Numeric(14, 2), nullable=False, server_default="0"))
    op.add_column("tax_reports", sa.Column("tax_liability_inr", sa.Numeric(14, 2), nullable=False, server_default="0"))
    op.add_column("tax_reports", sa.Column("tds_credit_inr", sa.Numeric(14, 2), nullable=False, server_default="0"))
    op.add_column("tax_reports", sa.Column("advance_tax_paid_inr", sa.Numeric(14, 2), nullable=False, server_default="0"))
    op.add_column("tax_reports", sa.Column("refund_or_payable_inr", sa.Numeric(14, 2), nullable=False, server_default="0"))
    op.add_column("tax_reports", sa.Column("report_url", sa.String(1000), nullable=True))
    # rename created_at → generated_at
    op.alter_column("tax_reports", "created_at", new_column_name="generated_at")


def downgrade() -> None:
    # Revert tax_reports
    op.alter_column("tax_reports", "generated_at", new_column_name="created_at")
    op.drop_column("tax_reports", "report_url")
    op.drop_column("tax_reports", "refund_or_payable_inr")
    op.drop_column("tax_reports", "advance_tax_paid_inr")
    op.drop_column("tax_reports", "tds_credit_inr")
    op.drop_column("tax_reports", "tax_liability_inr")
    op.drop_column("tax_reports", "taxable_income_inr")
    op.drop_column("tax_reports", "regime")
    op.add_column("tax_reports", sa.Column("total_income", sa.Numeric(16, 2), nullable=True))
    op.add_column("tax_reports", sa.Column("total_deductions", sa.Numeric(16, 2), nullable=True))
    op.add_column("tax_reports", sa.Column("taxable_income", sa.Numeric(16, 2), nullable=True))
    op.add_column("tax_reports", sa.Column("tax_liability", sa.Numeric(16, 2), nullable=True))
    op.add_column("tax_reports", sa.Column("recommendation", sa.String(20), nullable=True))
    op.add_column("tax_reports", sa.Column("report_json", sa.Text(), nullable=True))

    # Revert notifications
    op.drop_column("notifications", "severity")
    op.alter_column("notifications", "body", new_column_name="message")

    # Revert matches
    op.drop_index("ix_matches_receipt_id", "matches")
    op.drop_index("ix_matches_transaction_id", "matches")
    op.drop_column("matches", "match_score")

    # Revert gst_credits
    op.drop_index("ix_gst_credits_invoice_date", "gst_credits")
    op.drop_column("gst_credits", "itc_eligible")
    op.drop_column("gst_credits", "gst_amount_inr")
    op.drop_column("gst_credits", "taxable_value_inr")
    op.drop_column("gst_credits", "invoice_number")
    op.drop_column("gst_credits", "vendor_gstin")
    op.drop_column("gst_credits", "invoice_date")
    op.add_column("gst_credits", sa.Column("receipt_id", postgresql.UUID(as_uuid=True), nullable=True))
    op.add_column("gst_credits", sa.Column("gstin", sa.String(20), nullable=True))
    op.add_column("gst_credits", sa.Column("itc_amount", sa.Numeric(14, 2), nullable=False, server_default="0"))
    op.add_column("gst_credits", sa.Column("gst_rate", sa.String(10), nullable=True))
    op.add_column("gst_credits", sa.Column("period", sa.String(10), nullable=True))
    op.add_column("gst_credits", sa.Column("claimed", sa.Boolean(), server_default="false"))

    # Revert deductions_80
    op.drop_column("deductions_80", "proof_url")
    op.drop_column("deductions_80", "paid_date")
    op.alter_column("deductions_80", "instrument", new_column_name="description")
