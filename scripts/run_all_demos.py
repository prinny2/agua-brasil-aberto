"""Isolated reproducible demonstrations for Agua Brasil Aberto.

Runs without external network access or private Orquestra dependencies:
1. Recomputes all 12 national, state, basin, Para, and Barcarena CSV cross-totals.
2. Demonstrates stoichiometric water-analysis auditing (calculated-Na + KCl mud traps).
3. Regenerates the Potiguar Acu N-S geological cross-section SVG from aquifero_acu.json.
4. Runs Horner multi-run BHT thermal correction & flat-copy rejection (if NumPy is installed).
"""

from __future__ import annotations

import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "models"))

from charge_balance_audit import audit_water_analysis  # noqa: E402


def main() -> int:
    print("=== DEMO 1: Deterministic CSV Cross-Total Reproduction ===")
    rc = subprocess.run([sys.executable, str(ROOT / "scripts/reproduce_summary.py")], check=False).returncode
    if rc != 0:
        return rc

    print("\n=== DEMO 2: Stoichiometric Ion-Balance & Artifact Detector ===")
    synth_calc_na = audit_water_analysis({"Na": 229.8977, "Cl": 354.53})
    synth_kcl = audit_water_analysis({"Na": 230.0, "K": 100.0, "Cl": 445.0})
    print(f"Calculated-Na trap (synthetic stoichiometric NaCl): err={synth_calc_na.charge_balance_error_pct}% | flagged_calc_na={synth_calc_na.suspected_calculated_na}")
    print(f"KCl drilling-mud trap (synthetic high K/Na): K/Na={synth_kcl.k_na_meq_ratio} | flagged_kcl={synth_kcl.suspected_kcl_mud}")

    print("\n=== DEMO 3: Regenerate Potiguar Acu N-S Geological Cross-Section SVG ===")
    rc = subprocess.run([sys.executable, str(ROOT / "scripts/generate_acu_section.py")], check=False).returncode
    if rc != 0:
        return rc

    print("\n=== DEMO 4: Horner BHT Thermal Correction (requires NumPy) ===")
    try:
        import horner  # type: ignore

        warming = horner.horner_multi([
            {"t_c": 70.0, "tc_h": 1.0, "dt_h": 4.0},
            {"t_c": 71.0, "tc_h": 1.0, "dt_h": 6.0},
            {"t_c": 74.9, "tc_h": 1.0, "dt_h": 24.0},
        ])
        trap = horner.horner_multi([
            {"t_c": 70.0, "tc_h": 1.0, "dt_h": 4.0},
            {"t_c": 70.0, "tc_h": 1.0, "dt_h": 12.0},
        ])
        print(f"Valid multi-run Horner: ok={warming['ok']} | static_T={warming['t_c']:.2f} C")
        print(f"Flat-copy AGP trap rejected: ok={trap['ok']} | reason={trap['motivo']}")
    except ImportError:
        print("NumPy not installed in current Python; skipping Horner demo (run with NumPy env to include).")

    print("\nALL REPRODUCIBLE DEMOS FINISHED SUCCESSFULLY.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
