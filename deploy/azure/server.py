#!/usr/bin/env python3
"""Lightweight 24/7 read-only web server + public-registry health monitor for Azure Container Apps.

Strictly allowlisted public data only:
- Zero private credentials, zero raw ANP PDF archive egress, zero proprietary Orquestra engine.
- Serves the bilingual Map-First Atlas (docs/index.html, docs/engineering.html, docs/recruiters.html,
  docs/barcarena.html, docs/potiguar.html, data/*, figures/*).
- Exposes /health and /api/status JSON for Azure liveness/readiness probes.
"""
from __future__ import annotations

import http.server
import json
import os
import pathlib
import socketserver
import threading
import time
import urllib.request
from datetime import datetime, timezone

ROOT = pathlib.Path(os.environ.get("PUBLIC_ATLAS_ROOT", pathlib.Path(__file__).resolve().parents[2]))
PORT = int(os.environ.get("PORT", "8080"))
REFRESH_INTERVAL_HOURS = float(os.environ.get("PUBLIC_PING_HOURS", "6"))

PUBLIC_FEEDS = {
    "anp_portal": "https://www.gov.br/anp/pt-br/assuntos/exploracao-e-producao-de-oleo-e-gas/dados-tecnicos",
    "siagas_sgb": "https://siagasweb.sgb.gov.br/",
    "aneel_dados": "https://dadosabertos.aneel.gov.br/",
}

STATUS: dict = {
    "service": "agua-brasil-aberto-atlas",
    "mode": "public-read-only-24x7",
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
                req = urllib.request.Request(url, method="HEAD", headers={"User-Agent": "AguaBrasilAberto-Atlas/1.3"})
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
            body = json.dumps({"ok": True, "service": STATUS["service"]}).encode()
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
        super().do_GET()


def main() -> None:
    t = threading.Thread(target=check_public_feeds_loop, daemon=True)
    t.start()
    socketserver.TCPServer.allow_reuse_address = True
    with socketserver.TCPServer(("0.0.0.0", PORT), AtlasHandler) as httpd:
        print(f"Agua Brasil Aberto 24/7 listening on 0.0.0.0:{PORT} (root={ROOT})")
        httpd.serve_forever()


if __name__ == "__main__":
    main()
