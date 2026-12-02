"""
validate_project_context.py — Valida el formato de `.d365-project.md` (el contexto estático
y compartido del proyecto: Dataverse, Azure DevOps definitivo, suscripciones de Azure,
publisher prefix). Se corre antes de dar por completo el handoff Fase 1 → Fase 2.

Solo valida FORMATO (URLs bien formadas, campos no vacíos, prefix correcto) — nunca valida
que las URLs/suscripciones existan de verdad o sean accesibles (eso requeriría conectividad
real, fuera del alcance de esta skill). "Formato válido" no es lo mismo que "dato correcto" —
decile esto al usuario si pregunta.

Uso:
    python validate_project_context.py .d365-project.md
"""

from __future__ import annotations

import re
import sys
from pathlib import Path
from urllib.parse import urlparse

REQUIRED_DATAVERSE_ENVS = ["DEV", "TEST", "PROD"]
EXPECTED_PREFIX = "axx"


def is_valid_url(value: str) -> bool:
    if not value or value.strip() in ("", "—", "-"):
        return False
    try:
        parsed = urlparse(value.strip())
        return parsed.scheme in ("http", "https") and bool(parsed.netloc)
    except ValueError:
        return False


def is_not_applicable(value: str | None) -> bool:
    """`N/A` declara explícitamente que el ambiente no existe (modo solo DEV)."""
    return bool(value) and value.strip().upper() in ("N/A", "NA")


def is_subscription_na(entry: str | None) -> bool:
    """`- N/A` (o `- {propósito}: N/A`) declara que el proyecto no usa Azure."""
    if not entry:
        return False
    valor = entry.rsplit(":", 1)[-1] if ":" in entry else entry
    return is_not_applicable(valor)


def check_no_azure(data: dict) -> list[str]:
    """Aviso si se declaró que el proyecto no usa Azure — no es error."""
    subs = data.get("azure_subscriptions") or []
    if len(subs) == 1 and is_subscription_na(subs[0]):
        return ["Azure — suscripciones: N/A — el proyecto no usa Azure. azure-function-builder "
                "y el MCP Server propio de Axxon (que se despliega en Azure) no se pueden usar."]
    return []


def check_dev_only(data: dict) -> list[str]:
    """Avisos para TEST/PROD declarados N/A — no son errores: bloquean la promoción."""
    na = [env for env in ("TEST", "PROD") if is_not_applicable(data["dataverse"].get(env))]
    if not na:
        return []
    return [f"Dataverse {', '.join(na)}: N/A — modo solo DEV. La promoción a "
            f"{' y '.join(na)} queda bloqueada (solution-packager / deploy-manager)."]


def is_nonempty(value: str | None) -> bool:
    return bool(value and value.strip() and value.strip() not in ("—", "-", "TBD", "TODO"))


def parse_project_context(text: str) -> dict:
    """Parser simple orientado al schema definido en axxon-orchestrator/SKILL.md — no es un
    parser de Markdown genérico, asume la estructura de secciones/bullets documentada ahí."""
    data: dict = {"dataverse": {}, "ado": {}, "azure_subscriptions": [], "prefix": None, "adr_wiki": None, "equipo": None, "ruta_documental": None}

    dataverse_section = re.search(r"## Dataverse\n(.*?)(?=\n## |\Z)", text, re.DOTALL)
    if dataverse_section:
        for env in REQUIRED_DATAVERSE_ENVS:
            m = re.search(rf"-\s*{env}:\s*(\S+)", dataverse_section.group(1))
            data["dataverse"][env] = m.group(1) if m else None

    ado_section = re.search(r"## Azure DevOps.*?\n(.*?)(?=\n## |\Z)", text, re.DOTALL)
    if ado_section:
        for field, label in [("organizacion", "Organización"), ("project", "Project"), ("repo", "Repo")]:
            m = re.search(rf"-\s*{label}:\s*(.+)", ado_section.group(1))
            data["ado"][field] = m.group(1).strip() if m else None
        # Opcional — process template (contrato ADO §9). [ \t]* para no capturar la línea siguiente.
        m = re.search(r"^[ \t]*-[ \t]*Proceso:[ \t]*(.*)$", ado_section.group(1), re.MULTILINE)
        data["ado"]["proceso"] = m.group(1).strip() if m else None

    azure_section = re.search(r"## Azure — suscripciones\n(.*?)(?=\n## |\Z)", text, re.DOTALL)
    if azure_section:
        data["azure_subscriptions"] = [
            line.strip("- ").strip()
            for line in azure_section.group(1).splitlines()
            if line.strip().startswith("-")
        ]

    prefix_section = re.search(r"## Publisher prefix\n(.*?)(?=\n## |\Z)", text, re.DOTALL)
    if prefix_section:
        m = re.search(r"-\s*(\S+)", prefix_section.group(1))
        data["prefix"] = m.group(1) if m else None

    # Opcional — solo se valida si la sección existe (la usa adr-recorder).
    wiki_section = re.search(r"## Wiki de ADRs\n(.*?)(?=\n## |\Z)", text, re.DOTALL)
    if wiki_section:
        data["adr_wiki"] = {}
        for field, label in [("wiki", "Wiki"), ("ruta", "Ruta raíz")]:
            # [ \t]* (no \s*): un valor vacío no debe capturar la línea siguiente.
            m = re.search(rf"^[ \t]*-[ \t]*{label}:[ \t]*(.*)$", wiki_section.group(1), re.MULTILINE)
            data["adr_wiki"][field] = m.group(1).strip() if m else None

    # Opcional — roles del equipo (flujo entre roles, references/ado-contract.md del plugin).
    team_section = re.search(r"## Equipo\n(.*?)(?=\n## |\Z)", text, re.DOTALL)
    if team_section:
        data["equipo"] = [
            line.strip()[1:].strip()
            for line in team_section.group(1).splitlines()
            if line.strip().startswith("-") and not line.strip()[1:].strip().startswith("(")
        ]

    # Opcional — ubicación de la documentación de referencia (la pide el orquestador al inicio).
    docs_section = re.search(r"## Ruta documental\n(.*?)(?=\n## |\Z)", text, re.DOTALL)
    if docs_section:
        m = re.search(r"^[ \t]*-[ \t]*Propuestas técnicas:[ \t]*(.*)$", docs_section.group(1), re.MULTILINE)
        data["ruta_documental"] = {"propuestas": m.group(1).strip() if m else None}

    return data


