import unittest

from nwin.contratos import Necessidade
from nwin.ia.caderno import resumo_por_runner
from nwin.ia.julgador import julgar

AGORA = 1_800_000_000.0
DIA = 86400.0


def _hist(desfecho: int, runner: str, ts: float, ambiente: str = "lab") -> dict:
    return {"desfecho": desfecho, "runner": runner, "ts": ts, "ambiente": ambiente,
            "data": "", "evidencia": "", "peso": 0.0}


class TestCaderno(unittest.TestCase):
    def test_resumo_e_decaimento(self):
        hist = [_hist(0, "wine:system", AGORA - 30 * DIA), _hist(2, "proton:latest", AGORA - 1 * DIA)]
        resumo = resumo_por_runner(hist, AGORA)
        self.assertGreater(resumo["proton:latest"]["positivo"], 0.0)
        self.assertGreater(resumo["wine:system"]["negativo"], 0.0)
        self.assertLess(resumo["wine:system"]["negativo"], 3.0)

    def test_duplicatas_pesam_log(self):
        um = resumo_por_runner([_hist(2, "p", AGORA)], AGORA)["p"]["positivo"]
        tres = resumo_por_runner([_hist(2, "p", AGORA)] * 3, AGORA)["p"]["positivo"]
        self.assertGreater(tres, um)
        self.assertLess(tres, 3.0 * um)


class TestJulgador(unittest.TestCase):
    def test_abstencao_sem_historico(self):
        needs = [Necessidade("api.graphics.d3d11", "INFERIDO", [], 0.4)]
        d = julgar(needs, {})
        self.assertIsNone(d.escolha)
        self.assertEqual(d.abstencao["motivo"], "evidencia_insuficiente")

    def test_aprende_com_historico(self):
        hist = [_hist(0, "wine:system", AGORA - DIA), _hist(2, "proton:latest", AGORA - DIA)]
        resumo = resumo_por_runner(hist, AGORA)
        d = julgar([], resumo)
        self.assertEqual(d.escolha, "proton:latest")
        self.assertEqual(d.estado, "CONFIRMADO_EM_TESTE")
        self.assertLess(d.h_p, 0.85)

    def test_abstencao_por_conflito(self):
        hist = [_hist(2, "p", AGORA - DIA), _hist(0, "p", AGORA - DIA),
                _hist(0, "p", AGORA - DIA), _hist(2, "p", AGORA - 2 * DIA)]
        d = julgar([], resumo_por_runner(hist, AGORA))
        self.assertIsNone(d.escolha)
        self.assertEqual(d.abstencao["motivo"], "conflito_memoria")

    def test_abstencao_por_entropia(self):
        cand = [f"runner{i}" for i in range(6)]
        observada = [Necessidade("api.graphics.d3d11", "OBSERVADO", [], 0.9)]
        d = julgar(observada, {}, candidatos=cand)
        self.assertIsNone(d.escolha)
        self.assertEqual(d.abstencao["motivo"], "entropia_alta")
        self.assertAlmostEqual(d.h_p, 1.0, places=3)


if __name__ == "__main__":
    unittest.main()
