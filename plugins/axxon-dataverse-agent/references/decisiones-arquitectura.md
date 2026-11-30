# Decisiones de arquitectura del supraagente (resumen empaquetado)

Resumen de los ADR que citan los agentes y la skill `axxon-orchestrator`. Los ADR completos
viven en `docs/` del repo `axxon-dataverse-agent`, que **no** viaja con el plugin. Si un ADR
cambia, se actualiza este resumen en el mismo PR.

## ADR-004 — Arquitectura del supraagente (Aceptado)

- **Subagentes**, no Agent Teams: un supraagente que delega y subagentes que reportan.
- **Un subagente por fase** de Success by Design: `strategize-analyst` (Fase 0),
  `sprint0-analyst` (Plan), `dataverse-builder` y `delivery-manager` (Implement),
  `deploy-manager` (Deploy). **Fase 4 (Operate) no está agentizada**, por decisión explícita.
- **Fase 0 = handoff Ventas → Operaciones**, después de que el cliente aprobó la propuesta:
  Kickoff Brief y backlog inicial. **RFP, licenciamiento y estimación comercial quedan fuera
  del alcance** del supraagente: son preventa. Si el usuario los pide, se dice explícitamente.
- El nombre `strategize-analyst` se mantiene aunque no mapee literalmente al "Strategize" de
  Success by Design.
- `.d365-project.md` tiene un esquema formal y se valida (`validate_project_context.py`).

## ADR-005 — ADO como hub entre roles y agentes (Aceptado; decisión 1, campo `Activity`, abierta)

- Los agentes no se hablan entre sí: se coordinan por el Azure DevOps del proyecto siguiendo
  el **contrato ADO** (`references/ado-contract.md` de este plugin).
- La US funcional es la unidad de trabajo; el pro-code son Tasks hijas `[PC]` sin asignar.
- El Plan de construcción se publica como comentario con marcador; la parte pro-code la
  aprueba el tech lead.

## Decisiones de `axxon-dataverse-architect` que citan los agentes

- **ADR-001 (canal Pipeline):** el agente construye solo en DEV; TEST y PROD se alcanzan
  únicamente por pipeline de Azure DevOps con gate de aprobación humana.
