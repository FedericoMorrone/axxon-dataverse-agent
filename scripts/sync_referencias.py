"""Copia los documentos y scripts compartidos del ecosistema dentro de cada plugin que los usa.

Las skills solo pueden leer lo que viaja en el paquete del plugin (`plugins/<plugin>/`), y cada
plugin se instala por separado. Por eso lo compartido tiene UN original en `axxon-dataverse-agent`
y una copia generada en cada plugin que lo necesita (ver docs/referencias-compartidas.md):

- documentos (`docs/*.md`)  → `plugins/<plugin>/references/<nombre>`
- scripts (`scripts/*.py`)  → `plugins/<plugin>/skills/<skill>/scripts/<nombre>`; si la skill
  todavía no existe en ese repo, se omite (la crea su propio ticket).

Los originales se leen del repo donde está este script (sirve igual desde un worktree); las copias
se escriben en los repos hermanos que están en --raiz.

Uso (desde la carpeta que contiene los repos axxon-*, o pasando --raiz):
    python axxon-dataverse-agent/scripts/sync_referencias.py           # regenera las copias
    python axxon-dataverse-agent/scripts/sync_referencias.py --check   # solo verifica, exit 1 si difieren
"""
from __future__ import annotations

import argparse
import py_compile
import sys
import tempfile
from pathlib import Path

REPO_ORIGEN = Path(__file__).resolve().parents[1]

# Documentos: original (relativo al repo de origen) -> [(repo, plugin, nombre de la copia)]
COPIAS = {
    "docs/ado-contract.md": [
        ("axxon-dataverse-agent", "axxon-dataverse-agent", "ado-contract.md"),
        ("axxon-dataverse-architect", "axxon-dataverse-architect", "ado-contract.md"),
        ("axxon-delivery-suite", "axxon-delivery-suite", "ado-contract.md"),
        ("axxon-sprint0-suite", "axxon-sprint0-suite", "ado-contract.md"),
        ("axxon-strategize-suite", "axxon-strategize-suite", "ado-contract.md"),
    ],
    "docs/prerequisites-ado-mcp-server.md": [
        ("axxon-delivery-suite", "axxon-delivery-suite", "ado-mcp-setup.md"),
        ("axxon-strategize-suite", "axxon-strategize-suite", "ado-mcp-setup.md"),
    ],
}

# Scripts: original -> [(repo, plugin, skill)]; la copia va a skills/<skill>/scripts/<nombre>.
COPIAS_SCRIPTS = {
    "scripts/backlog_local.py": [
        ("axxon-strategize-suite", "axxon-strategize-suite", "backlog-seeder"),
        ("axxon-sprint0-suite", "axxon-sprint0-suite", "backlog-refiner"),
        ("axxon-sprint0-suite", "axxon-sprint0-suite", "backlog-publisher"),
    ],
}

ENCABEZADO_MD = (
    "<!-- COPIA GENERADA — no editar acá. Original: axxon-dataverse-agent/{original}. "
    "Regenerar con axxon-dataverse-agent/scripts/sync_referencias.py -->\n\n"
)
ENCABEZADO_PY = (
    "# COPIA GENERADA — no editar acá. Original: axxon-dataverse-agent/{original}.\n"
    "# Regenerar con axxon-dataverse-agent/scripts/sync_referencias.py\n"
)


def contenido_copia(original: str, texto: str) -> str:
    encabezado = ENCABEZADO_PY if original.endswith(".py") else ENCABEZADO_MD
    return encabezado.format(original=original) + texto


def compila(texto: str) -> str | None:
    """None si el texto compila como Python; el error si no."""
    with tempfile.TemporaryDirectory() as d:
        f = Path(d) / "copia.py"
        f.write_text(texto, encoding="utf-8")
        try:
            py_compile.compile(str(f), doraise=True)
        except py_compile.PyCompileError as e:
            return str(e).strip().splitlines()[-1]
    return None


def base_repo(raiz: Path, repo: str) -> Path:
    """Dónde está `repo` dentro de `raiz`. Si la raíz es la carpeta del repo de este script, el propio
    axxon-dataverse-agent es ese repo (su worktree, si se corre desde uno); con otra raíz, `raiz/repo`."""
    if repo == "axxon-dataverse-agent" and raiz.resolve() == REPO_ORIGEN.parent:
        return REPO_ORIGEN
    return raiz / repo


def destinos(raiz: Path):
    """(original, repo, ruta de la copia, etiqueta) de todas las copias a mantener."""
    for original, lista in COPIAS.items():
        for repo, plugin, nombre in lista:
            yield original, repo, base_repo(raiz, repo) / "plugins" / plugin / "references" / nombre, f"…/references/{nombre}"
    for original, lista in COPIAS_SCRIPTS.items():
        nombre = Path(original).name
        for repo, plugin, skill in lista:
            carpeta = base_repo(raiz, repo) / "plugins" / plugin / "skills" / skill
            yield original, repo, carpeta / "scripts" / nombre, f"…/skills/{skill}/scripts/{nombre}"


def main() -> int:
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--raiz", type=Path, default=REPO_ORIGEN.parent,
                    help="Carpeta que contiene los repos axxon-* (default: la del repo de este script)")
    ap.add_argument("--check", action="store_true", help="Solo verificar; no escribe nada")
    args = ap.parse_args()

    errores = 0
    for original, repo, destino, etiqueta in destinos(args.raiz):
        if not base_repo(args.raiz, repo).is_dir():
            print(f"[omitido] {repo} no está clonado en {args.raiz}")
            continue
        if original.endswith(".py") and not destino.parent.parent.is_dir():
            print(f"[omitido] {repo}/{etiqueta}: la skill todavía no existe")
            continue
        esperado = contenido_copia(original, (REPO_ORIGEN / original).read_text(encoding="utf-8"))
        if original.endswith(".py"):
            error = compila(esperado)
            if error:
                print(f"[NO COMPILA] {repo}/{etiqueta}: {error}")
                errores += 1
                continue
        actual = destino.read_text(encoding="utf-8") if destino.exists() else None
        if actual == esperado:
            print(f"[ok]       {repo}/{etiqueta}")
        elif args.check:
            print(f"[DIFIERE]  {repo}/{etiqueta}")
            errores += 1
        else:
            destino.parent.mkdir(parents=True, exist_ok=True)
            destino.write_text(esperado, encoding="utf-8", newline="\n")
            print(f"[escrito]  {repo}/{etiqueta}")
    return 1 if errores else 0


if __name__ == "__main__":
    sys.exit(main())
