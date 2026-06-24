"""Unit tests for bank CSV parser and narration categorizer — no DB required."""
import io
import pytest
import pandas as pd

from app.services.parser import categorize_narration, _detect_schema, _to_float, _to_date


# ── categorize_narration ──────────────────────────────────────────────────────

def test_category_zomato():
    cat, deductible, section = categorize_narration("UPI/ZOMATO INDIA PVT LTD")
    assert cat == "Meals"
    assert deductible is True
    assert section == "37(1)"


def test_category_airtel():
    cat, deductible, section = categorize_narration("AIRTEL BROADBAND PAYMENT")
    assert cat == "Internet"
    assert deductible is True


def test_category_lic():
    cat, deductible, section = categorize_narration("LIC PREMIUM PAYMENT")
    assert cat == "Insurance-80C"
    assert section == "80C"


def test_category_health_insurance():
    cat, deductible, section = categorize_narration("STAR HEALTH INSURANCE PREMIUM")
    assert cat == "Insurance-80D"
    assert section == "80D"


def test_category_ppf():
    cat, deductible, section = categorize_narration("PPF CONTRIBUTION HDFC")
    assert section == "80C"
    assert deductible is True


def test_category_amazon_not_deductible():
    cat, deductible, section = categorize_narration("AMAZON PAYMENT")
    assert deductible is False
    assert section is None


def test_category_netflix_not_deductible():
    cat, deductible, section = categorize_narration("NETFLIX SUBSCRIPTION")
    assert deductible is False


def test_category_unknown():
    cat, deductible, section = categorize_narration("RANDOM PAYMENT XYZ123")
    assert cat == "Uncategorized"
    assert deductible is False


def test_category_empty_string():
    cat, deductible, section = categorize_narration("")
    assert cat == "Uncategorized"


# ── _to_float ────────────────────────────────────────────────────────────────

def test_to_float_plain():
    assert _to_float("1000.50") == 1000.50


def test_to_float_with_commas():
    assert _to_float("1,00,000") == 100000.0


def test_to_float_with_rupee():
    assert _to_float("₹5,000") == 5000.0


def test_to_float_none():
    assert _to_float(None) == 0.0


def test_to_float_nan():
    import math
    assert _to_float(float("nan")) == 0.0


def test_to_float_invalid_string():
    assert _to_float("N/A") == 0.0


# ── _detect_schema ────────────────────────────────────────────────────────────

def _make_df(cols):
    return pd.DataFrame(columns=cols)


def test_detect_hdfc():
    df = _make_df(["Date", "Narration", "Withdrawal Amt.", "Deposit Amt.", "Balance"])
    schema = _detect_schema(df)
    assert schema["bank"] == "HDFC"


def test_detect_sbi():
    df = _make_df(["Txn Date", "Description", "Debit", "Credit", "Balance"])
    schema = _detect_schema(df)
    assert schema["bank"] == "SBI"


def test_detect_icici():
    df = _make_df(["Transaction Date", "Transaction Remarks", "Amount (INR)", "Type (Dr/Cr)"])
    schema = _detect_schema(df)
    assert schema["bank"] == "ICICI"


def test_detect_axis():
    df = _make_df(["Tran Date", "PARTICULARS", "DR", "CR"])
    schema = _detect_schema(df)
    assert schema["bank"] == "AXIS"


def test_detect_generic_fallback():
    df = _make_df(["txn_date", "narration_text", "amount"])
    schema = _detect_schema(df)
    assert schema["bank"] == "GENERIC"
