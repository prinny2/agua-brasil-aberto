"""Automated privacy, secret, unfiled-IP, and path hygiene gate.

Run before any public git push:
    python3 scripts/audit_release.py
"""

from __future__ import annotations

import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]

TEXT_EXTS = {".md", ".py", ".json", ".csv", ".txt", ".html", ".cff", ".yml", ".yaml", ""}

FORBIDDEN_PATTERNS = [
    ("local_macos_path", re.compile(r"/Users/[A-Za-z0-9._-]+", re.I)),
    ("openai_or_anthropic_key", re.compile(r"\bsk-[A-Za-z0-9_-]{16,}")),
    ("github_token", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{20,}")),
    ("google_api_key", re.compile(r"\bAIza[0-9A-Za-z_-]{25,}")),
    ("private_key_block", re.compile(r"BEGIN (RSA |EC |OPENSSH )?PRIVATE KEY")),
    ("unfiled_ip_marker", re.compile(r"\b(RZ-01|INVENCAO\.md|Bancada\s+B)\b", re.I)),
    (
        "private_commercial_target",
        re.compile(
            r"\b(Fluss|Juan\s+Moreira|Carmo\s+Energy|Alunorte|Albras|Hydro\s+Alunorte|PetroReconcavo|InnovBrazil|Bertram|Samantha|Brava\s+Energia|Origem\s+Energia|Eneva)\b",
            re.I,
        ),
    ),
    ("internal_engine_secret", re.compile(r"\b(enviar_smtp\.py|web_chave|smtp-resonanza|acesso_jose)\b", re.I)),
    ("sole_founder_phrase", re.compile(r"\b(sole\s+founder|fundador\s+unico|fundador\s+único)\b", re.I)),
]


def is_text_file(p: pathlib.Path) -> bool:
    if p.suffix.lower() in {".png", ".jpg", ".jpeg", ".pdf", ".gif", ".ico", ".webp"}:
        return False
    return p.suffix.lower() in TEXT_EXTS or p.name in {"LICENSE-CODE", "LICENSE-DATA", ".gitignore", ".zenodo.json"}


def main() -> int:
    violations: list[str] = []
    scanned = 0
    for p in sorted(ROOT.rglob("*")):
        if not p.is_file() or ".git" in p.parts or "__pycache__" in p.parts:
            continue
        if p.resolve() == pathlib.Path(__file__).resolve():
            continue
        if not is_text_file(p):
            continue
        scanned += 1
        rel = p.relative_to(ROOT)
        try:
            content = p.read_text(encoding="utf-8", errors="replace")
        except Exception as exc:
            violations.append(f"{rel}: unreadable ({exc})")
            continue
        for rule_name, rx in FORBIDDEN_PATTERNS:
            m = rx.search(content)
            if m:
                snippet = m.group(0)[:60]
                violations.append(f"{rel}: [{rule_name}] matched {snippet!r}")

    if violations:
        print("AUDIT FAILED — VIOLATIONS FOUND:", file=sys.stderr)
        for v in violations:
            print("  -", v, file=sys.stderr)
        return 1

    print(f"AUDIT PASSED: {scanned} text files scanned, 0 leaks, 0 unfiled IP markers, 0 private commercial names, 0 local paths.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