VALID_ROLES = {"funcional", "customizador", "dev", "tech lead", "pm"}
VALID_PROCESSES = {"agile", "scrum", "basic", "cmmi"}


def check_process(data: dict) -> tuple[list[str], list[str]]:
    """Proceso de ADO (opcional): ausente → aviso; presente → tiene que ser uno de los 4."""
    proceso = (data.get("ado") or {}).get("proceso")
    if proceso is None or not proceso.strip():
        return [], ["Azure DevOps — Proceso: ausente (opcional) — los agentes lo van a preguntar "
                    "antes de escribir work items. Se ve en ADO → Project settings → Process."]
    if proceso.strip().lower() not in VALID_PROCESSES:
        return [f"Azure DevOps — Proceso: '{proceso}' no soportado (válidos: Agile, Scrum, Basic, CMMI)."], []
    return [], []


def check_team(data: dict) -> tuple[list[str], list[str]]:
    """Devuelve (errores, avisos) de la sección opcional `## Equipo`.
    Ausente → aviso. Presente → cada línea `persona: rol[, rol]` con roles válidos."""
    team = data.get("equipo")
    if team is None:
        return [], ["Equipo: sección ausente (opcional) — los agentes van a preguntar el rol una vez por sesión."]
    if not team:
        return ["Equipo: la sección existe pero no lista a nadie."], []

    errors = []
    for i, entry in enumerate(team, 1):
        if ":" not in entry:
            errors.append(f"Equipo #{i}: '{entry}' — formato esperado 'persona: rol'.")
            continue
        persona, roles_raw = entry.rsplit(":", 1)
        if not is_nonempty(persona):
            errors.append(f"Equipo #{i}: falta la persona.")
        roles = [r.strip().lower() for r in roles_raw.split(",") if r.strip()]
        if not roles:
            errors.append(f"Equipo #{i}: falta el rol de '{persona.strip()}'.")
        for r in roles:
            if r not in VALID_ROLES:
                errors.append(
                    f"Equipo #{i}: rol '{r}' no válido para '{persona.strip()}' "
                    f"(válidos: Funcional, Customizador, Dev, Tech lead, PM)."
                )
    return errors, []


def check_ruta_documental(data: dict) -> tuple[list[str], list[str]]:
    """Sección opcional `## Ruta documental`. Ausente → aviso. `N/A` → declarado sin librería.
    Presente → `- Propuestas técnicas:` con una ruta local o una URL (no se verifica el acceso)."""
    docs = data.get("ruta_documental")
    if docs is None:
        return [], ["Ruta documental: sección ausente (opcional) — el orquestador la pide al inicio; "
                    "sin ella, d365-requirements-analyst omite el Paso 6 (librería de propuestas técnicas)."]
    valor = docs.get("propuestas")
    if not is_nonempty(valor):
        return ["Ruta documental — Propuestas técnicas: falta o está vacío (usá N/A si no hay librería)."], []
    if valor.strip().upper() == "N/A":
        return [], ["Ruta documental — Propuestas técnicas: N/A — el Paso 6 de d365-requirements-analyst se omite."]
    if not (valor.startswith(("http://", "https://")) or re.match(r"^([A-Za-z]:[\\/]|[\\/]|~|\.)", valor)):
        return [f"Ruta documental — Propuestas técnicas: '{valor}' no parece una ruta ni una URL."], []
    return [], []


