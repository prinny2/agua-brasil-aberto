"""End-to-end verification suite for Agua Brasil Aberto."""

from __future__ import annotations

import pathlib
import subprocess
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "models"))

from charge_balance_audit import audit_water_analysis  # noqa: E402


class TestReleaseIntegrity(unittest.TestCase):
    def test_reproduce_summary(self) -> None:
        proc = subprocess.run(
            [sys.executable, str(ROOT / "scripts/reproduce_summary.py")],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)

    def test_privacy_ip_and_secret_audit(self) -> None:
        proc = subprocess.run(
            [sys.executable, str(ROOT / "scripts/audit_release.py")],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)

    def test_charge_balance_flags_calculated_sodium(self) -> None:
        # Exact stoichiometric NaCl balance -> 0.0% error -> flags suspected calculated Na
        res = audit_water_analysis({"Na": 229.8977, "Cl": 354.53})
        self.assertTrue(res.passes_5pct)
        self.assertTrue(res.suspected_calculated_na)
        self.assertFalse(res.suspected_kcl_mud)

    def test_charge_balance_flags_kcl_mud(self) -> None:
        # High K/Na molar ratio (>0.10 meq)
        res = audit_water_analysis({"Na": 230.0, "K": 100.0, "Cl": 445.0})
        self.assertTrue(res.passes_5pct)
        self.assertTrue(res.suspected_kcl_mud)

    def test_required_public_artifacts_exist(self) -> None:
        required = [
            "README.md",
            "PUBLIC-VS-PRIVATE-MANIFEST.md",
            "AUDIT-REPORT.md",
            "CITATION.cff",
            ".zenodo.json",
            "LICENSE-CODE",
            "LICENSE-DATA",
            "docs/index.html",
            "docs/engineering.html",
            "docs/recruiters.html",
            "docs/references.md",
            "docs/barcarena.html",
            "docs/potiguar.html",
            "docs/METHODOLOGY-AND-LIMITS.md",
            "scripts/run_all_demos.py",
            "deploy/azure/Dockerfile",
            "deploy/azure/server.py",
            "deploy/azure/README.md",
            "figures/brazil-onshore-water-screening-map.png",
            "figures/para-barcarena-groundwater-public-data.png",
            "figures/engineering-architecture-and-benchmarks.png",
            "figures/acu_cross_section_ns.svg",
            "data/national/summary_by_state.csv",
            "data/national/summary_by_basin.csv",
            "data/national/oil_wells_near_freshwater_1km.csv",
            "data/engineering/architecture_and_benchmarks.json",
            "data/potiguar-acu/aquifero_acu.json",
            "data/regional/para_municipalities_siagas.csv",
            "data/regional/barcarena_public_siagas_wells.csv",
            "data/regional/para_public_monitoring_gaps.md",
        ]
        for rel in required:
            self.assertTrue((ROOT / rel).is_file(), f"Missing required artifact: {rel}")


if __name__ == "__main__":
    unittest.main()
