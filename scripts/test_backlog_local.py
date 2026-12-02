"""Tests de backlog_local.py (FEAT-001, T-1). Correr: python scripts/test_backlog_local.py"""
from __future__ import annotations

import copy
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import backlog_local as bl  # noqa: E402


def ejemplo() -> dict:
    return {
        "version": 1, "proyecto": "Prueba", "proceso": "Agile",
        "epicas": [
            {"id": "EP-01", "titulo": "10.15 · Gestionar originación", "proceso_bpc": "10.15",
             "enfoque": "Configuración + Customización", "peso_fase0": 13, "estado": "borrador"},
        ],
        "historias": [
            {"id": "US-01", "epica": "EP-01", "tipo": "candidata",
             "titulo": "Configurar — 10.15 — candidata, a refinar en Fase 1", "esfuerzo": 5,
             "estado": "borrador"},
            {"id": "US-02", "epica": "EP-01", "tipo": "real", "titulo": "Alta de solicitud",
             "como": "corredor", "quiero": "cargar una solicitud", "para": "iniciar la originación",
             "tareas": ["Formulario de solicitud", "Pruebas"],
             "criterios": [{"titulo": "Alta válida", "dado": ["un corredor autenticado"],
                            "cuando": ["carga los datos obligatorios"],
                            "entonces": ["se crea la solicitud", "queda en estado Borrador"]}],
             "consideraciones_d365": "Tabla de solicitud propia.", "fit_gap": "partially-covered",
             "esfuerzo": 8, "procode_candidato": False, "us_tecnica": False, "gap_id": "GAP-200",
             "reemplaza": ["US-01"], "estado": "borrador"},
        ],
    }


class Validar(unittest.TestCase):
    def test_ejemplo_valido(self):
        self.assertEqual(bl.validar(ejemplo()), [])

    def test_id_de_historia_repetido(self):  # mutación de T-1
        b = ejemplo(); b["historias"][1]["id"] = "US-01"; b["historias"][1]["reemplaza"] = []
        self.assertTrue(any("repetido" in e for e in bl.validar(b)))

    def test_criterio_sin_entonces(self):  # mutación de T-1
        b = ejemplo(); del b["historias"][1]["criterios"][0]["entonces"]
        self.assertTrue(any("entonces" in e for e in bl.validar(b)))

    def test_criterio_con_paso_vacio(self):
        b = ejemplo(); b["historias"][1]["criterios"][0]["cuando"] = ["  "]
        self.assertTrue(any("cuando" in e for e in bl.validar(b)))

    def test_epica_inexistente(self):
        b = ejemplo(); b["historias"][0]["epica"] = "EP-09"
        self.assertTrue(any("EP-09" in e for e in bl.validar(b)))

    def test_fit_gap_invalido(self):
        b = ejemplo(); b["historias"][1]["fit_gap"] = "covered"
        self.assertTrue(any("fit_gap" in e for e in bl.validar(b)))

    def test_formato_de_id(self):
        b = ejemplo(); b["epicas"][0]["id"] = "E1"
        self.assertTrue(any("EP-NN" in e for e in bl.validar(b)))

    def test_publicada_sin_ado_id(self):
        b = ejemplo(); b["epicas"][0]["estado"] = "publicada"
        self.assertTrue(any("ado_id" in e for e in bl.validar(b)))

    def test_ado_id_sin_publicar(self):
        b = ejemplo(); b["epicas"][0]["ado_id"] = 123
        self.assertTrue(any("no 'publicada'" in e for e in bl.validar(b)))

    def test_reemplaza_inexistente(self):
        b = ejemplo(); b["historias"][1]["reemplaza"] = ["US-99"]
        self.assertTrue(any("US-99" in e for e in bl.validar(b)))

    def test_proceso_invalido(self):
        b = ejemplo(); b["proceso"] = "Kanban"
        self.assertTrue(any("proceso" in e for e in bl.validar(b)))

    def test_ado_id_bool_no_es_id(self):  # code-review PR 4603
        b = ejemplo(); b["epicas"][0].update(estado="publicada", ado_id=True, hash_publicado="sha256:x")
        self.assertTrue(any("ado_id" in e for e in bl.validar(b)))

    def test_epica_no_puede_quedar_reemplazada(self):  # code-review PR 4603
        b = ejemplo(); b["epicas"][0]["estado"] = "reemplazada"
        self.assertTrue(any("estado 'reemplazada'" in e for e in bl.validar(b)))

    def test_reemplaza_texto_da_un_solo_error_claro(self):  # code-review PR 4603
        b = ejemplo(); b["historias"][1]["reemplaza"] = "US-01"
        errores = bl.validar(b)
        self.assertEqual(len(errores), 1); self.assertIn("lista de ids", errores[0])

    def test_reemplaza_solo_candidatas(self):  # code-review PR 4603
        b = ejemplo(); b["historias"][0]["tipo"] = "real"
        self.assertTrue(any("no es una candidata" in e for e in bl.validar(b)))

    def test_esfuerzo_bool_no_es_numero(self):
        b = ejemplo(); b["historias"][0]["esfuerzo"] = True
        self.assertTrue(any("esfuerzo" in e for e in bl.validar(b)))


