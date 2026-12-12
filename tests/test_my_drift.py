import pytest

from lab.drift import drift_level, psi


def test_psi_is_zero_for_equal_distributions():
    distribution = {"giao_tre": 0.6, "khac": 0.4}
    assert psi(distribution, distribution) == pytest.approx(0.0)


def test_psi_handles_missing_categories_and_classifies_shift():
    value = psi({"giao_tre": 1.0}, {"khac": 1.0})
    assert value > 0.2
    assert drift_level(value) == "drift"
