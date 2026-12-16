import shutil
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from pe_fixture import pe_fixture
from nwin.armazenamento.base import Base
from nwin.nucleo.coordenacao import Ciclo

AGORA = 1_800_000_000.0


class TestLoopM0(unittest.TestCase):
    def setUp(self) -> None:
        self.raiz = Path(tempfile.mkdtemp(prefix="nwin-m0-"))
        self.ciclo = Ciclo(Base(self.raiz), agora_ts=AGORA)
        self.exe = self.raiz / "jogo.exe"
        self.exe.write_bytes(pe_fixture(0x8664, ["msvcr90.dll", "d3d11.dll"]))
        self.ciclo.analisar(str(self.exe))

    def tearDown(self) -> None:
        shutil.rmtree(self.raiz, ignore_errors=True)

    def _sha(self) -> str:
        import hashlib
        return hashlib.sha256(self.exe.read_bytes()).hexdigest()

    def test_analise_nao_executa(self):
        entrada = self.ciclo.analisar(str(self.exe))
        self.assertFalse(entrada["analise"]["execution_performed"])
        ids = {n["id"] for n in entrada["necessidades"]}
        self.assertIn("runtime.msvc.2008", ids)
        self.assertIn("api.graphics.d3d11", ids)
        por_estado = {n["id"]: n["estado"] for n in entrada["necessidades"]}
        self.assertEqual(por_estado["runtime.msvc.2008"], "OBSERVADO")

    def test_loop_fecha_e_aprende(self):
        sha = self._sha()

        primeira = self.ciclo.sintetizar(sha)
        self.assertIsNone(primeira["decisao"]["escolha"])
        self.assertEqual(primeira["decisao"]["abstencao"]["motivo"], "entropia_alta")

        resultado = self.ciclo.fechar_ciclo(sha, desfecho=2,
                                            erros=[{"assinatura": "vram-ocupada", "ocorrencias": 1}],
                                            ambiente="sandbox-teste", duracao_s=41.2,
                                            runner_executado="proton:latest")
        self.assertTrue(Path(resultado["relatorio"]).exists())
        self.assertIn("sintese_alterada", resultado["diff_dicionario"])

        segunda = self.ciclo.sintetizar(sha)
        self.assertEqual(segunda["decisao"]["escolha"], "proton:latest")
        self.assertEqual(segunda["decisao"]["estado"], "CONFIRMADO_EM_TESTE")
        self.assertLess(segunda["decisao"]["h_p"], 0.85)
        self.assertIsNotNone(segunda["sintese"]["runner"])

        estado = self.ciclo.estado(sha)
        self.assertEqual(len(estado["historico"]), 1)
        self.assertEqual(estado["historico"][0]["desfecho"], 2)
        curas = {a["op"]: a for a in estado["sintese"]["atomos"]}
        self.assertIn("verbo", curas)
        self.assertEqual(curas["verbo"]["valor"], "vcrun2008")

    def test_desfecho_negativo_nao_confirma_cura(self):
        sha = self._sha()
        self.ciclo.sintetizar(sha)
        self.ciclo.fechar_ciclo(sha, desfecho=0)
        estado = self.ciclo.estado(sha)
        for a in estado["sintese"]["atomos"]:
            self.assertNotEqual(a["estado"], "CONFIRMADO_EM_TESTE")

    def test_relatorios_somam_imutaveis(self):
        sha = self._sha()
        self.ciclo.sintetizar(sha)
        r1 = Path(self.ciclo.fechar_ciclo(sha, 2)["relatorio"])
        r2 = Path(self.ciclo.fechar_ciclo(sha, 1)["relatorio"])
        self.assertNotEqual(r1, r2)
        self.assertTrue(r1.exists() and r2.exists())
        estado = self.ciclo.estado(sha)
        self.assertEqual(len(estado["historico"]), 2)


if __name__ == "__main__":
    unittest.main()
