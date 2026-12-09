"""Tests for src.apa (APA display formatting)."""

import pytest

from src import apa


@pytest.mark.parametrize(
    "p, expected",
    [
        (0.0004, "< .001"),
        (0.0009999, "< .001"),
        (0.001, ".001"),
        (0.0039, ".004"),
        (0.0500, ".050"),
        (0.5, ".500"),
        (0.0123, ".012"),
        (0.9996, "> .999"),
    ],
)
def test_format_p(p, expected):
    assert apa.format_p(p) == expected


def test_format_p_never_zero():
    for p in (0.0, 1e-12, 0.00049, 0.000999):
        assert apa.format_p(p) == "< .001"
        assert ".000" not in apa.format_p_text(p)


def test_format_p_text():
    assert apa.format_p_text(0.0004) == "p < .001"
    assert apa.format_p_text(0.0039) == "p = .004"


def test_format_t_and_minus_sign():
    assert apa.format_t(3.506, 13) == "t(13) = 3.51"
    assert apa.format_t(-2.2, 16.0) == "t(16) = −2.20"
    assert "-" not in apa.format_t(-2.2, 16)


def test_format_number():
    assert apa.format_number(0.5704) == "0.57"
    assert apa.format_number(-0.26) == "−0.26"
    assert apa.format_number(-0.001) == "0.00"  # no "−0.00"
    assert apa.format_number(1.687, 3) == "1.687"


def test_format_ci_mean_alpha():
    assert apa.format_ci(0.236, 0.904) == "95% CI [0.24, 0.90]"
    assert apa.format_ci(-0.1, 0.5) == "95% CI [−0.10, 0.50]"
    assert apa.format_mean(0.5704) == "M = 0.57 dB"
    assert apa.format_alpha(0.05) == ".05"
    assert apa.format_test(3.506, 13, 0.0039) == "t(13) = 3.51, p = .004"
