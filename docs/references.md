# Bibliography, Dataset Versions, Processing Dates & Public Provenance

This document records dataset snapshot dates, processing provenance, third-party public data attributions, and scientific literature references supporting the **Brazil Open Subsurface Water Atlas**.

---

## 1. Public Datasets & Processing Snapshots

| Dataset / Archive | Agency / Provider | Snapshot / Processing Date | License / Public Basis | Artifact in Repo |
|---|---|---|---|---|
| **ANP Oil & Gas Well Register (`pocos_anp`)** | Agencia Nacional do Petroleo, Gas Natural e Biocombustiveis (ANP) | 2026-12-08 / 2026-12-24 snapshot (`31,363` wells; `52,701` PDFs inventoried) | Brazilian Open Public Data (LAI / ANP Dados Tecnicos) | `data/national/summary_by_state.csv`, `summary_by_basin.csv`, `oil_wells_near_freshwater_1km.csv` |
| **SGB/CPRM SIAGAS Groundwater Catalog (`pocos_agua`)** | Servico Geologico do Brasil (SGB/CPRM) | 2026-12-16 / 2026-12-24 snapshot (`157,282` national wells; `3,313` in Para; `76` in Barcarena) | Public Brazilian Geological Survey Registry | `data/regional/para_municipalities_siagas.csv`, `barcarena_public_siagas_wells.csv` |
| **SGB/CPRM RIMAS Monitoring Metadata** | Servico Geologico do Brasil (SGB/CPRM) | Verified against RIGeo `503ede08` (p. 30) & WFS metadata (2026-12-16) | Public Institutional Publication | `data/regional/para_public_monitoring_gaps.md` |
| **Potiguar Acu 3D Model Grid (`aquifero_acu.json`)** | Derived from ANP/REATE well tops + SRTM 1" + SGB stratigraphy | Grid built 2026-12-08; spatial CV audited 2026-12-15 / 2026-12-17 | CC BY-SA 4.0 (derived grid & cross-validation outputs) | `data/potiguar-acu/aquifero_acu.json`, `acu_validation_summary.json`, `limites_acu.json` |
| **Legacy Hydrochemistry & Study A03** | Derived from ANP legacy well folders + PHREEQC (`phreeqc.dat`, `pitzer.dat`) | Rebuilt 2026-12-22 (`17,856` rows; `260` A03 filtered samples) | CC BY-SA 4.0 | `data/hydrochemistry/charge_balance_summary.json`, `a03_amostras_filtradas.csv` |
| **GRACE & GRACE-FO Gravity Grids** | NASA GSFC Mascons, COST-G, GFZ G3P + ANA/SNIRH aquifer contours | Processed 2026-12-18 (2002–2023 series) | Public NASA / GFZ / ANA open science data | `data/regional/grace_regional_summary.json` |
| **OCR & Hybrid Cloud Benchmarks** | Local Apple Vision / Qwen3-4B MLX LoRA + Azure DocIntel S0 + Azure ZRS | Benchmarked 2026-12-11 & 2026-12-15; Azure SHA-256 verified 2026-12-22 | CC BY-SA 4.0 | `data/engineering/architecture_and_benchmarks.json` |

---

## 2. Scientific & Methodological References

1. **Davisson, M. L., & Criss, R. E. (1996).** Na-Ca-Cl relations in basinal fluids. *Geochimica et Cosmochimica Acta*, 60(15), 2743–2752. *(Reference baseline for Study A03 Basinal Fluid Line regression: Reconcavo slope `0.971` / intercept `131` vs. literature `0.967` / `140`.)*
2. **Horner, D. R. (1951).** Pressure build-up in wells. *Proceedings of the 3rd World Petroleum Congress*, Section II, 503–523. *(Basis for multi-run bottom-hole temperature extrapolation in `models/horner.py`.)*
3. **Harrison, W. E., Luza, K. V., Prater, M. L., & Cheung, P. K. (1983).** *Geothermal resource assessment of Oklahoma*. Oklahoma Geological Survey Special Publication 83-1 (Blackwell & Richards empirical form cited in Crowell & Gosnold, 2011, *GRC Transactions* 35). *(Included in `models/horner.py` strictly as a US empirical comparison benchmark, labeled as calibrated outside Brazil.)*
4. **Vishwakarma, B. D., Devaraju, B., & Sneeuw, N. (2018).** What is the spatial resolution of GRACE satellite products for hydrology? *Remote Sensing*, 10(6), 852. *(Used to bound minimum reliable GRACE footprint at ~63,000 km2 / ~300 km spatial scale.)*
5. **Camacho, R. G. et al. (2023).** Groundwater storage decline in the Urucuia Aquifer System observed by GRACE. *(Independent comparison baseline: our G3P recalculation gives `-36 +/- 16 km3` for 2002–2023 vs. `-31 km3` published.)*
6. **SGB/CPRM (2012–2026).** Rede Integrada de Monitoramento das Aguas Subterraneas (RIMAS) & Sistema de Informacoes de Aguas Subterraneas (SIAGAS); RIGeo `503ede08` (p. 30, Paragominas planned 2012 station).
7. **Parkhurst, D. L., & Appelo, C. A. J. (2013).** Description of input and examples for PHREEQC version 3. *U.S. Geological Survey Techniques and Methods*, 6-A43. *(Equilibrium & Pitzer brine speciation engine in Study A03.)*
