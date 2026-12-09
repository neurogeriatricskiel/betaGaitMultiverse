"""APA-style number formatting for display text (figure annotations, manuscript tables, reports).

Display only: these functions return strings and never change a value. Raw numeric outputs
(TSV, JSON, npz) keep full precision and do not use this module.

Rules (APA 7):
- p: three decimals without a leading zero ("= .004"); "< .001" below .001; never ".000".
  A p that would round to 1.000 is written "> .999".
- Test statistics and effects: two decimals, leading zero kept (values can exceed 1);
  df as an integer.
- Confidence intervals: "95% CI [0.24, 0.90]".
- Negative numbers use the minus sign U+2212 (display text only); no plus sign for positive numbers.
"""

MINUS = "−"


def format_number(x: float, decimals: int = 2) -> str:
    """Return ``x`` rounded to ``decimals`` with a leading zero and U+2212 for negative values.

    A value that rounds to zero is written without a sign ("0.00", never "−0.00").
    """
    s = f"{abs(x):.{decimals}f}"
    return (MINUS if x < 0 and float(s) != 0 else "") + s


def format_p(p: float) -> str:
    """Return the p value part, e.g. "< .001", ".004", ".050", ".500".

    Parameters
    ----------
    p : float
        p value in [0, 1].

    Returns
    -------
    str
        "< .001" if p < .001, "> .999" if p would round to 1.000, else three decimals
        without the leading zero.
    """
    if p < 0.001:
        return "< .001"
    s = f"{p:.3f}"
    if s == "1.000":
        return "> .999"
    return s[1:] if s.startswith("0") else s


def format_p_text(p: float) -> str:
    """Return "p < .001" or "p = .004" (relation included)."""
    v = format_p(p)
    return f"p {v}" if v[0] in "<>" else f"p = {v}"


def format_alpha(alpha: float) -> str:
    """Return a significance level without a leading zero, e.g. 0.05 -> ".05"."""
    s = f"{alpha:g}"
    return s[1:] if s.startswith("0.") else s


def format_t(t: float, df: int) -> str:
    """Return "t(14) = 3.51" (two decimals, integer df, U+2212 for negative t)."""
    return f"t({int(df)}) = {format_number(t, 2)}"


def format_ci(lo: float, hi: float, level: int = 95, decimals: int = 2) -> str:
    """Return "95% CI [0.24, 0.90]"."""
    return f"{level}% CI [{format_number(lo, decimals)}, {format_number(hi, decimals)}]"


def format_mean(m: float, unit: str = "dB", decimals: int = 2) -> str:
    """Return "M = 0.57 dB"."""
    return f"M = {format_number(m, decimals)}" + (f" {unit}" if unit else "")


def format_test(t: float, df: int, p: float) -> str:
    """Return "t(13) = 3.51, p = .004"."""
    return f"{format_t(t, df)}, {format_p_text(p)}"
