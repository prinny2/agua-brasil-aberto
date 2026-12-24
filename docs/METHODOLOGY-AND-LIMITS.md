# Methodology, Epistemic Labels, and Explicit Limits

Every number in this repository separates **Observed**, **Extracted**, **Calculated**, **Estimated**, and **Rejected/Hypothetical** claims.

## 1. Epistemic Classification

- **Observed / Public Register:** Direct records from official agencies (ANP well coordinates, status, and total depth; SGB/SIAGAS well coordinates, municipality, and salinity/TDS where reported; SGB/RIMAS station catalog).
- **Extracted:** Values parsed via OCR and structured document extraction from scanned legacy well PDFs (water chemistry sheets, formation tops, casing depths, BHT readings).
- **Calculated:** Deterministic physical or chemical formulas applied to extracted inputs (ion charge-balance error in meq/L, Horner BHT correction, Davisson & Criss Na-deficit vs. Ca-excess regression, PHREEQC saturation indices).
- **Estimated / Screening:** Spatial proximity pairs (<= 1 km), interpolated aquifer surfaces (Potiguar Acu 3D grid), and regional satellite groundwater anomalies (GRACE/G3P).

## 2. Hard Scientific Limits (Do Not Detach From Any Citation)

1. **Spatial proximity is NOT proof of contamination:**
   - Having an abandoned or injection oil well within 1 km of a registered SIAGAS freshwater well identifies a **triage shortlist**, never proven hydraulic connectivity or aquifer contamination.
   - Nearly three quarters of SIAGAS entries were registered in the 2000s and ~10% of pairs rely on approximate coordinates. Applying stricter SIAGAS filters (tubular well, precise coordinates, active use) reduces the 1,303 national count to ~830.
   - Confirming actual integrity risk requires well-by-well inspection of casing strings, cement bond logs, formation depths, and direct water sampling.

2. **Legacy water chemistry (1980s PDFs) carries hidden lab artifacts:**
   - Out of 485 legacy water reports passing a 5% ion charge-balance check, **234 close within <= 0.1%**. That level of precision across historic analyses strongly indicates **sodium was calculated by difference** rather than measured analytically.
   - Closed charge balance verifies OCR reading fidelity, not analytical measurement of Na.
   - Elevated K/Na (> 0.10 meq/L) flags possible KCl drilling-mud contamination; **TDS = 0.65 * EC** systematically underestimates high-salinity brines (> 150 g/L).
   - Only **114** formation-water records currently remain as candidates under ongoing geological review.

3. **Potiguar Acu 3D model uncertainty:**
   - Spatially blocked cross-validation across 451 wells yields a **24 m median error** within **<= 10 km** of a control well (95% CI 18-34 m), rising to **55-70 m** at 15-30 km and **~180 m** beyond 30 km (22,232 grid points). The 90% prediction intervals cover **88.5% (399/451)** of wells.
   - Known weak areas are reported openly: on the southern Apodi margin, base depth is overpredicted by ~84 m on 6 of 7 test wells; there are no validation wells beyond 30 km; structural fault offsets are not explicitly modeled.

4. **Multi-basin thermal identifiability (A01):**
   - Across 1,858 BHT readings in 14 basins and 45 corrected Potiguar temperatures (15 km spatial blocks), empirical curvature yields 5.3 C error vs. 6.3 C for a single 30.5 C/km gradient.
   - Layer-by-layer thermal conductivity and groundwater advection are **not identifiable** from current sparse BHT data alone.

5. **GRACE / G3P satellite groundwater resolution:**
   - Regional storage trends (Urucuia: -36 +/- 16 km3 over 2002-2023, concentrated in a 2012-2017 step; Sao Francisco: -7.5 +/- 3.3 km3/yr) operate at **~300 km spatial resolution** (minimum reliable footprint ~63,000 km2).
   - GRACE provides regional water-balance context only and **cannot validate** local 1 km aquifer models or site-level wells.

6. **Northern Region / Para monitoring gap:**
   - Public records show 3,313 SIAGAS wells and 102 ANP wells in Para, and SGB/CPRM documentation (RIGeo 503ede08, p. 30) records that a federal RIMAS station planned for Paragominas in 2012 has no public installation record in current SGB/CPRM RIMAS catalogs.
   - Public catalog scarcity highlights a monitoring gap; it does not by itself measure aquifer depletion or contamination.
