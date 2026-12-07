# FEAT-001 — Backlog local en Fase 0 y Fase 1, publicado a ADO al final

| Campo | Valor |
|---|---|
| origen | Idea AB#45443, Federico Morrone, 2026-11-25: «Permitir que el agente de Dataverse en la etapa incical, cree estructura de ADO en md hasta que esté disponible el ADO del proyecto». Se suman AB#45568 y AB#45571 (MAnastasio, 2026-11-26, prueba de campo de las skills), unificadas en el triage del 2026-12-02. |
| status | approved |
| decisor | Federico Morrone |
| tshirt | L — cambia skills en 3 repos (agent, strategize, sprint0), regenera copias del contrato en 5, y suma una skill nueva con su script de publicación |
| ado | Feature AB#45958 · plan AB#45957 · Ola 0: T-1 AB#45961 (cerrado) · Ola 1 publicada: T-2 AB#45995, T-3 AB#45996, T-4 AB#45997, T-5 AB#45998, T-6 AB#45999 |
| relación | Resuelve AB#45443, AB#45568 y AB#45571. Define el formato que usan los tickets AB#45570 (formato de Historia) y AB#45577 (FDD desde Historias). Fuera de alcance: migrar a MCP la lectura de ADO de sprint0 (ticket aparte). |
| momento | Hay proyectos arrancando sin el ADO del cliente (AB#45568): sin esto, el backlog de Fase 0/1 queda en el chat o se rehace a mano. |
| grill | 2026-12-02T12:08:13-03:00 |

---

## Contexto — medido el 2026-12-02, no supuesto

| Hueco | Evidencia | Consecuencia |
|---|---|---|
| Ninguna skill guarda ni lee el backlog desde archivos del proyecto | Inventario de los 4 plugins: todo lo que consume Historias las trae de ADO por `ado_client.py` o por MCP; el único insumo local es `.d365-project.md` (configuración) | Sin ADO del cliente, el trabajo de Fase 0/1 no queda en ningún lado |
| 6 skills de Fase 0/1 no funcionan sin ADO | `backlog-seeder` (crea vía MCP, `SKILL.md:70-75`), `backlog-refiner` (`refine_epic.py:142-160` consulta la Épica incluso en `--dry-run`), `refinement-prep` (`fetch_epic_context.py:69-80`), `fit-gap-rollup` (`build_fitgap_rollup.py:35-67`), `effort-recalibration` (`build_recalibration.py:57-86`), área 6 de `blueprint-builder` (`build_blueprint_html.py:78-97`) | Fase 0 y Fase 1 quedan bloqueadas hasta tener ADO |
| Dos formatos intermedios sueltos y ninguno se guarda | `plan_backlog.py:128-172` (plan en formato de llamada MCP) y `historias.json` de `refine_epic.py:24-42`; `d365-requirements-analyst` entrega Markdown en el chat (`SKILL.md:176-192`) | No hay un formato canónico del backlog |
| Publicar hoy puede duplicar | `backlog-seeder` no controla duplicados; `backlog-refiner` distingue candidatas por tag y estado (`SKILL.md:71-74`) | Republicar desde archivos sin un id de ADO guardado duplica work items |
| Precedente offline: lo dispara la falla, no el usuario | `adr-recorder/SKILL.md:64-65,210-219`: guarda `.d365-adr/pendiente-*.md` si el MCP no responde y ofrece publicar en la sesión siguiente; el número se asigna al publicar | Patrón reutilizable; le falta evitar el doble publicado del mismo pendiente |
| Gherkin en dos formas | `d365-requirements-analyst` y `refine_epic.py` usan una línea `GIVEN … WHEN … THEN`; las plantillas de proyecto, bloque Dado/Cuando/Entonces (AB#45570, H-30) | Formato inconsistente entre skills y entregables |
| El peso de Fase 0 no está en el contrato | Tag `fase0-peso-{n}` solo en `plan_backlog.py:146`; no figura en `docs/ado-contract.md` §3 | El contrato no describe un dato que `effort-recalibration` necesita |
| Dos vías de acceso a ADO | 5 skills de sprint0 con `ado_client.py` + `ADO_PAT`; strategize, delivery y architect solo MCP | Queda fuera de esta Feature (decisión 6) |
| El contexto del proyecto no existe todavía en Fase 0/1 | `axxon-orchestrator/SKILL.md:151-157`: `.d365-project.md` se crea o confirma en el handoff Fase 1 → 2; antes solo se pide `## Ruta documental` | La fuente del backlog no puede depender de datos que recién se cargan en el handoff |

### Decisiones de Federico Morrone (2026-12-02)

1. **Partición: una Feature, tres olas.** Ola 1: formato del backlog local y escritura local en
   `backlog-seeder`, `d365-requirements-analyst` y `backlog-refiner`. Ola 2: publicación a ADO
   idempotente. Ola 3: `refinement-prep`, `fit-gap-rollup`, `effort-recalibration` y el área 6
   de `blueprint-builder` leen del backlog local. Cada ola se puede mergear sola; el valor
   completo llega con la ola 2.
   _Descartadas:_ dos Features (local + publicación / lectores), tres Features en un Epic, no
   partir.
2. **Formato: JSON + vista `.md`.** La verdad del backlog local es un archivo JSON; la vista del
   backlog es un `.md` que se regenera a partir de él y no se edita. Los cambios van al JSON,
   normalmente pidiéndoselos al agente.
   _Descartadas:_ un `.md` por ítem con frontmatter (propuesta de AB#45570), un único
   `backlog.md`.
3. **Fuente del backlog: automática.** Si no hay ADO del proyecto disponible, las skills trabajan
   sobre el backlog local; si lo hay, sobre ADO. La skill dice siempre en qué fuente está
   trabajando. [instrucciones]
   _Descartadas:_ declararlo en `.d365-project.md`, fijarlo por fase.
4. **Publicar: una skill nueva.** Lee el backlog local, muestra la vista previa (crear /
   actualizar / sin cambios), pide OK, publica por el MCP oficial y guarda el id de ADO en el
   backlog local. Republicar no duplica. Un solo publicador para Fase 0 y Fase 1. [instrucciones]
   _Descartadas:_ que cada skill publique lo suyo, importación manual por CSV.
5. **Después de publicar, ADO manda.** Lo publicado queda con su id de ADO y pasa a ser de solo
   lectura en local; los cambios se hacen en ADO. No hay sincronización de vuelta. Lo no
   publicado sigue editable en local.
   _Descartadas:_ que mande el local (pisa cambios hechos en ADO), sincronización en los dos
   sentidos.
6. **Lectura de ADO en sprint0: no se migra al MCP en esta Feature.** La ola 3 agrega la lectura
   local y deja intacta la vía ADO actual (`ado_client.py` + `ADO_PAT`). La migración va como
   ticket aparte.
   _Descartada:_ migrar en la ola 3.
7. **Criterios de aceptación: bloque Dado/Cuando/Entonces**, en español, con «Y» para pasos
   extra. En el JSON se guardan estructurados; el texto se arma al mostrar y al publicar. Se
   adaptan `d365-requirements-analyst` y `backlog-refiner`.
   _Descartadas:_ una línea GIVEN/WHEN/THEN, los dos formatos a elección del proyecto.
8. **La skill de publicación vive en `axxon-sprint0-suite`**, junto a `backlog-refiner`.
   `backlog-seeder` (strategize) la invoca si está instalada o indica instalarla.
   _Descartadas:_ `axxon-dataverse-agent`, `axxon-strategize-suite`.

Revisión del plan (2026-12-02): 16 hallazgos, 15 aplicados.

### Decisiones de diseño derivadas

Criterio propio, para que el decisor tache lo que no comparta:

- **Dónde vive:** `.d365-backlog/backlog.json` (verdad) y `.d365-backlog/backlog.md` (vista), en
  la raíz del proyecto del cliente, junto a `.d365-project.md` y `.d365-fases/`.
- **Qué guarda el JSON:** Épicas (id local `EP-NN`, proceso BPC, enfoque, peso de Fase 0) e
  Historias (id local `US-NN`, Épica, tipo `candidata` o `real`, título, «como / quiero / para»,
  tareas, criterios estructurados, consideraciones D365, fit/gap, esfuerzo, `procode_candidato`,
  `us_tecnica`, `gap_id` opcional). Cada ítem lleva estado local (`borrador`, `reemplazada`,
  `publicada`) y, una vez publicado, su id de ADO.
- **Esfuerzo neutral:** el JSON guarda `esfuerzo` sin nombre de campo; al publicar se mapea a
  StoryPoints, Effort o Size con `process_map.py` y el proceso del proyecto.
- **Regla de la fuente automática:** se trabaja contra ADO si hay organización y proyecto de ADO
  (indicados al invocar la skill, o en `## Azure DevOps` de `.d365-project.md`, que en Fase 0/1
  puede tener solo esas dos líneas) **y** el MCP de ADO responde; si falta alguna de las dos
  cosas, en local. No depende de que `.d365-project.md` esté completo, porque eso recién pasa en
  el handoff Fase 1 → 2. Si cae a local por falla del MCP, la skill lo dice y queda en el log de
  fase; nunca cambia de fuente en silencio. Si existe un backlog local con ítems sin publicar y
  ADO está disponible, la skill ofrece publicar, no lo hace sola. [instrucciones]
- **Candidatas no publicadas:** cuando `backlog-refiner` las reemplaza en local, quedan con
  estado `reemplazada` y no se publican. Las ya publicadas siguen la regla del contrato §9
  (Removed, Closed o tag `reemplazada-fase1`), aplicada por el publicador.
- **Vista previa del publicador** (aclara la decisión 4, sin reescribirla): cada ítem sale como
  crear, sin cambios, bloqueado (publicado y cambiado en local) o retirar (candidata ya publicada
  que reemplazó una Historia real). No hay «actualizar»: lo publicado no se toca (decisión 5).
- **Solo lectura después de publicar, controlado en código:** al publicar se guarda un hash del
  ítem; si cambió en local después, el publicador lo informa («cambiado en local, editalo en
  ADO») y no lo sobrescribe. [instrucciones]
- **El contrato ADO suma:** el tag `fase0-peso-{n}` en §3 (hoy solo en `plan_backlog.py:146`) y una
  sección nueva sobre el backlog local y su publicación.
- **Fase 2 queda en ADO:** `ado-us-planner`, `ado-dev-queue` y `ado-daily-prep` no cambian. El ADO
  del proyecto es requisito del handoff Fase 1 → 2 (`axxon-orchestrator`).
- **AB#45570 entra en la Ola 1 (T-3) y AB#45577 en la Ola 3 (T-10):** el formato de Historia es
  el esquema JSON de esta Feature (no un `.md` por Historia), y el FDD toma las Historias del
  backlog local por `gap_id`.
- **Pilar instrucciones:** lo que rompe algo si el agente no obedece (no duplicar al publicar, no
  pisar ADO, validar el esquema) va en código: un script que valida el JSON y regenera la vista,
  y un plan de publicación determinista (crear / sin cambios / bloqueado / retirar). El prompt
  solo pide confirmación y explica. [instrucciones]
- **Pilar evals:** casos de comportamiento para lo que cambia: (a) sin ADO, el seeder escribe en
  local y lo avisa; (b) MCP caído a mitad de Fase 1, la skill cae a local y lo dice; (c)
  republicar después de una publicación parcial no duplica; (d) el analyst produce criterios
  Dado/Cuando/Entonces; (e) un ítem publicado y editado en local no se sobrescribe. El formato
  de los casos, en `referencia/evals.md` del método. (a), (b) y (d) son evals (T-6, Ola 1); (c) y
  (e) son lógica determinista del publicador y van como tests de `publicar_backlog.py` (T-7). [evals]

---

## Tickets

Rutas: `AG` = `axxon-dataverse-agent`, `ST` = `axxon-strategize-suite/plugins/axxon-strategize-suite/skills`,
`S0` = `axxon-sprint0-suite/plugins/axxon-sprint0-suite/skills`. El nivel es el que da
`nivel_revision.py --archivos` sobre los archivos del ticket (un techo: el del PR lo da el diff;
para archivos que todavía no existen es un piso).

**Línea de base** (medida el 2026-12-02, producto vivo): `grep -rlE "d365-backlog"` sobre `ST` y
`S0` → **0 archivos**; `refine_epic.py --dry-run` **no corre sin ADO**: consulta la Épica con
`client.get_work_item` antes del `if dry_run` (`refine_epic.py:142-160`). La verificación 1 vuelve
a medir lo mismo.

### Ola 0 — Pieza común · 1 ticket

- **T-1 — Esquema del backlog local, `backlog_local.py` y contrato.** (AB#45961)
  - `AG/docs/ado-contract.md`: sección nueva «Backlog local» (archivos `.d365-backlog/`, esquema,
    estados `borrador` / `reemplazada` / `publicada`, regla de la fuente automática, publicación,
    solo lectura después de publicar, tag `backlog-<id local>`) y el tag `fase0-peso-{n}` en §3.
    Copias regeneradas en los 4 plugins que las tienen.
  - `AG/scripts/backlog_local.py` (nuevo): **original** del script; es el primer script con
    original y copias controladas (`process_map.py` sigue como hoy, con copias sueltas). Cargar,
    validar (ids únicos, Épica existente, `fit_gap` válido, criterios con dado, cuando y
    entonces), guardar, regenerar la vista `.md`, hash por ítem y `fuente_backlog()` con la regla
    de las derivadas. Tests en `AG/scripts/test_backlog_local.py`.
  - `AG/scripts/sync_referencias.py`: copia también scripts, con un encabezado propio de `.py`
    (comentario `#`, no el `<!-- -->` de los `.md`) y destinos en `skills/*/scripts/`
    (seeder, refiner, publisher), y `--check` los controla.
  - Nivel: hasta `seguridad` (lee y escribe archivos). Doc de usuario:
    `AG/docs/referencias-compartidas.md`.
  - *Mutación:* un backlog con dos `US-01`, o un criterio sin «entonces», pasa la validación;
    o la vista regenerada difiere entre dos corridas sobre el mismo JSON; o una copia `.py`
    generada no compila.

### Ola 1 — Trabajar sin ADO · 5 tickets

- **T-2 — `backlog-seeder` escribe el backlog local.** (AB#45995) *Tracer bullet.* `ST/backlog-seeder/SKILL.md`
  y `scripts/plan_backlog.py`: con fuente local, el plan se guarda como Épicas (con peso de
  Fase 0) y candidatas en `.d365-backlog/backlog.json` y se regenera la vista; con fuente ADO,
  sin cambios, salvo que si hay un backlog local con ítems sin publicar ofrece
  `backlog-publisher` antes de seguir y no escribe en ADO por su cuenta lo que está en local.
  La skill dice en qué fuente trabajó. Nivel: hasta `seguridad`. Doc de usuario: `README.md` de
  strategize (sección del MCP). *Mutación:* sin ADO, termina sin `backlog.json`; correrlo dos
  veces duplica las Épicas; o con ítems pendientes y ADO disponible crea en ADO sin la vista
  previa.
- **T-3 — `d365-requirements-analyst`: criterios Dado/Cuando/Entonces y Historias en el backlog
  local.** (AB#45996) `S0/d365-requirements-analyst/SKILL.md`: formato de criterios en bloque (con «Y»); con
  fuente local, las Historias reales se guardan en el backlog local (tipo `real`, con su Épica y
  `gap_id` si hay). Resuelve la US 45570 (ya existe). Nivel: `codigo`. Doc de usuario: ninguna (la skill es la
  doc). *Mutación:* el caso de eval (d) de T-6 da un criterio en una línea GIVEN/WHEN/THEN.
- **T-4 — `backlog-refiner` lee y refina sobre el backlog local.** (AB#45997) `S0/backlog-refiner/SKILL.md` y
  `scripts/refine_epic.py`: con fuente local, toma las Historias del backlog local, marca las
  candidatas no publicadas como `reemplazada` y no consulta ADO (tampoco en `--dry-run`); con
  fuente ADO, arma el texto de los criterios desde la estructura y, si hay ítems locales sin
  publicar, ofrece `backlog-publisher` antes de seguir. Nivel: hasta `seguridad`. Doc de
  usuario: ninguna. *Mutación:* refinar en local deja candidatas en `borrador` o llama a
  `AdoClient`; o con ítems pendientes y ADO disponible escribe en ADO sin la vista previa.
- **T-5 — Orquestador: carpeta y registro del cambio de fuente.** (AB#45998)
  `AG/plugins/axxon-dataverse-agent/skills/axxon-orchestrator/SKILL.md`: `.d365-backlog/` en la
  estructura de archivos, y registrar en el log de fase cada vez que una skill cae a local. La
  regla de la fuente vive en `fuente_backlog()` (T-1) y en una frase de cada skill. Nivel:
  `codigo`. Doc de usuario: ninguna. *Mutación:* el caso de eval (b) de T-6 cae a local sin
  avisarlo ni registrarlo.
- **T-6 — Casos de eval de comportamiento.** (AB#45999) `evals/casos/` en strategize y en sprint0, con el
  formato de `referencia/evals.md` del método: (a) sin ADO, el seeder escribe en local y lo
  avisa; (b) MCP caído a mitad de Fase 1, la skill cae a local y lo dice; (d) el analyst produce
  criterios Dado/Cuando/Entonces. Nivel: `docs`. Doc de usuario: ninguna. *Mutación:* revertir
  T-3 hace fallar (d); revertir el aviso de T-2 hace fallar (a).

### Ola 2 — Publicar a ADO · 1 ticket

- **T-7 — Skill `backlog-publisher` y `publicar_backlog.py`.** `S0/backlog-publisher/SKILL.md` y
  `scripts/publicar_backlog.py` (nuevos): plan determinista por ítem (crear / sin cambios /
  bloqueado si cambió en local después de publicar / retirar candidata ya publicada según §9
  del contrato), con los `fields` del MCP según el proceso (`process_map.py`); Épicas antes que
  Historias, link padre; `--registrar <id_local> <ado_id>` guarda el id y el hash apenas se crea
  cada ítem. Cada work item publicado lleva el tag `backlog-<id local>`, para encontrar
  huérfanos si una publicación se corta. Vista previa y OK antes de escribir. Tests en
  `scripts/test_publicar_backlog.py`, incluidos (c) republicar después de una publicación
  parcial no duplica y (e) un ítem publicado y editado en local no se sobrescribe. Resuelve
  la US 45571 (ya existe). Nivel: hasta `seguridad`. Doc de usuario: `README.md` de sprint0. *Mutación:*
  después de registrar, una segunda corrida del plan da «crear» en vez de «sin cambios»; o un
  ítem publicado y editado en local no sale «bloqueado».

### Ola 3 — Reportes de cierre desde el backlog local · 3 tickets · Backlog

Diferida hasta medir demanda: los reportes de cierre se corren con ADO ya disponible (el handoff
Fase 1 → 2 lo exige).

- **T-8 — `fit-gap-rollup` y `effort-recalibration` leen el backlog local.**
  `S0/fit-gap-rollup/` (SKILL.md y `scripts/build_fitgap_rollup.py`) y
  `S0/effort-recalibration/` (SKILL.md y `scripts/build_recalibration.py`): con fuente local, los
  mismos cálculos desde el JSON (clasificación, esfuerzo, Épica, peso de Fase 0). Si el backlog
  está partido (ítems locales sin publicar y otros en ADO), lo detectan y lo dicen en el reporte
  en vez de dar totales incompletos. La vía ADO no cambia. Nivel: hasta `seguridad`. Doc de
  usuario: ninguna. *Mutación:* con un backlog local de ejemplo, el porcentaje por clasificación
  o el total de Fase 1 difieren del cálculo a mano; una Épica sin peso de Fase 0 entra en el
  total; o un backlog partido sale sin aviso.
- **T-9 — `blueprint-builder` (área 6) y `refinement-prep` leen el backlog local.**
  `S0/blueprint-builder/` (SKILL.md y `scripts/build_blueprint_html.py`) y `S0/refinement-prep/`
  (SKILL.md y `scripts/fetch_epic_context.py`). La vía ADO no cambia. Nivel: hasta `seguridad`.
  Doc de usuario: ninguna. *Mutación:* sin ADO, el área 6 sale «requiere intervención humana»
  aunque el backlog local tenga Historias.
- **T-10 — `fdd-builder` toma las Historias del backlog local por `gap_id`.** Es la US 45577 (ya existe).
  `S0/fdd-builder/` (SKILL.md y `scripts/build_fdd_html.py`): arma el diccionario del FDD con las
  Historias reales que comparten `gap_id`. Nivel: hasta `seguridad`. Doc de usuario:
  `references/secciones_guia.md`. *Mutación:* una Historia con otro `gap_id` aparece en el FDD.

---

## Verificación

1. **Probe al cierre:** `grep -rlE "d365-backlog"` sobre `ST` y `S0` lista los archivos de seeder,
   analyst, refiner y publisher (línea de base: 0 archivos, 2026-12-02); `refine_epic.py` corre
   en fuente local sin `ADO_PAT` ni red (línea de base: no corre).
2. `python AG/scripts/test_backlog_local.py` → todos OK, incluidos los casos de la mutación de T-1.
3. **Recorrido sin ADO** en un proyecto de prueba sin ADO configurado: seeder → analyst →
   refiner dejan `.d365-backlog/backlog.json` válido (`backlog_local.py --validar` sale con 0) y
   la vista regenerada; ninguna skill intentó llamar al MCP de ADO.
4. `python S0/backlog-publisher/scripts/test_publicar_backlog.py` → todos OK, incluidos (c) y (e).
   Sobre el backlog del punto 3, `publicar_backlog.py --plan` da N «crear»; después de publicar y
   registrar, 0 «crear»; editar en local un ítem publicado lo pasa a «bloqueado».
5. **Publicación real** en un proyecto ADO de prueba: una WIQL por el tag `backlog-*` cuenta
   exactamente los ítems publicados; republicar no cambia la cuenta.
6. **Evals:** `correr.py` del método con los casos (a), (b) y (d) de T-6 → exit 0.
7. `sync_referencias.py --check`, `check_descripciones.py` y `claude plugin validate` en los 5
   repos → OK.
8. **Fase 2 sin cambios:** ninguna skill ni script de `axxon-delivery-suite` cambia (solo su copia
   generada del contrato).

---

## Riesgos

**★ R1 — La fuente automática parte el trabajo.** Si el MCP de ADO falla a mitad de Fase 1, una
parte queda en local y otra en ADO sin que nadie lo decida.
*Mitigación:* la skill avisa y el cambio de fuente queda en el log de fase (T-5); al volver ADO
se ofrece publicar (T-2, T-4); el caso de eval (b) lo controla; los lectores de la Ola 3
detectan un backlog partido.

**R2 — Duplicados si una publicación se corta.** Un ítem creado en ADO sin su id registrado se
volvería a crear.
*Mitigación:* el id se registra apenas se crea cada ítem, y el tag `backlog-<id local>` permite
encontrar huérfanos antes de republicar (T-7).

**R3 — El JSON no es cómodo de editar a mano.** El consultor depende del agente para cambiar el
backlog local.
*Mitigación:* la vista `.md` para leer, errores de validación en llano y el agente como forma
normal de editar (decisión 2).

**R4 — Las copias de `backlog_local.py` se desincronizan.** Va a haber una por carpeta `scripts/`
que lo use, en dos repos.
*Mitigación:* `sync_referencias.py` las regenera y `--check` las controla (T-1, verificación 7).

**R5 — El cambio de formato de los criterios rompe a quien lee el texto en ADO.** Las Historias ya
publicadas tienen GIVEN/WHEN/THEN en una línea.
*Mitigación:* el texto se arma al publicar; lo ya publicado no se reescribe (decisión 5).

**R6 — Mientras la Ola 3 espera, los reportes de cierre no ven el backlog local.** Si un proyecto
cierra la Fase 1 sin haber publicado, fit/gap, recalibración y blueprint quedan sin datos.
*Mitigación:* publicar antes de cerrar la Fase 1 (lo ofrecen T-2 y T-4); si aparece el caso, se
saca la marca de la Ola 3.

---

## Qué NO se hace

- Migrar al MCP la lectura de ADO de las skills de sprint0 (`ado_client.py` + `ADO_PAT`):
  ticket aparte (decisión 6).
- Traer cambios de ADO al backlog local, ni actualizar en ADO un ítem ya publicado (decisión 5).
- Backlog local para Fase 2: `ado-us-planner`, `ado-dev-queue` y `ado-daily-prep` siguen en ADO.
- Editar la vista `.md` (decisión 2).
- Borrar el backlog local después de publicar: queda como registro, de solo lectura.
- Unificar el modo offline de `adr-recorder` con este backlog local.
- Pasar `process_map.py` al esquema de original y copias controladas.
