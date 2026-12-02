# Changelog — Axxon Dataverse Agent

## v0.13.7 (2026-12-02)

- **Backlog local: esquema, `backlog_local.py` y contrato (FEAT-001 T-1, AB#45961).**
  - `scripts/backlog_local.py` (nuevo): lee, valida, guarda y regenera la vista del backlog local
    (`.d365-backlog/backlog.json` + `backlog.md`), hash de contenido por ítem y la regla de la fuente
    del backlog. 23 tests en `scripts/test_backlog_local.py`.
  - Contrato ADO v1.1: tags `fase0-peso-{n}` y `backlog-{id local}` en §3, y §10 «Backlog local».
  - `scripts/sync_referencias.py`: copia también scripts (encabezado `#`, destino
    `skills/<skill>/scripts/`, omite skills que no existen, `--check` controla que compilen) y lee
    los originales del repo del propio script, así que funciona desde un worktree.
  - Correcciones de la revisión (PR 4603): `ado_id` no acepta `true`; una Épica no puede quedar
    `reemplazada`; `reemplaza` se valida como lista de ids de candidatas; `tag_backlog()` arma el tag
    en minúscula; con `--raiz` explícito, la copia del contrato va a esa raíz; strategize recibe la
    copia del contrato. 28 tests.

## v0.13.6 (2026-12-02)

- **Suscripción de Azure `N/A` (AB#45574).** Un proyecto sin Azure declara `- N/A` en
  `## Azure — suscripciones`: el validador lo informa como aviso (no error) y avisa que
  `azure-function-builder` y el MCP Server propio no se pueden usar. `N/A` no se mezcla con
  suscripciones reales. Documentado en el esquema del orquestador.

## v0.13.5 (2026-12-02)

- **`.d365-project.md` suma `## Ruta documental` (AB#45563).** El orquestador la pide **al inicio** del
  uso del agente en el proyecto (una vez): ubicación de la librería de propuestas técnicas (carpeta
  local sincronizada o URL de SharePoint/OneDrive), o `N/A`. La usa el Paso 6 de
  `d365-requirements-analyst`.
- `validate_project_context.py`: la sección es opcional (aviso si falta o si es `N/A`); si está, la
  ruta no puede estar vacía y tiene que parecer una ruta o una URL.

## v0.13.4 (2026-12-02)

- **`sprint0-analyst` recupera la exclusión de preventa (AB#45564).** Al acortar la descripción en
  0.13.2 se había perdido: ahora dice explícitamente que no es para licenciamiento, responder un RFP
  ni estimación comercial (ADR-004). El RFP sigue valiendo como insumo para el análisis.
- **Contrato ADO §9 con fuente verificada (AB#45560).** Tipo de requerimiento y campo de esfuerzo de
  los 4 procesos verificados con la API de procesos de Azure DevOps; Basic → Issue / Effort deja de
  estar marcado como "a verificar". Copias regeneradas en los plugins.
- Repo: `scripts/check_descripciones.py` (AB#45566) — chequeo previo a un release: falla si alguna
  descripción de `plugin.json` o `marketplace.json` de los 5 repos supera 500 caracteres (límite
  observado: 614 no se pudo guardar, 492 sí).

## v0.13.3 (2026-11-30)

- **Referencias empaquetadas (AB#45558).** Lo que se instala de un plugin es solo su carpeta
  `plugins/<plugin>/`: las rutas a `docs/` de la raíz del repo o a ADR de otro repo no existían en
  la máquina del consultor. Ahora las skills apuntan a copias dentro del plugin.
- Nuevo `references/ado-contract.md` (copia generada del contrato ADO) y
  `references/decisiones-arquitectura.md` (resumen de ADR-004 y ADR-005). `axxon-orchestrator`, el
  validador y los agentes `delivery-manager`, `deploy-manager`, `sprint0-analyst` y
  `strategize-analyst` apuntan ahí.
- Repo: `docs/prerequisites-ado-mcp-server.md` v2 (MCP local por stdio con `-a azcli`; sin PAT),
  `docs/referencias-compartidas.md` (regla y mapa de copias) y `scripts/sync_referencias.py`
  (regenera o verifica con `--check` las copias en los 5 plugins).

## v0.13.2 (2026-11-06)

- **Descripciones de los 5 subagentes acortadas:** de 4.084 a 1.559 caracteres en total
  (~300 cada una). Se cargan en cada turno en el listado de agentes. Cada una mantiene fase,
  qué hace, cuándo usarlo y cuándo no (con el subagente que corresponde en su lugar).

## v0.13.1 (2026-11-04)

- **Fix — `validate_project_context.py` se caía en consolas Windows:** los ✅/❌/⚠️ tiraban
  `UnicodeEncodeError` con la codificación cp1252 antes de validar nada, y como es el gate
  obligatorio de `dataverse-builder` y `deploy-manager`, podía bloquear esos subagentes. El
  script ahora fuerza UTF-8 en stdout/stderr (con reemplazo si la consola no lo soporta).
  Encontrado al ejecutar por primera vez los scripts con Python real.
- Verificado ejecutando: el validador con un caso válido (modo solo DEV) y uno con 4 errores
  (wiki, ruta, rol, proceso) devuelve exactamente lo esperado.
- `.gitignore` agregado (`__pycache__/`, `*.pyc`, venvs).

## v0.13.0 (2026-11-04)

Fixes de prioridad 2 del documento de hallazgos.

- **Contexto unificado (H-01, H-04):** `.d365-project.md` es el único contexto del proyecto,
  también para el architect usado sin el supraagente (el `.d365-session.md` viejo se migra con
  confirmación). Árbol de `.d365-fases/` documentado con el caché técnico del architect en
  `fase-2-implement.md` y el nuevo `transversal.md`.
- **Modo solo DEV (H-01):** TEST y PROD aceptan `N/A`; `validate_project_context.py` lo
  informa como aviso (no error) y `deploy-manager` bloquea la promoción a un ambiente `N/A`.
  Nunca URLs ficticias para pasar la validación.
- **Trabajo transversal (H-04):** preparación/verificación sin fase SbD se loguea en
  `.d365-fases/transversal.md`, sin preguntar la fase.
- Documento de decisiones: corregida la versión de PAC CLI (H-13).

## v0.12.0 (2026-11-04)

Fixes de prioridad 1 sobre el documento de hallazgos de un consultor que usa las skills.

- **Process template (hallazgo H-10):** se elimina el supuesto Agile (`User Story` +
  `StoryPoints`). Ver contrato ADO §9 (`axxon-dataverse-agent/docs/ado-contract.md`).
  - **`docs/ado-contract.md` §9** (nueva): tabla Agile / Scrum / Basic / CMMI — tipo de
    requerimiento, campo de esfuerzo, estados (en curso, resuelto, retirar sin borrar),
    estimación y disciplina de la Task. Consultas con
    `IN GROUP 'Microsoft.RequirementCategory'`. Verificado contra Microsoft Learn (Basic +
    Effort: observado en un proyecto real, no documentado — marcado para verificar).
  - **`.d365-project.md`**: campo opcional `- Proceso:` en `## Azure DevOps`;
    `validate_project_context.py` lo valida si está y avisa si falta (sin bloquear).
  - Decisión abierta 1 (`Activity`): sigue abierta, ahora documentada por proceso.
- **Descripciones de skills acortadas (hallazgo H-02):** Claude Code carga en cada turno un
  listado de skills con presupuesto de caracteres (~1% del contexto) y, si se excede,
  descarta las descripciones de las skills menos usadas — verificado en la documentación
  oficial y en una sesión real, donde las skills de este paquete aparecían sin descripción
  (afecta la activación automática). Se reescribieron a < 300 caracteres, caso de uso
  principal primero, en bloque YAML `>-`. Total de las 35 skills axxon: 26.540 → ~6.400
  caracteres.

## v0.11.0 (2026-11-04)

Azure DevOps del proyecto como punto de encuentro entre roles y agentes (ADR-005).

- **`docs/ado-contract.md`** (nuevo): contrato único que leen y escriben todos los agentes —
  roles, tags (`procode-candidato`, `us-tecnica`, `plan-aprobado`, `build-lowcode`,
  `build-procode`, `comp-*`), comentarios con marcador (`[axx:plan-construccion v1]`,
  `[axx:aprobacion-procode v1]`, `[axx:contrato-tecnico v1]`, `[axx:handoff v1]`,
  `[axx:resultado v1]`), Tasks `[LC]`/`[PC]`, dependencias, ramas/PRs y estados. Campo
  `Activity`: decisión abierta, no se escribe.
- **`docs/ADR-005-ado-hub-workflow.md`** (nuevo).
- **`.d365-project.md`**: sección opcional `## Equipo` (persona → rol: Funcional,
  Customizador, Dev, Tech lead, PM). `validate_project_context.py` la valida solo si está
  presente (formato `persona: rol[, rol]`, roles válidos); si falta, aviso sin bloquear.
- **`delivery-manager`**: routing a `ado-dev-queue` y resumen del flujo entre roles.
- `docs/prerequisites-ado-mcp-server.md`: estado de migración a MCP actualizado.

## v0.10.0 (2026-11-04)

Soporte para desarrollo pro-code (Axxon Dataverse Architect v1.8.0-rc1 — ver ADR-006 de ese
repo).

- **`.d365-project.md`**: el `Repo` de Azure DevOps se documenta como repo único del proyecto
  (solución + código + infra + pipelines); nuevo campo opcional `Rama base` (default `main`).
  El validador no cambia (el campo es opcional y no se valida).
- **`dataverse-builder`**: describe el flujo pro-code (`build-approach-advisor`,
  `code-repo-manager`) y las tres puertas de validación.

## v0.9.0 (2026-11-04)

Soporte para el registro de ADRs del proyecto (skill `adr-recorder`, Axxon Dataverse
Architect v1.7.0-rc1 — ver ADR-005 de ese repo).

- **`.d365-project.md`**: nueva sección opcional `## Wiki de ADRs` (Wiki, Ruta raíz) en el
  schema de `axxon-orchestrator`.
- **`validate_project_context.py`**: valida la sección solo si está presente (Wiki no vacía,
  Ruta raíz empieza con `/`); si falta, emite un aviso sin bloquear el handoff Fase 1 → Fase 2.
  El parser de esta sección usa `[ \t]*` en vez de `\s*` para que un valor vacío no capture la
  línea siguiente.
- **`dataverse-builder`**: menciona `adr-recorder` y dónde se loguea un ADR registrado
  (`.d365-fases/fase-2-implement.md`).

## v0.8.1 (2026-08-21)

- **Fix crítico de carga**: el plugin no cargaba ("couldn't be loaded") desde v0.1.0. Causa
  raíz: `skills:` en el frontmatter de los 5 subagentes (`agents/*.md`) y `dependencies` en
  `plugin.json` no son campos reales del schema de Claude Code — no existe mecanismo de
  cross-linking de skills entre plugins ni de dependencias declarativas entre plugins.
  Confirmado por comparación contra plugins oficiales (`claude-plugins-official`) y contra
  `axxon-dataverse-architect`, ninguno de los cuales usa esos campos.
- Eliminado `skills:` del frontmatter de `dataverse-builder`, `strategize-analyst`,
  `sprint0-analyst`, `delivery-manager`, y `deploy-manager`. El texto en prosa de cada agente
  ya indicaba qué skill invocar por nombre (p. ej. "Delegás la ejecución técnica a la skill
  `dataverse-architect`") — eso se conserva como instrucción para que el subagente invoque la
  skill vía la tool `Skill` en runtime, en vez de un scoping declarativo inexistente.
- Eliminado `dependencies` de `plugin.json`. Los prerequisitos de instalación (que el usuario
  tenga instalados `axxon-dataverse-architect`, `axxon-strategize-suite`,
  `axxon-sprint0-suite`, `axxon-delivery-suite`) ya estaban documentados en prosa dentro de
  cada `agents/*.md` ("Prerequisito de instalación") y en el README — se mantienen como la
  única fuente de verdad, ahora que no hay campo declarativo que los reemplace.
- **Retroactivo**: todo lo documentado como `skills:`/`dependencies` reales en v0.2.0–v0.8.0
  nunca funcionó como mecanismo de carga — era metadata inerte que además rompía la
  validación del plugin. Este fix no cambia el comportamiento pretendido de ningún subagente,
  solo hace que el plugin cargue.

## v0.1.0 (2026-08-05)

Primera versión. Define la arquitectura del supraagente (ver ADR-004): 3 subagentes por fase
de consultoría (`presales-analyst`, `dataverse-builder`, `delivery-manager`), usando el
mecanismo nativo de Subagents de Claude Code (no Agent Teams — experimental y no aplica al
patrón jerárquico buscado).

### Incluido
- `plugin.json` con dependencia declarada de `axxon-dataverse-architect`.
- 3 definiciones de subagente (`agents/*.md`), cada una con su `skills:` scoping.
- Skill raíz `axxon-orchestrator` con el mapa de fases y las reglas de handoff entre ellas.

### Conocido / no bloqueante
- `presales-analyst` y `delivery-manager` dependen de skills que hoy no están empaquetadas
  como plugins — no son portables al resto del equipo todavía. `dataverse-builder` sí lo es.

### Pendiente
- Empaquetar las skills de presales (`d365-requirements-analyst`, `bpc-analyser`,
  `licensing-analyser`, `rfp-manager`, `d365crm-resoruces-estimator`) como plugin propio.
- Empaquetar las skills de delivery (`ado-daily-prep`, `ado-us-planner`) como plugin propio.
- Resolver `output-formatter` (pendiente de otro proyecto) antes de incorporarlo.

## v0.2.0 (2026-08-05)

- Empaquetados `axxon-sprint0-suite` (d365-requirements-analyst, bpc-analyser) y
  `axxon-delivery-suite` (ado-daily-prep, ado-us-planner) como plugins reales.
- Renombrado `presales-analyst` → `sprint0-analyst`, acotado su `skills:` a las 2 skills
  realmente empaquetadas (licensing-analyser, rfp-manager, d365crm-resoruces-estimator quedan
  fuera por decisión explícita — no son Sprint 0).
- `plugin.json` ahora declara `axxon-dataverse-architect`, `axxon-sprint0-suite`, y
  `axxon-delivery-suite` como `dependencies` reales.
- Los 3 subagentes son portables al equipo — resuelta la limitación documentada en v0.1.0.

## v0.3.0 (2026-08-05)

- Mapeados los 3 subagentes contra Success by Design de Microsoft (Strategize/Plan/Implement/
  Deploy/Operate): sprint0-analyst → Plan, dataverse-builder → Implement, delivery-manager →
  Implement (gobierno de sprint, en paralelo).
- Documentados como gaps explícitos: Strategize y Operate sin subagente; Deploy cubierta solo
  parcialmente por solution-packager.
- Corregidas referencias residuales a "presales-analyst" que habían quedado sin actualizar en
  dataverse-builder.md, delivery-manager.md, y README.md tras el rename de v0.2.0.

## v0.4.0 (2026-08-05)

- Numeración explícita de fases: Fase 0 Strategize, Fase 1 Plan, Fase 2 Implement, Fase 3
  Deploy, Fase 4 Operate (sin agentizar).
- Nuevo subagente `deploy-manager` (Fase 3) — reutiliza `dataverse-architect`, sin contenido
  nuevo, encuadrado para promoción/cutover en vez de construcción.
- Nuevo stub `strategize-analyst` (Fase 0) — bloqueado, `skills: []`, a la espera de empaquetar
  `axxon-strategize-suite` (licensing-analyser, rfp-manager, d365crm-resoruces-estimator).
- Nuevo mecanismo de identificación de fase por chat: cada consultor trabaja un chat por fase
  ("Fase N - Nombre"); `axxon-orchestrator` pregunta la fase si no es evidente.
- Modelo de sesión reemplazado: de un `.d365-session.md` único a `.d365-project.md` (estático,
  compartido) + `.d365-fases/fase-N-nombre.md` (un log de acciones por fase, evita condiciones
  de carrera entre fases trabajadas en paralelo).

## v0.6.0 (2026-08-07)

- sprint0-analyst now loads 7 skills (up from 4): added fdd-builder, backlog-refiner,
  fit-gap-rollup, effort-recalibration. Documented the natural sequence within an Epic and
  explicitly distinguished "estimación comercial" (out of scope, presales) from "recalibración
  de esfuerzo técnica" (in scope, Fase 1 close).
- ADR-004: added Decision 2f (skill fusion + fdd-builder naming/neutralization) and Decision
  2g (effort recalibration cycle design). Updated the Blueprint pending note to reflect that
  its 3 input pieces (fdd-builder, fit-gap-rollup, effort-recalibration) now exist.

## v0.7.0 (2026-08-07)

- sprint0-analyst now loads blueprint-builder (8th skill) - Solution Blueprint per the 10
  official Success by Design areas, closing Fase 1 formally.
- Hardened .d365-project.md into a real gate: added an explicit "Paso 0" block at the top of
  dataverse-builder, deploy-manager, and delivery-manager - runs
  validate_project_context.py before processing any user request, no exceptions, blocking
  language throughout. sprint0-analyst's handoff section treats this as a hard blocker too.
- ADR-004: added Decision 2h (formal .d365-project.md schema + validation) and Decision 2i
  (blueprint-builder design, resolving the Blueprint pending item from 2e/2f/2g).

## v0.8.0 (2026-08-18)

- Nueva doc de prerequisito: `docs/prerequisites-ado-mcp-server.md` — instrucciones
  verificadas contra el repo real (microsoft/azure-devops-mcp) para instalar el servidor MCP
  oficial de Microsoft (opción remota sin instalación, o local vía `claude mcp add`), con
  autenticación PAT recomendada por consistencia con `ADO_PAT` de `axxon-ado-connector`.
- Aclarado explícitamente que este servidor es un complemento, no un reemplazo de las 8
  skills que ya usan `ado_client.py` propio — evita que se asuma una migración implícita.
- Referenciado desde el README raíz, sección nueva "Prerequisito opcional".
- Confirmado (contra `code.claude.com/docs/en/mcp`) el comando exacto de Claude Code para la
  opción remota: `claude mcp add --transport http azure-devops https://mcp.dev.azure.com/{org}`
  — sin Node.js, sin `npx`, solo login OAuth vía `/mcp`. Corregido en el doc, que antes lo
  dejaba como "a verificar".
