# Referencias compartidas entre plugins

**Fecha:** 2026-11-30 · **Origen:** AB#45558 (H-16)

## Problema

Lo que se instala de un plugin es solo su carpeta `plugins/<plugin>/`. Todo lo que está en
`docs/` de la raíz del repo **no viaja** al consultor, y cada plugin se instala por separado:
una skill de delivery-suite no puede leer un archivo de axxon-dataverse-agent.

## Regla

1. **Un solo original** por documento compartido, en `axxon-dataverse-agent/docs/`.
2. **Una copia generada por plugin** que lo usa, en `plugins/<plugin>/references/`. Las skills
   la referencian con ruta relativa desde su `SKILL.md` (`../../references/<archivo>`).
3. Las copias llevan un encabezado `COPIA GENERADA — no editar acá`. Se regeneran con
   `python axxon-dataverse-agent/scripts/sync_referencias.py` (con `--check` solo verifica).
4. **Scripts compartidos** (desde FEAT-001): el original vive en `axxon-dataverse-agent/scripts/`
   y la copia va a `plugins/<plugin>/skills/<skill>/scripts/` de cada skill que lo usa, con un
   encabezado `# COPIA GENERADA` en vez del comentario HTML. Si la skill todavía no existe, se
   omite. `--check` también controla que cada copia compile. (`process_map.py` sigue con sus
   copias sueltas: no entra en este esquema.)
5. Un ADR **no se copia**: la skill que necesita la decisión la cita en una o dos líneas, o el
   plugin la resume en su propio `references/` (ej. `decisiones-arquitectura.md` del architect).
6. Ninguna skill, agente ni script dentro de `plugins/` apunta a `docs/` ni a un ADR fuera
   del paquete.

## Mapa de copias

| Original | Copia | Plugins |
|---|---|---|
| `docs/ado-contract.md` | `references/ado-contract.md` | agent, architect, delivery, sprint0, strategize |
| `docs/prerequisites-ado-mcp-server.md` | `references/ado-mcp-setup.md` | delivery, strategize |
| `scripts/backlog_local.py` | `skills/<skill>/scripts/backlog_local.py` | strategize (`backlog-seeder`), sprint0 (`backlog-refiner`, `backlog-publisher`) |

El mapa vive en `scripts/sync_referencias.py` (`COPIAS` y `COPIAS_SCRIPTS`). Los originales se
leen del repo del propio script, así que se puede correr desde un worktree. Si una skill nueva necesita un
documento compartido, se agrega ahí y se regenera.

## Flujo de cambio

Cambiar el original → correr el script → un PR por repo afectado (todos con el mismo AB#).
