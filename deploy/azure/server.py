#!/usr/bin/env python3
"""Lightweight 24/7 read-only web server + Azure Maps tile proxy for Azure Container Apps.

Strictly allowlisted public data only:
- Zero private credentials in repo, zero raw ANP PDF archive egress, zero proprietary Orquestra engine.
- Reads optional AZURE_MAPS_KEY from environment so Azure Maps Dark/Satellite/Road tiles are proxied
  server-side at /api/tiles/azure/{tileset}/{z}/{x}/{y} without exposing the key to clients.
- Serves the bilingual Map-First Atlas (docs/index.html, docs/engineering.html,
  docs/barcarena.html, docs/potiguar.html, data/*, figures/*).
- Exposes /health and /api/status JSON for Azure liveness/readiness probes.
"""
from __future__ import annotations

import http.server
import json
import os
import pathlib
import re
import socketserver
import threading
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone

_env_root = os.environ.get("PUBLIC_ATLAS_ROOT")
ROOT = pathlib.Path(_env_root) if _env_root else pathlib.Path(__file__).resolve().parents[2]
PORT = int(os.environ.get("PORT", "8080"))
REFRESH_INTERVAL_HOURS = float(os.environ.get("PUBLIC_PING_HOURS", "6"))
AZURE_MAPS_KEY = os.environ.get("AZURE_MAPS_KEY", "").strip()

ALLOWED_TILESETS = {
    "dark": "microsoft.base.darkgrey",
    "satellite": "microsoft.imagery",
    "road": "microsoft.base.road",
}
TILE_PATH_RE = re.compile(r"^/api/tiles/azure/(dark|satellite|road)/(\d{1,2})/(\d+)/(\d+)\.(?:png|jpg)$")

PUBLIC_FEEDS = {
    "anp_portal": "https://www.gov.br/anp/pt-br/assuntos/exploracao-e-producao-de-oleo-e-gas/dados-tecnicos",
    "siagas_sgb": "https://siagasweb.sgb.gov.br/",
    "aneel_dados": "https://dadosabertos.aneel.gov.br/",
}

STATUS: dict = {
    "service": "agua-brasil-aberto-atlas",
    "mode": "public-read-only-24x7",
    "azure_maps_enabled": bool(AZURE_MAPS_KEY),
    "started_utc": datetime.now(timezone.utc).isoformat(),
    "last_feed_check_utc": None,
    "upstream_feeds": {},
    "datasets_present": 0,
}


def check_public_feeds_loop() -> None:
    while True:
        results = {}
        for name, url in PUBLIC_FEEDS.items():
            try:
                req = urllib.request.Request(url, method="HEAD", headers={"User-Agent": "AguaBrasilAberto-Atlas/1.4"})
                with urllib.request.urlopen(req, timeout=10) as resp:
                    results[name] = {"http": resp.status, "ok": 200 <= resp.status < 400}
            except Exception as exc:
                results[name] = {"http": None, "ok": False, "note": type(exc).__name__}
        STATUS["upstream_feeds"] = results
        STATUS["last_feed_check_utc"] = datetime.now(timezone.utc).isoformat()
        STATUS["datasets_present"] = sum(1 for _ in (ROOT / "data").rglob("*") if _.is_file())
        time.sleep(max(300.0, REFRESH_INTERVAL_HOURS * 3600.0))


class AtlasHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT), **kwargs)

    def end_headers(self):
        self.send_header("Cache-Control", "public, max-age=300")
        self.send_header("X-Content-Type-Options", "nosniff")
        super().end_headers()

    def do_GET(self):
        if self.path == "/health":
            body = json.dumps({"ok": True, "service": STATUS["service"], "azure_maps_enabled": STATUS["azure_maps_enabled"]}).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return

        if self.path == "/api/status":
            body = json.dumps(STATUS, indent=2).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return

        m = TILE_PATH_RE.match(self.path.split("?", 1)[0])
        if m:
            if not AZURE_MAPS_KEY:
                self.send_error(404, "Azure Maps key not configured")
                return
            style_key, z, x, y = m.groups()
            tileset = ALLOWED_TILESETS[style_key]
            tile_url = (
                f"https://atlas.microsoft.com/map/tile?api-version=2024-04-01"
                f"&tilesetId={tileset}&zoom={z}&x={x}&y={y}&tileSize=256&subscription-key={AZURE_MAPS_KEY}"
            )
            try:
                req = urllib.request.Request(tile_url, headers={"User-Agent": "AguaBrasilAberto-Atlas/1.4"})
                with urllib.request.urlopen(req, timeout=10) as resp:
                    data = resp.read()
                    ctype = resp.headers.get("Content-Type", "image/png")
                self.send_response(200)
                self.send_header("Content-Type", ctype)
                self.send_header("Cache-Control", "public, max-age=86400")
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)
            except urllib.error.HTTPError as err:
                self.send_error(err.code, "Upstream Azure Maps tile error")
            except Exception:
                self.send_error(502, "Upstream Azure Maps request failed")
            return

        super().do_GET()


def main() -> None:
    t = threading.Thread(target=check_public_feeds_loop, daemon=True)
    t.start()
    http.server.ThreadingHTTPServer.allow_reuse_address = True
    with http.server.ThreadingHTTPServer(("0.0.0.0", PORT), AtlasHandler) as httpd:
        print(f"Agua Brasil Aberto 24/7 listening on 0.0.0.0:{PORT} (root={ROOT}, azure_maps={bool(AZURE_MAPS_KEY)})")
        httpd.serve_forever()


if __name__ == "__main__":
    main()
