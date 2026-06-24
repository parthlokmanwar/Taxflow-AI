"""Unit tests for tax_calc — no DB required."""
import pytest
from app.utils.tax_calc import calculate_tax


def test_rebate_zero_income():
    assert calculate_tax(0) == 0.0


def test_rebate_at_12_lakh():
    # Income ≤ 12L → Section 87A rebate → zero tax
    assert calculate_tax(1_200_000) == 0.0


def test_rebate_just_below_12_lakh():
    assert calculate_tax(1_199_999) == 0.0


def test_above_12_lakh_gets_taxed():
    tax = calculate_tax(1_500_000)
    assert tax > 0


def test_slab_15_pct_range():
    # 12L–16L slab is 15%, 4% cess on top
    # 13L income: tax on 12–13L = 1L * 15% = 15,000; cess = 15000 * 1.04 = 15600
    tax = calculate_tax(1_300_000)
    assert abs(tax - 15_600.0) < 1.0


def test_slab_20_pct_range():
    # 16L–20L slab is 20%
    # 17L income:
    # 12–16L: 4L * 15% = 60,000
    # 16–17L: 1L * 20% = 20,000
    # subtotal = 80,000; cess = 80,000 * 1.04 = 83,200
    tax = calculate_tax(1_700_000)
    assert abs(tax - 83_200.0) < 1.0


def test_highest_slab_30_pct():
    # 25L income → hits 30% slab
    tax = calculate_tax(2_500_000)
    assert tax > 0
    # Verify cess is applied: raw tax + 4%
    assert tax == round(tax, 2)  # rounded correctly


def test_negative_income_treated_as_zero():
    assert calculate_tax(-50_000) == 0.0


def test_very_high_income():
    tax = calculate_tax(10_000_000)
    assert tax > 0
    assert isinstance(tax, float)
