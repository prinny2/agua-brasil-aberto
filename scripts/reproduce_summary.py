"""Deterministically recompute headline numbers from exported public CSVs.

Run: python3 scripts/reproduce_summary.py
Exits non-zero if any derived table disagrees with headline_metrics.json.
"""

from __future__ import annotations

import csv
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]


def main() -> int:
    headline = json.loads((ROOT / "data/national/headline_metrics.json").read_text(encoding="utf-8"))
    with (ROOT / "data/national/oil_wells_near_freshwater_1km.csv").open(encoding="utf-8") as f:
        corr = list(csv.DictReader(f))
    with (ROOT / "data/national/summary_by_state.csv").open(encoding="utf-8") as f:
        states = list(csv.DictReader(f))
    with (ROOT / "data/national/summary_by_basin.csv").open(encoding="utf-8") as f:
        basins = list(csv.DictReader(f))
    with (ROOT / "data/regional/barcarena_public_siagas_wells.csv").open(encoding="utf-8") as f:
        barc = list(csv.DictReader(f))
    with (ROOT / "data/regional/para_municipalities_siagas.csv").open(encoding="utf-8") as f:
        pa_munis = list(csv.DictReader(f))

    ab = sum(1 for r in corr if r["screening_category"] == "abandono_doce")
    inj = sum(1 for r in corr if r["screening_category"] == "injecao_doce")
    ced = sum(1 for r in corr if r["screening_category"] == "cedido")
    ab_inj_states = {
        r["state_uf"] for r in corr if r["screening_category"] in ("abandono_doce", "injecao_doce") and r["state_uf"]
    }

    prox = headline["proximity_screening_1km"]
    reg = headline["regional_grace_and_north"]
    checks = [
        ("total_records_exported", len(corr), prox["total_records_exported"]),
        ("abandoned_within_1km_freshwater", ab, prox["abandoned_within_1km_freshwater"]),
        ("injection_or_disposal_within_1km_freshwater", inj, prox["injection_or_disposal_within_1km_freshwater"]),
        ("abandoned_or_injection_within_1km_total", ab + inj, prox["abandoned_or_injection_within_1km_total"]),
        ("ceded_for_water_extraction", ced, prox["ceded_for_water_extraction"]),
        ("states_with_abandoned_or_injection_within_1km", len(ab_inj_states), prox["states_with_abandoned_or_injection_within_1km"]),
        ("state_table_abandoned_sum", sum(int(r["abandoned_within_1km_freshwater"]) for r in states), ab),
        ("state_table_injection_sum", sum(int(r["injection_within_1km_freshwater"]) for r in states), inj),
        ("basin_table_abandoned_sum", sum(int(r["abandoned_within_1km_freshwater"]) for r in basins), ab),
        ("basin_table_injection_sum", sum(int(r["injection_within_1km_freshwater"]) for r in basins), inj),
        ("para_siagas_total_sum", sum(int(r["siagas_wells"]) for r in pa_munis), reg["para_siagas_water_wells"]),
        ("barcarena_public_wells_exported", len(barc), 76),
    ]

    failed = []
    for name, observed, expected in checks:
        ok = observed == expected
        print(f"[{'OK' if ok else 'FAIL'}] {name}: observed={observed} expected={expected}")
        if not ok:
            failed.append(name)

    if failed:
        print("REPRODUCTION FAILED:", ", ".join(failed), file=sys.stderr)
        return 1

    print(
        f"\nALL {len(checks)} CHECKS PASSED: {ab + inj} abandoned/injection wells <= 1 km "
        f"across {len(ab_inj_states)} states (+ {ced} ceded wells; {len(states)} states, {len(basins)} basins)."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
