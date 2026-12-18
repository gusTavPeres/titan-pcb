"""PPM-XTAL Calculator."""

from __future__ import annotations


def xtal_capacitors(
    load_pf: float,
    stray_pf: float,
    c1_pf: float,
    c2_pf: float,
) -> dict[str, float]:
    """Calcula a capacitância vista pelo cristal e a regra prática C1=C2."""
    based = (c1_pf * c2_pf / (c1_pf + c2_pf)) + stray_pf if (c1_pf + c2_pf) else stray_pf
    rule = 2.0 * (load_pf - stray_pf)
    return {"based_on_c1_c2_pf": based, "rule_of_thumb_pf": rule}


def ppm_to_hertz(center_hz: float, ppm: float) -> dict[str, float]:
    if ppm <= 0:
        # Saturn: "PPM Value cannot be less than or equal to zero."
        raise ValueError("PPM deve ser maior que zero")
    variation = center_hz * ppm * 1e-6
    return {
        "variation_hz": variation,
        "max_hz": center_hz + variation,
        "min_hz": center_hz - variation,
    }


def hertz_to_ppm(center_hz: float, max_hz: float) -> dict[str, float]:
    variation = max_hz - center_hz
    ppm = (variation / center_hz) * 1e6
    return {"variation_hz": variation, "ppm": ppm}
