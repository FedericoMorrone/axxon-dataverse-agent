"""Chequeo previo a un release: largo de las descripciones de plugin.json y marketplace.json.

Límite: 500 caracteres. Es un límite **observado**, no documentado por Anthropic: con 614
caracteres la descripción de axxon-dataverse-architect no se pudo guardar en la cuenta y con
492 sí (AB#45566, H-15). Si aparece la documentación oficial, ajustar LIMITE y citar la fuente.

Uso (desde la carpeta que contiene los repos axxon-*, o pasando --raiz):
    python axxon-dataverse-agent/scripts/check_descripciones.py     # exit 1 si alguna se pasa
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

LIMITE = 500
REPOS = ["axxon-dataverse-agent", "axxon-dataverse-architect", "axxon-delivery-suite",
         "axxon-sprint0-suite", "axxon-strategize-suite"]


def descripciones(archivo: Path):
    d = json.loads(archivo.read_text(encoding="utf-8"))
    if d.get("description"):
        yield "description", d["description"]
    if (d.get("metadata") or {}).get("description"):
        yield "metadata.description", d["metadata"]["description"]
    for p in d.get("plugins", []):
        if p.get("description"):
            yield f"plugins[{p.get('name')}].description", p["description"]


def main() -> int:
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--raiz", type=Path, default=Path(__file__).resolve().parents[2])
    args = ap.parse_args()
    fallas = 0
    for repo in REPOS:
        base = args.raiz / repo
        if not base.is_dir():
            print(f"[omitido] {repo} no está clonado en {args.raiz}")
            continue
        archivos = [base / ".claude-plugin" / "marketplace.json", *base.glob("plugins/*/.claude-plugin/plugin.json")]
        for archivo in archivos:
            if not archivo.exists():
                continue
            for campo, texto in descripciones(archivo):
                n = len(texto)
                estado = "ok      " if n <= LIMITE else "EXCEDE  "
                fallas += n > LIMITE
                print(f"[{estado}] {n:4d}/{LIMITE}  {archivo.relative_to(args.raiz)}  {campo}")
    return 1 if fallas else 0


if __name__ == "__main__":
    sys.exit(main())
