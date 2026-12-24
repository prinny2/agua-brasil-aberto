"""Standalone ion charge-balance auditor and calculated-sodium detector.

Flags two recurring pitfalls in legacy oil-well water chemistry reports:
1. Charge-balance error > 5% (likely OCR error, missing ion, or bad sample).
2. Charge-balance error <= 0.1% across legacy sheets (strong indicator that Na
   was calculated by difference rather than analytically measured).
3. Elevated K/Na molar ratio (> 0.10 meq/L), flagging possible KCl drilling mud.

License: GNU AGPL-3.0-only (ResonAnza Open Science).
"""

from __future__ import annotations

from dataclasses import dataclass

# Equivalent weights (g/eq = atomic_mass / |charge|)
EQ_WEIGHTS = {
    "Na": 22.98977 / 1.0,
    "K": 39.0983 / 1.0,
    "Ca": 40.078 / 2.0,
    "Mg": 24.305 / 2.0,
    "Cl": 35.453 / 1.0,
    "HCO3": 61.0168 / 1.0,
    "CO3": 60.0089 / 2.0,
    "SO4": 96.0626 / 2.0,
}

CATIONS = ("Na", "K", "Ca", "Mg")
ANIONS = ("Cl", "HCO3", "CO3", "SO4")


@dataclass(frozen=True)
class BalanceAuditResult:
    cations_meq_l: float
    anions_meq_l: float
    charge_balance_error_pct: float
    passes_5pct: bool
    suspected_calculated_na: bool
    k_na_meq_ratio: float | None
    suspected_kcl_mud: bool


def mg_l_to_meq_l(ion: str, mg_l: float) -> float:
    if ion not in EQ_WEIGHTS:
        raise ValueError(f"Unsupported ion: {ion}")
    if mg_l < 0:
        raise ValueError(f"Negative concentration for {ion}: {mg_l}")
    return mg_l / EQ_WEIGHTS[ion]


def audit_water_analysis(ions_mg_l: dict[str, float]) -> BalanceAuditResult:
    """Compute meq/L charge balance and diagnostic quality flags."""
    meq = {ion: mg_l_to_meq_l(ion, float(ions_mg_l.get(ion, 0.0) or 0.0)) for ion in EQ_WEIGHTS}
    cat = sum(meq[i] for i in CATIONS)
    ani = sum(meq[i] for i in ANIONS)
    denom = cat + ani
    if denom == 0:
        raise ValueError("Total ion concentration cannot be zero.")
    err_pct = 100.0 * abs(cat - ani) / denom
    passes_5 = err_pct <= 5.0
    calc_na = passes_5 and err_pct <= 0.1
    k_na = (meq["K"] / meq["Na"]) if meq["Na"] > 0 else None
    kcl_flag = bool(k_na is not None and k_na > 0.10)
    return BalanceAuditResult(
        cations_meq_l=round(cat, 4),
        anions_meq_l=round(ani, 4),
        charge_balance_error_pct=round(err_pct, 4),
        passes_5pct=passes_5,
        suspected_calculated_na=calc_na,
        k_na_meq_ratio=round(k_na, 4) if k_na is not None else None,
        suspected_kcl_mud=kcl_flag,
    )
