import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from pe_fixture import pe_fixture
from nwin.contratos import Atomo, Necessidade, RunnerEscolha, Sintese
from nwin.interface.agente import Agente
from nwin.motor import simular


def _sintese(runner: str | None, atomos: list[Atomo] | None = None,
             abstencao: dict | None = None) -> Sintese:
    escolha = RunnerEscolha(runner, "CONFIRMADO_EM_TESTE") if runner else \
        RunnerEscolha(None, "DESCONHECIDO", abstencao or {"motivo": "entropia_alta", "detalhe": ""})
    return Sintese(1, atomos or [], escolha)


RESUMO_OK = {"proton:latest": {"positivo": 2.9, "negativo": 0.0, "parcial": 0.0,
                               "total": 2.9, "execucoes": 1}}
RESUMO_CONFLITO = {"proton:latest": {"positivo": 1.0, "negativo": 2.9, "parcial": 0.0,
                                     "total": 3.9, "execucoes": 3}}


class TestSimulacaoPrevoo(unittest.TestCase):
    def test_pass_com_cura(self):
        needs = [Necessidade("runtime.msvc.2008", "OBSERVADO", [], 0.9)]
        atomos = [Atomo("verbo", "vcrun2008", "INFERIDO", alvo="runtime.msvc.2008")]
        r = simular(_sintese("proton:latest", atomos), needs, RESUMO_OK)
        self.assertEqual(r.veredito, "PASS")
        self.assertEqual(r.condenacoes, [])

    def test_fail_runner_condenado(self):
        r = simular(_sintese("proton:latest"), [], RESUMO_CONFLITO)
        self.assertEqual(r.veredito, "FAIL")
        self.assertEqual(r.condenacoes, ["proton:latest"])

    def test_not_verified_abstencao(self):
        r = simular(_sintese(None, abstencao={"motivo": "conflito_memoria", "detalhe": "x"}),
                    [], RESUMO_OK)
        self.assertEqual(r.veredito, "NOT_VERIFIED")

    def test_fail_env_malformado(self):
        atomos = [Atomo("env", "LD_LIBRARY_PATH sem igual", "INFERIDO")]
        r = simular(_sintese("proton:latest", atomos), [], RESUMO_OK)
        self.assertEqual(r.veredito, "FAIL")

    def test_nao_cobertos_honestos(self):
        needs = [Necessidade("runtime.d3dx9", "OBSERVADO", [], 0.9),
                 Necessidade("api.graphics.d3d11", "OBSERVADO", [], 0.9)]
        r = simular(_sintese("proton:latest"), needs, RESUMO_OK)
        self.assertIn("runtime.d3dx9", r.nao_cobertos)
        self.assertNotIn("api.graphics.d3d11", r.nao_cobertos)


class TestAgente(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.agente = Agente(self.tmp.name)
        self.exe = Path(self.tmp.name) / "jogo.exe"
        self.exe.write_bytes(pe_fixture(0x8664, ["msvcr90.dll"]))

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_ajuda_e_comando_desconhecido(self):
        self.assertIn("analisar", self.agente.executar("ajuda"))
        self.assertIn("comando desconhecido", self.agente.executar("borogodo"))

    def test_fluxo_conversacional_completo(self):
        r1 = self.agente.executar(f"analisar {self.exe}")
        self.assertIn("runtime.msvc.2008", r1)
        r2 = self.agente.executar(f"julgar {self.exe}")
        self.assertIn("entropia_alta", r2)
        r3 = self.agente.executar(f"ciclo {self.exe} 2 proton:latest")
        self.assertIn("relatorio", r3)
        r4 = self.agente.executar(f"julgar {self.exe}")
        self.assertIn("proton:latest", r4)

    def test_erro_sem_arquivo(self):
        self.assertTrue(self.agente.executar("analisar /nao/existe.exe").startswith("erro:"))


if __name__ == "__main__":
    unittest.main()
