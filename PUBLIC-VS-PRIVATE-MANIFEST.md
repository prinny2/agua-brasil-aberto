# Public vs. Private Boundary Manifest

This manifest documents the intentional boundary between what is published in **Agua Brasil Aberto** and what remains proprietary or confidential inside **ResonAnza**.

## 1. Published (Open Science — AGPL-3.0 / CC BY-SA 4.0)

| Asset Category | Included Here | Provenance |
|---|---|---|
| National state & basin summaries | `data/national/summary_by_state.csv`, `summary_by_basin.csv` | Derived from public ANP & SGB/SIAGAS catalogs |
| 1 km proximity screening table | `data/national/oil_wells_near_freshwater_1km.csv` (1,526 rows) | Public ANP coordinates/status x public SIAGAS freshwater records |
| Audited headline metrics & limits | `data/national/headline_metrics.json`, `docs/METHODOLOGY-AND-LIMITS.md` | Verified against `resonanza.db` snapshot (2026-12-24) |
| Potiguar Acu validation & limits | `data/potiguar-acu/acu_validation_summary.json`, `limites_acu.json` | Public ANP well tops & blind-test validation statistics |
| Hydrochemistry audit & A03 samples | `data/hydrochemistry/charge_balance_summary.json`, `a03_amostras_filtradas.csv` | Public ANP legacy well PDFs + PHREEQC ion balance checks |
| Regional GRACE & Northern gap notes | `data/regional/grace_regional_summary.json`, `para_public_monitoring_gaps.md` | Public NASA GSFC / COST-G / GFZ G3P & SGB/RIMAS reports |
| Reproducible standalone modules | `models/horner.py`, `models/charge_balance_audit.py`, `models/crossing_studies/` | Clean standalone Python + unit tests |
| Figures & interactive explorer | `figures/*.png`, `docs/index.html` | Generated strictly from exported public CSVs and science results |

## 2. Kept Strictly Private (Excluded by Policy & Enforced by `scripts/audit_release.py`)

| Private Asset | Why Excluded |
|---|---|
| **Internal `Orquestra` engine** | Core operational orchestration, local macOS/Azure pipeline, SwiftUI app, web API, and automation belong to ResonAnza's internal tooling. |
| **Unfiled hardware & sensor IP** | Experimental hardware prototypes and field-station concepts remain private prior to formal patent/IP filing. |
| **Confidential commercial work** | Company-specific dossiers, commercial outreach, pricing, proposals, private correspondence, and partner notes are never published. |
| **Raw bulk third-party dumps** | Full raw multi-gigabyte PDF archives and vendor backups stay offline; only audited derived tables and public citations are distributed here. |
| **Credentials & host metadata** | API keys, SMTP configs, cloud tokens, and local filesystem paths are scrubbed and verified absent by `scripts/audit_release.py`. |
