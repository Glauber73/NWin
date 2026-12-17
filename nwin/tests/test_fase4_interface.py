"""Testes da fase 4 — interface nanogui + funções da nanoUI (Qt offscreen)."""
from __future__ import annotations

import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from nwin.tests.pe_fixture import pe_fixture


def _qt_disponivel() -> bool:
    try:
        from PyQt6.QtWidgets import QApplication  # noqa: F401
        return True
    except Exception:
        return False


def _exe_fake(dlls: list[str]) -> str:
    fd, caminho = tempfile.mkstemp(suffix=".exe")
    with os.fdopen(fd, "wb") as f:
        f.write(pe_fixture(0x8664, dlls))
    return caminho


@unittest.skipUnless(_qt_disponivel(), "PyQt6 não instalado")
class TestNanoUI(unittest.TestCase):
    def setUp(self) -> None:
        os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
        from PyQt6.QtWidgets import QApplication
        self.app = QApplication.instance() or QApplication([])
        self.raiz = tempfile.TemporaryDirectory()
        from nwin.interface.qt_app import NWinQt
        self.j = NWinQt(self.raiz.name)
        self.exe = _exe_fake(["d3d11.dll", "vcruntime140.dll", "xinput1_4.dll"])

    def tearDown(self) -> None:
        self.j.close()
        self.raiz.cleanup()

    def test_omnibox_e_barra_de_execucao(self) -> None:
        self.j.omnibox.setText(self.exe)
        self.j._analisar_do_omnibox()
        self.assertTrue(self.j.sha_atual)
        self.assertIn("analisado", self.j.log_txt.toPlainText())

    def test_combo_de_runners_detectados(self) -> None:
        from nwin.interface.qt_app import detectar_runners
        itens = [self.j.combo_runner.itemText(i) for i in range(self.j.combo_runner.count())]
        self.assertTrue(itens[0].startswith("auto"))
        self.assertEqual(itens, detectar_runners())
        self.assertIsNone(self.j._candidatos_do_combo())

    def test_checkbox_execucao_real_liga_capacidade(self) -> None:
        from nwin import capacidades
        self.assertFalse(capacidades.ativa("motor.ativa"))
        self.j.chk_motor.setChecked(True)
        self.assertTrue(capacidades.ativa("motor.ativa"))
        self.j.chk_motor.setChecked(False)
        self.assertFalse(capacidades.ativa("motor.ativa"))

    def test_execucao_sem_motor_nao_trava_e_reporta(self) -> None:
        from PyQt6.QtWidgets import QApplication
        self.j.omnibox.setText(self.exe)
        self.j._executar_do_omnibox()
        self.j.trabalho.wait(10000)
        QApplication.processEvents()
        self.assertTrue(self.j.btn_executar.isEnabled())
        log = self.j.log_txt.toPlainText()
        self.assertIn("não realizada", log)

    def test_biblioteca_em_tabela_com_botao(self) -> None:
        self.j.omnibox.setText(self.exe)
        self.j._analisar_do_omnibox()
        self.j._biblioteca_atualizar()
        self.assertEqual(self.j.bib_tabela.rowCount(), 1)
        self.assertTrue(self.j.bib_tabela.cellWidget(0, 3) is not None)
        self.j.bib_tabela.cellWidget(0, 3).click()
        self.assertEqual(self.j.sha_atual, self.j.bib_tabela.item(0, 0).text() + self.j.sha_atual[12:])

    def test_agente_motor_on_off(self) -> None:
        from nwin import capacidades
        r = self.j.agente.executar("motor on")
        self.assertIn("True", r)
        self.assertTrue(capacidades.ativa("motor.ativa"))
        r = self.j.agente.executar("motor off")
        self.assertIn("False", r)
        self.assertFalse(capacidades.ativa("motor.ativa"))


if __name__ == "__main__":
    unittest.main()
