#!/usr/bin/env python3
"""Controlla le memorie di un progetto di Claude Code: ciò che una macchina sa decidere.

Uso: python ~/.claude/tools/memcheck.py [CARTELLA_DEL_PROGETTO]   (default: la cartella corrente)

Fallisce (uscita 1) se:
- una riga di MEMORY.md punta a un file che non c'è, o un file di memoria non è nell'indice;
- un rimando `[[nome]]` punta a una memoria che non esiste;
- una memoria cita fra apici inversi un percorso del progetto che non esiste più;
- il `name:` del frontmatter non è il nome del file.

Non giudica i doppioni fra memorie e documenti: quelli li trova la rilettura (docs-drift). Nato
dal referto «Notizie sbagliate e lavori fermi» di x-content (2026-11-30): una memoria superata
aveva fatto dire a Claude una regola vecchia.
"""

from __future__ import annotations

import os
import re
import sys
from pathlib import Path

INDICE = "MEMORY.md"
VOCE = re.compile(r"\]\(([\w.-]+\.md)\)")
RIMANDO = re.compile(r"\[\[([\w.-]+)\]\]")
# Un percorso relativo con almeno una cartella e un'estensione nota, fra apici inversi.
PERCORSO = re.compile(r"`((?:[\w.-]+/)+[\w.-]+\.(?:md|py|mjs|ps1|yaml|yml|json|toml|txt|ts|tsx))`")
NOME = re.compile(r"^name:\s*(.+)$", re.MULTILINE)


def cartella_memorie(progetto: Path) -> Path:
    """`~/.claude/projects/<percorso con i separatori resi trattini>/memory`; la radice dei
    progetti si cambia con `MEMCHECK_PROGETTI` (la prova di `require-review.sh --selftest`)."""
    slug = re.sub(r"[^A-Za-z0-9]", "-", str(progetto.resolve()))
    slug = slug[0].lower() + slug[1:]
    radice = os.environ.get("MEMCHECK_PROGETTI") or Path.home() / ".claude" / "projects"
    return Path(radice) / slug / "memory"


def basi(progetto: Path) -> list[Path]:
    """Da dove può partire un percorso citato: la radice e le cartelle di primo livello."""
    return [progetto, *(p for p in progetto.iterdir() if p.is_dir() and not p.name.startswith("."))]


def controlla(progetto: Path, memorie: Path) -> list[str]:
    guai: list[str] = []
    file = {p.name: p.read_text(encoding="utf-8") for p in memorie.glob("*.md") if p.name != INDICE}
    indice = (memorie / INDICE).read_text(encoding="utf-8") if (memorie / INDICE).exists() else ""
    citati = set(VOCE.findall(indice))
    guai += [f"{INDICE}: punta a {n}, che non c'è" for n in sorted(citati - set(file))]
    guai += [f"{n}: manca in {INDICE}" for n in sorted(set(file) - citati)]
    radici = basi(progetto)
    for nome, testo in sorted(file.items()):
        scritto = NOME.search(testo)
        if scritto is None or scritto.group(1).strip() != nome.removesuffix(".md"):
            guai.append(f"{nome}: il «name:» del frontmatter non è il nome del file")
        for rimando in sorted(set(RIMANDO.findall(testo))):
            if f"{rimando}.md" not in file:
                guai.append(f"{nome}: [[{rimando}]] non esiste")
        for percorso in sorted(set(PERCORSO.findall(testo))):
            if "<" in percorso or "*" in percorso or percorso.startswith(("data/", "console/data/")):
                continue
            if not any((b / percorso).exists() for b in radici):
                guai.append(f"{nome}: cita `{percorso}`, che nel progetto non c'è")
    return guai


def main() -> int:
    """0 senza guai, 1 con dei guai, 3 se il controllo non si è potuto fare (un file illeggibile,
    una cartella che non si apre): chi lo chiama distingue le memorie sbagliate da un guasto.
    `--cartella <dir>` stampa solo dove stanno le memorie di quel progetto."""
    try:
        if sys.argv[1:2] == ["--cartella"]:
            print(cartella_memorie(Path(sys.argv[2] if len(sys.argv) > 2 else ".")))
            return 0
        return _controlla(Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve())
    except (OSError, UnicodeError, IndexError) as exc:
        print(f"memcheck: controllo non riuscito: {type(exc).__name__}: {exc}")
        return 3


def _controlla(progetto: Path) -> int:
    memorie = cartella_memorie(progetto)
    if not memorie.is_dir():
        print(f"memcheck: nessuna memoria per {progetto} ({memorie})")
        return 0
    guai = controlla(progetto, memorie)
    for g in guai:
        print(f"memcheck  {g}")
    if not guai:
        print(f"memcheck: {len(list(memorie.glob('*.md'))) - 1} memorie, nessun guaio")
    return 1 if guai else 0


if __name__ == "__main__":
    raise SystemExit(main())