class Hash(unittest.TestCase):
    def test_no_depende_de_control_ni_orden(self):
        h = ejemplo()["historias"][1]
        h2 = dict(reversed(list(copy.deepcopy(h).items())))
        h2["estado"], h2["ado_id"], h2["hash_publicado"] = "publicada", 7, "x"
        self.assertEqual(bl.hash_item(h), bl.hash_item(h2))

    def test_cambia_con_el_contenido(self):
        h = ejemplo()["historias"][1]; h2 = copy.deepcopy(h); h2["titulo"] += "!"
        self.assertNotEqual(bl.hash_item(h), bl.hash_item(h2))

    def test_cambiado_desde_publicacion(self):
        h = ejemplo()["historias"][1]
        h.update(estado="publicada", ado_id=10, hash_publicado=bl.hash_item(h))
        self.assertFalse(bl.cambiado_desde_publicacion(h))
        h["titulo"] = "Otro título"
        self.assertTrue(bl.cambiado_desde_publicacion(h))


class Tag(unittest.TestCase):
    def test_tag_en_minuscula(self):  # code-review PR 4603
        self.assertEqual(bl.tag_backlog("US-07"), "backlog-us-07")
        self.assertEqual(bl.tag_backlog("EP-01"), "backlog-ep-01")


class Fuente(unittest.TestCase):
    def test_reglas(self):
        self.assertEqual(bl.fuente_backlog(None, None, True)[0], "local")
        self.assertEqual(bl.fuente_backlog("org", None, True)[0], "local")
        self.assertEqual(bl.fuente_backlog("org", "proj", False)[0], "local")
        self.assertEqual(bl.fuente_backlog("org", "proj", True)[0], "ado")

    def test_ado_desde_proyecto(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / ".d365-project.md"
            p.write_text("# P\n\n## Azure DevOps\n- Organización: AXX\n- Project: Cliente\n\n## Otra\n- x\n", encoding="utf-8")
            self.assertEqual(bl.ado_desde_proyecto(p), ("AXX", "Cliente"))
            p.write_text("# P\n\n## Azure DevOps (definitivo)\n- Organización: {org}\n- Project:\n", encoding="utf-8")
            self.assertEqual(bl.ado_desde_proyecto(p), (None, None))
            self.assertEqual(bl.ado_desde_proyecto(Path(d) / "no.md"), (None, None))


class Vista(unittest.TestCase):
    def test_determinista(self):  # mutación de T-1
        self.assertEqual(bl.vista(ejemplo()), bl.vista(json.loads(json.dumps(ejemplo()))))

    def test_bloque_gherkin(self):
        v = bl.vista(ejemplo())
        for linea in ("Dado un corredor autenticado", "Cuando carga los datos obligatorios",
                      "Entonces se crea la solicitud", "Y queda en estado Borrador"):
            self.assertIn(linea, v)
        self.assertNotIn("GIVEN", v)

    def test_aviso_de_no_editar(self):
        self.assertTrue(bl.vista(ejemplo()).startswith(bl.AVISO_VISTA))


class GuardarYCli(unittest.TestCase):
    def test_guardar_y_regenerar(self):
        with tempfile.TemporaryDirectory() as d:
            ruta = Path(d) / ".d365-backlog" / "backlog.json"
            self.assertEqual(bl.guardar(ejemplo(), ruta), [])
            self.assertEqual(bl.cargar(ruta), ejemplo())
            self.assertTrue(bl.ruta_vista(ruta).exists())

    def test_guardar_invalido_no_escribe(self):
        with tempfile.TemporaryDirectory() as d:
            ruta = Path(d) / "backlog.json"; b = ejemplo(); b["historias"][0]["tipo"] = "x"
            self.assertTrue(bl.guardar(b, ruta)); self.assertFalse(ruta.exists())

    def test_cli(self):
        with tempfile.TemporaryDirectory() as d:
            ruta = Path(d) / "backlog.json"; bl.guardar(ejemplo(), ruta, con_vista=False)
            script = str(Path(__file__).parent / "backlog_local.py")
            ok = subprocess.run([sys.executable, script, "--validar", str(ruta)], capture_output=True, text=True)
            self.assertEqual(ok.returncode, 0, ok.stdout + ok.stderr)
            vis = subprocess.run([sys.executable, script, "--vista", str(ruta)], capture_output=True, text=True)
            self.assertEqual(vis.returncode, 0); self.assertTrue(bl.ruta_vista(ruta).exists())
            b = ejemplo(); b["historias"][1]["criterios"][0]["entonces"] = []
            ruta.write_text(json.dumps(b), encoding="utf-8")
            mal = subprocess.run([sys.executable, script, "--validar", str(ruta)], capture_output=True, text=True)
            self.assertEqual(mal.returncode, 1)


if __name__ == "__main__":
    unittest.main(verbosity=1)