def check_adr_wiki(data: dict) -> tuple[list[str], list[str]]:
    """Devuelve (errores, avisos) de la sección opcional `## Wiki de ADRs`.
    Ausente → solo aviso (no bloquea el handoff). Presente pero mal formada → error."""
    wiki = data.get("adr_wiki")
    if wiki is None:
        return [], ["Wiki de ADRs: sección ausente (opcional) — adr-recorder la va a pedir cuando haga falta."]

    errors = []
    if not is_nonempty(wiki.get("wiki")):
        errors.append("Wiki de ADRs — Wiki: falta o está vacío.")
    ruta = wiki.get("ruta")
    if not is_nonempty(ruta):
        errors.append("Wiki de ADRs — Ruta raíz: falta o está vacío.")
    elif not ruta.startswith("/"):
        errors.append(f"Wiki de ADRs — Ruta raíz: '{ruta}' debe empezar con '/' (ej. /Arquitectura/ADRs).")
    return errors, []


def validate(data: dict) -> list[str]:
    """Devuelve la lista de errores — vacía significa que el formato está OK."""
    errors = []

    for env in REQUIRED_DATAVERSE_ENVS:
        value = data["dataverse"].get(env)
        if env != "DEV" and is_not_applicable(value):
            continue  # modo solo DEV: TEST/PROD = N/A es válido (ver check_dev_only)
        if not is_nonempty(value):
            errors.append(f"Dataverse {env}: falta o está vacío.")
        elif not is_valid_url(value):
            errors.append(f"Dataverse {env}: '{value}' no tiene forma de URL válida (falta https:// o el dominio).")

    for field, label in [("organizacion", "Organización"), ("project", "Project"), ("repo", "Repo")]:
        if not is_nonempty(data["ado"].get(field)):
            errors.append(f"Azure DevOps — {label}: falta o está vacío.")

    subs = data["azure_subscriptions"]
    if not subs:
        errors.append("Azure — suscripciones: no hay ninguna listada (se necesita al menos una, "
                      "o `- N/A` si el proyecto no usa Azure).")
    elif any(is_subscription_na(s) for s in subs):
        if len(subs) > 1:
            errors.append("Azure — suscripciones: `N/A` declara que el proyecto no usa Azure; "
                          "no se mezcla con suscripciones reales.")
    else:
        for i, sub in enumerate(subs, 1):
            if not is_nonempty(sub):
                errors.append(f"Azure — suscripción #{i}: entrada vacía.")

    prefix = data.get("prefix")
    if not is_nonempty(prefix):
        errors.append("Publisher prefix: falta o está vacío.")
    elif prefix.rstrip("_") != EXPECTED_PREFIX:
        errors.append(
            f"Publisher prefix: '{prefix}' — se esperaba '{EXPECTED_PREFIX}_' (convención fija "
            f"del proyecto, no una preferencia). Si es intencional, confirmalo explícitamente "
            f"con el usuario antes de seguir, no lo corrijas en silencio."
        )

    return errors


def main() -> int:
    # En consolas Windows (cp1252) los ✅/❌/⚠️ tiraban UnicodeEncodeError y el gate fallaba
    # sin validar nada. Forzamos UTF-8 y, si la consola no lo soporta, reemplazo.
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass

    if len(sys.argv) != 2:
        print("Uso: python validate_project_context.py .d365-project.md", file=sys.stderr)
        return 1

    path = Path(sys.argv[1])
    if not path.exists():
        print(f"ERROR: no existe '{path}'. Todavía no se completó el contexto del proyecto.", file=sys.stderr)
        return 1

    text = path.read_text(encoding="utf-8")
    data = parse_project_context(text)
    errors = validate(data)
    wiki_errors, warnings = check_adr_wiki(data)
    errors += wiki_errors
    team_errors, team_warnings = check_team(data)
    errors += team_errors
    warnings += team_warnings
    proc_errors, proc_warnings = check_process(data)
    errors += proc_errors
    warnings += proc_warnings
    docs_errors, docs_warnings = check_ruta_documental(data)
    errors += docs_errors
    warnings += docs_warnings
    warnings += check_dev_only(data)
    warnings += check_no_azure(data)

    for w in warnings:
        print(f"⚠️  {w}")

    if errors:
        print(f"❌ '{path}' tiene {len(errors)} problema(s) de formato — NO dar por completo el handoff:\n")
        for e in errors:
            print(f"  - {e}")
        return 1

    print(f"✅ '{path}' pasa la validación de formato.")
    print("   Recordatorio: esto valida FORMATO, no que los datos sean correctos ni que las")
    print("   URLs/suscripciones existan de verdad — confirmar eso sigue siendo responsabilidad")
    print("   de quien completó el archivo.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
