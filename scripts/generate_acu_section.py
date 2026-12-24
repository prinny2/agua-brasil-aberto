#!/usr/bin/env python3
"""
Generate a reproducible N-S geological cross-section SVG of the Acu Aquifer
(Potiguar Basin, lon = -37.25 deg) directly from data/potiguar-acu/aquifero_acu.json.
Zero invented measurements: every coordinate comes from the published 1 km grid and control wells.
"""
from __future__ import annotations

import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent


def main() -> None:
    acu = json.loads((ROOT / "data/potiguar-acu/aquifero_acu.json").read_text())
    cells = [c for c in acu["celulas"] if abs(c["lon"] - (-37.25)) <= 0.006]
    cells.sort(key=lambda c: c["lat"])
    lat_min, lat_max = cells[0]["lat"], cells[-1]["lat"]

    W, H = 960, 430
    pl, pr, pt, pb = 74, 34, 52, 64
    z_min, z_max = -1100.0, 220.0

    def sx(lat: float) -> float:
        return pl + (lat - lat_min) / (lat_max - lat_min) * (W - pl - pr)

    def sy(z: float) -> float:
        return pt + (z_max - z) / (z_max - z_min) * (H - pt - pb)

    def poly_pts(pairs: list[tuple[float, float]]) -> str:
        return " ".join(f"{x:.1f},{y:.1f}" for x, y in pairs)

    terr_pts = [(sx(c["lat"]), sy(c["cota_terreno"])) for c in cells]
    top_pts = [(sx(c["lat"]), sy(c["topo_cota_m"])) for c in cells]
    base_pts = [(sx(c["lat"]), sy(c["base_cota_m"])) for c in cells]
    top_hi = [(sx(c["lat"]), sy(min(c["cota_terreno"], c["topo_cota_m"] + c["topo_inc_m"]))) for c in cells]
    top_lo = [(sx(c["lat"]), sy(c["topo_cota_m"] - c["topo_inc_m"])) for c in cells]

    wells = [w for w in acu["pocos"] if abs(w["lon"] - (-37.25)) <= 0.03 and w.get("topo_cota_m") is not None]

    grid_lines = []
    for z in [200, 0, -200, -400, -600, -800, -1000]:
        y = sy(z)
        stroke = "#3ddc9b" if z == 0 else "#184939"
        dash = ' stroke-dasharray="4,4"' if z == 0 else ""
        op = "0.55" if z == 0 else "0.4"
        grid_lines.append(
            f'<line x1="{pl}" y1="{y:.1f}" x2="{W-pr}" y2="{y:.1f}" stroke="{stroke}" stroke-opacity="{op}"{dash}/>'
        )
        grid_lines.append(
            f'<text x="{pl-8}" y="{y+4:.1f}" fill="#98b8ac" font-size="11" text-anchor="end" font-family="monospace">{z} m</text>'
        )

    x_ticks = []
    for lat in [-5.6, -5.5, -5.4, -5.3, -5.2, -5.1, -5.0, -4.9]:
        if lat_min <= lat <= lat_max:
            x = sx(lat)
            x_ticks.append(f'<line x1="{x:.1f}" y1="{H-pb}" x2="{x:.1f}" y2="{H-pb+5}" stroke="#98b8ac"/>')
            x_ticks.append(
                f'<text x="{x:.1f}" y="{H-pb+19}" fill="#98b8ac" font-size="11" text-anchor="middle" font-family="monospace">{lat:.1f}°</text>'
            )

    well_marks = []
    for w in wells:
        wx = sx(w["lat"])
        wy = sy(w["topo_cota_m"])
        poco = w["poco"]
        cota = w["topo_cota_m"]
        well_marks.append(
            f'<circle cx="{wx:.1f}" cy="{wy:.1f}" r="3.4" fill="#fbbf24" stroke="#04140f" stroke-width="0.9">'
            f"<title>{poco}: top {cota} m (extracted)</title></circle>"
        )

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">
  <rect width="{W}" height="{H}" fill="#04140f"/>
  <text x="{pl}" y="24" fill="#eaf5f0" font-size="15.5" font-family="Georgia, serif">Potiguar Basin — Real N-S Geological Cross-Section of the Acu Aquifer (lon = -37.25°)</text>
  <text x="{pl}" y="42" fill="#98b8ac" font-size="11" font-family="sans-serif">Plotted directly from aquifero_acu.json ({len(cells)} cells, {len(wells)} ANP/REATE control wells within ±3 km). Elevation vs. sea level (m). Vertical exaggeration ~28x.</text>
  {"".join(grid_lines)}
  {"".join(x_ticks)}
  <polygon points="{poly_pts(terr_pts + list(reversed(top_pts)))}" fill="#17382b" fill-opacity="0.55"/>
  <polygon points="{poly_pts(top_pts + list(reversed(base_pts)))}" fill="#38bdf8" fill-opacity="0.28" stroke="#38bdf8" stroke-width="1"/>
  <polygon points="{poly_pts(top_hi + list(reversed(top_lo)))}" fill="#fbbf24" fill-opacity="0.22"/>
  <polyline points="{poly_pts(terr_pts)}" fill="none" stroke="#98b8ac" stroke-width="1.8"/>
  <polyline points="{poly_pts(top_pts)}" fill="none" stroke="#3ddc9b" stroke-width="2.2"/>
  <polyline points="{poly_pts(base_pts)}" fill="none" stroke="#38bdf8" stroke-width="1.8" stroke-dasharray="5,3"/>
  {"".join(well_marks)}
  <text x="{(pl+W-pr)/2:.1f}" y="{H-20}" fill="#98b8ac" font-size="11.5" text-anchor="middle" font-family="sans-serif">South (Southern Margin / Outcrop)  ->  Latitude (°S)  ->  North (Coastal Dip)</text>
  <text x="18" y="{(pt+H-pb)/2:.1f}" fill="#98b8ac" font-size="11.5" text-anchor="middle" transform="rotate(-90 18 {(pt+H-pb)/2:.1f})" font-family="sans-serif">Elevation vs. Sea Level (m)</text>
  <rect x="{W-355}" y="{H-122}" width="315" height="54" rx="6" fill="#081f17" stroke="#184939"/>
  <line x1="{W-343}" y1="{H-104}" x2="{W-323}" y2="{H-104}" stroke="#3ddc9b" stroke-width="2.4"/>
  <text x="{W-317}" y="{H-100}" fill="#eaf5f0" font-size="11" font-family="sans-serif">Acu Top (estimated) + 90% PI band (amber)</text>
  <line x1="{W-343}" y1="{H-86}" x2="{W-323}" y2="{H-86}" stroke="#38bdf8" stroke-width="2" stroke-dasharray="4,2"/>
  <text x="{W-317}" y="{H-82}" fill="#eaf5f0" font-size="11" font-family="sans-serif">Acu Base (estimated) · Dots = control wells</text>
</svg>
"""
    out = ROOT / "figures/acu_cross_section_ns.svg"
    out.write_text(svg)
    print(f"Wrote {out} ({len(cells)} cells, {len(wells)} wells, lat {lat_min:.3f}..{lat_max:.3f})")


if __name__ == "__main__":
    main()
