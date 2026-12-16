"""Testes da fase 3 — CLI sem subcomando e GUI Qt (quando PyQt6 existir)."""
from __future__ import annotations

import io
import contextlib
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from nwin.interface.cli import main as cli_main


class TestCliSemSubcomando(unittest.TestCase):
    def test_sem_cmd_imprime_ajuda_e_retorna_zero(self) -> None:
        buffer = io.StringIO()
        with contextlib.redirect_stdout(buffer):
            codigo = cli_main([])
        self.assertEqual(codigo, 0)
        self.assertIn("analisar", buffer.getvalue())


def _qt_disponivel() -> bool:
    try:
        from PyQt6.QtWidgets import QApplication  # noqa: F401
        return True
    except Exception:
        return False


@unittest.skipUnless(_qt_disponivel(), "PyQt6 não instalado")
class TestGuiQt(unittest.TestCase):
    def test_janela_constroi_troca_abas_e_temas(self) -> None:
        os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
        from PyQt6.QtWidgets import QApplication
        from nwin.interface.qt_app import NWinQt, TEMAS
        app = QApplication.instance() or QApplication([])
        with tempfile.TemporaryDirectory() as raiz:
            j = NWinQt(raiz)
            for tema in TEMAS:
                j._aplicar_tema(tema)
            for chave in ("log", "ia", "agente", "biblioteca", "relatorios"):
                j._mostrar(chave)
            j._agente_dizer("agente", "teste")
            j.close()
        self.assertTrue(app is not None)


if __name__ == "__main__":
    unittest.main()
