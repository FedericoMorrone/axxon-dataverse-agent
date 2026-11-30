"""Copia los documentos compartidos del ecosistema dentro de cada plugin que los usa.

Las skills solo pueden leer lo que viaja en el paquete del plugin (`plugins/<plugin>/`), y cada
plugin se instala por separado. Por eso los documentos compartidos tienen UN original en
`axxon-dataverse-agent/docs/` y una copia generada en `plugins/<plugin>/references/` de cada
repo que los necesita (ver docs/referencias-compartidas.md).

Uso (desde la carpeta que contiene los repos axxon-*, o pasando --raiz):
    python axxon-dataverse-agent/scripts/sync_referencias.py           # regenera las copias
    python axxon-dataverse-agent/scripts/sync_referencias.py --check   # solo verifica, exit 1 si difieren
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

# original (relativo a axxon-dataverse-agent) -> [(repo, plugin, nombre de la copia)]
COPIAS = {
    "docs/ado-contract.md": [
        ("axxon-dataverse-agent", "axxon-dataverse-agent", "ado-contract.md"),
        ("axxon-dataverse-architect", "axxon-dataverse-architect", "ado-contract.md"),
        ("axxon-delivery-suite", "axxon-delivery-suite", "ado-contract.md"),
        ("axxon-sprint0-suite", "axxon-sprint0-suite", "ado-contract.md"),
    ],
    "docs/prerequisites-ado-mcp-server.md": [
        ("axxon-delivery-suite", "axxon-delivery-suite", "ado-mcp-setup.md"),
        ("axxon-strategize-suite", "axxon-strategize-suite", "ado-mcp-setup.md"),
    ],
}

ENCABEZADO = (
    "<!-- COPIA GENERADA — no editar acá. Original: axxon-dataverse-agent/{original}. "
    "Regenerar con axxon-dataverse-agent/scripts/sync_referencias.py -->\n\n"
)


def contenido_copia(original: str, texto: str) -> str:
    return ENCABEZADO.format(original=original) + texto


def main() -> int:
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--raiz", type=Path, default=Path(__file__).resolve().parents[2],
                    help="Carpeta que contiene los repos axxon-* (default: la del repo padre)")
    ap.add_argument("--check", action="store_true", help="Solo verificar; no escribe nada")
    args = ap.parse_args()

    fuente = args.raiz / "axxon-dataverse-agent"
    errores = 0
    for original, destinos in COPIAS.items():
        texto = (fuente / original).read_text(encoding="utf-8")
        for repo, plugin, nombre in destinos:
            destino = args.raiz / repo / "plugins" / plugin / "references" / nombre
            esperado = contenido_copia(original, texto)
            if not (args.raiz / repo).is_dir():
                print(f"[omitido] {repo} no está clonado en {args.raiz}")
                continue
            actual = destino.read_text(encoding="utf-8") if destino.exists() else None
            if actual == esperado:
                print(f"[ok]       {repo}/…/references/{nombre}")
            elif args.check:
                print(f"[DIFIERE]  {repo}/…/references/{nombre}")
                errores += 1
            else:
                destino.parent.mkdir(parents=True, exist_ok=True)
                destino.write_text(esperado, encoding="utf-8", newline="\n")
                print(f"[escrito]  {repo}/…/references/{nombre}")
    return 1 if errores else 0


if __name__ == "__main__":
    sys.exit(main())
