# FEAT-001 — Backlog local en Fase 0 y Fase 1, publicado a ADO al final

| Campo | Valor |
|---|---|
| origen | Idea AB#45443, Federico Morrone, 2026-11-25: «Permitir que el agente de Dataverse en la etapa incical, cree estructura de ADO en md hasta que esté disponible el ADO del proyecto». Se suman AB#45568 y AB#45571 (MAnastasio, 2026-11-26, prueba de campo de las skills), unificadas en el triage del 2026-12-02. |
| status | draft |
| decisor | Federico Morrone |
| tshirt | L |
| ado | pendiente |
| relación | Resuelve AB#45443, AB#45568 y AB#45571. Define el formato que usan los tickets AB#45570 (formato de Historia) y AB#45577 (FDD desde Historias). Fuera de alcance: migrar a MCP la lectura de ADO de sprint0 (ticket aparte). |
| momento | Hay proyectos arrancando sin el ADO del cliente (AB#45568): sin esto, el backlog de Fase 0/1 queda en el chat o se rehace a mano. |
| grill | 2026-12-02T12:08:13-03:00 |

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
   trabajando.
   _Descartadas:_ declararlo en `.d365-project.md`, fijarlo por fase.
4. **Publicar: una skill nueva.** Lee el backlog local, muestra la vista previa (crear /
   actualizar / sin cambios), pide OK, publica por el MCP oficial y guarda el id de ADO en el
   backlog local. Republicar no duplica. Un solo publicador para Fase 0 y Fase 1.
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
- **Regla de la fuente automática:** se trabaja en local si no hay `## Azure DevOps` con Project
  en `.d365-project.md`, o si el MCP de ADO no responde. Si cae a local por falla del MCP, la
  skill lo dice y lo registra en el log de fase; nunca cambia de fuente en silencio. Si existe
  un backlog local con ítems sin publicar y ADO está disponible, la skill ofrece publicar, no lo
  hace sola.
- **Candidatas no publicadas:** cuando `backlog-refiner` las reemplaza en local, quedan con
  estado `reemplazada` y no se publican. Las ya publicadas siguen la regla del contrato §9
  (Removed, Closed o tag `reemplazada-fase1`), aplicada por el publicador.
- **Solo lectura después de publicar, controlado en código:** al publicar se guarda un hash del
  ítem; si cambió en local después, el publicador lo informa («cambiado en local, editalo en
  ADO») y no lo sobrescribe.
- **El contrato ADO suma:** el tag `fase0-peso-{n}` en §3 (hoy solo en `plan_backlog.py:146`) y una
  sección nueva sobre el backlog local y su publicación.
- **Fase 2 queda en ADO:** `ado-us-planner`, `ado-dev-queue` y `ado-daily-prep` no cambian. El ADO
  del proyecto es requisito del handoff Fase 1 → 2 (`axxon-orchestrator`).
- **AB#45570 y AB#45577 quedan como tickets de la ola 1 en adelante:** el formato de Historia es
  el esquema JSON de esta Feature (no un `.md` por Historia), y el FDD toma las Historias del
  backlog local por `gap_id`.
- **Pilar instrucciones:** lo que rompe algo si el agente no obedece (no duplicar al publicar, no
  pisar ADO, validar el esquema) va en código: un script que valida el JSON y regenera la vista,
  y un plan de publicación determinista (crear / actualizar / sin cambios / bloqueado). El prompt
  solo pide confirmación y explica.
- **Pilar evals:** casos de comportamiento para lo que cambia: (a) sin ADO, el seeder escribe en
  local y lo avisa; (b) MCP caído a mitad de Fase 1, la skill cae a local y lo dice; (c)
  republicar después de una publicación parcial no duplica; (d) el analyst produce criterios
  Dado/Cuando/Entonces; (e) un ítem publicado y editado en local no se sobrescribe. El formato
  de los casos, en `referencia/evals.md` del método; los arma `/metodo:to-spec`.

## Tickets

## Verificación

## Riesgos

## Qué NO se hace
