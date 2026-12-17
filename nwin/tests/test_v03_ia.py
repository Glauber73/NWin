import unittest

from nwin.contratos import Necessidade
from nwin.ia.caderno import diagnosticar, familia_de, resumo_por_familia
from nwin.ia.dsl import sintetizar_n1
from nwin.ia.julgador import julgar
from nwin.ia.regras import REGRAS_DLL
from nwin.motor import simular

T0 = 1_000_000.0


def _hist(pares, assinatura=None):
    saida = []
    for i, (runner, desfecho) in enumerate(pares):
        saida.append({"runner": runner, "desfecho": desfecho, "ambiente": "local",
                      "ts": T0 + i * 3600.0, "assinatura": assinatura if desfecho == 0 else None})
    return saida


class TestFamilia(unittest.TestCase):
    def test_familia_de(self):
        self.assertEqual(familia_de("proton:Proton-GE Latest"), "proton")
        self.assertEqual(familia_de("wine:system"), "wine")
        self.assertEqual(familia_de(None), "")

    def test_resumo_por_familia_agrega_variantes(self):
        h = _hist([("proton:A", 0), ("proton:B", 0), ("wine:system", 2)])
        r = resumo_por_familia(h, T0 + 7200.0)
        self.assertIn("proton", r)
        self.assertEqual(r["proton"]["execucoes"], 2)
        self.assertEqual(r["wine"]["execucoes"], 1)


class TestCondenacao(unittest.TestCase):
    def test_alias_generico_herde_condenacao_da_variante(self):
        h = _hist([("proton:Proton-GE Latest", 0), ("proton:Proton-EM Latest", 0)])
        resumo = {"proton:Proton-GE Latest": {"positivo": 0.0, "negativo": 1.0, "parcial": 0.0,
                                              "total": 1.0, "execucoes": 1}}
        dec = julgar([], resumo, ["proton:latest", "wine:system"], historico=h)
        self.assertNotEqual(dec.escolha, "proton:latest")
        self.assertEqual(dec.escolha, "wine:system")

    def test_todos_condenados_absteve_sistemica(self):
        h = _hist([("proton:A", 0), ("proton:B", 0), ("wine:system", 0), ("wine:system", 0)])
        resumo = {"proton:A": {"positivo": 0.0, "negativo": 1.0, "parcial": 0.0,
                               "total": 1.0, "execucoes": 1},
                  "wine:system": {"positivo": 0.0, "negativo": 2.0, "parcial": 0.0,
                                  "total": 2.0, "execucoes": 2}}
        dec = julgar([], resumo, ["proton:latest", "wine:system"], historico=h)
        self.assertIsNone(dec.escolha)
        self.assertEqual(dec.abstencao["motivo"], "falha_sistemica")

    def test_condenacao_nao_impede_runner_saudavel(self):
        h = _hist([("proton:A", 0), ("proton:B", 0), ("wine:system", 2)])
        resumo = {"proton:A": {"positivo": 0.0, "negativo": 1.0, "parcial": 0.0,
                               "total": 1.0, "execucoes": 1},
                  "wine:system": {"positivo": 1.0, "negativo": 0.0, "parcial": 0.0,
                                  "total": 1.0, "execucoes": 1}}
        dec = julgar([], resumo, ["proton:latest", "wine:system"], historico=h)
        self.assertEqual(dec.escolha, "wine:system")
        self.assertEqual(dec.estado, "CONFIRMADO_EM_TESTE")


class TestDiagnostico(unittest.TestCase):
    def test_falha_invariante_entre_familias(self):
        h = _hist([("proton:A", 0), ("wine:system", 0), ("proton:B", 0), ("wine:system", 2)],
                  assinatura="c0000409@0x123")
        d = diagnosticar(h)
        self.assertTrue(d["falha_invariante"])
        self.assertEqual(d["assinatura"], "c0000409")
        self.assertEqual(sorted(d["familias"]), ["proton", "wine"])

    def test_falha_de_uma_familia_so_nao_e_invariante(self):
        h = _hist([("proton:A", 0), ("proton:B", 0), ("proton:C", 0)],
                  assinatura="estouro-de-pilha")
        self.assertFalse(diagnosticar(h)["falha_invariante"])

    def test_julgador_absteve_por_falha_interna(self):
        h = _hist([("proton:A", 0), ("wine:system", 0), ("proton:B", 0), ("wine:system", 0)],
                  assinatura="c0000135:zlib1.dll")
        dec = julgar([], {}, None, historico=h)
        self.assertIsNone(dec.escolha)
        self.assertEqual(dec.abstencao["motivo"], "falha_interna_programa")


class TestRegras(unittest.TestCase):
    def test_acervo_cobre_as_dlls_frequentes(self):
        for dll in ("dxgi.dll", "d3d11.dll", "mscoree.dll", "mfplat.dll", "vcruntime140_1.dll",
                    "xinput1_3.dll", "concrt140.dll", "d3dcompiler_43.dll"):
            self.assertIn(dll, REGRAS_DLL)

    def test_cura_de_regra_vira_atomo(self):
        need = Necessidade("regra.vcrun2022", "OBSERVADO", [], 0.9)
        dec = julgar([need], {}, None)
        s = sintetizar_n1([need], dec, {"regra.vcrun2022": "OBSERVADO"})
        self.assertEqual(len(s.atomos), 1)
        self.assertEqual((s.atomos[0].op, s.atomos[0].valor), ("verbo", "vcrun2022"))


class TestMotorFamilia(unittest.TestCase):
    def test_simular_condena_por_familia(self):
        from nwin.ia.dsl import sintetizar_n1
        need = Necessidade("regra.vcrun2022", "OBSERVADO", [], 0.9)
        resumo_ok = {"wine:system": {"positivo": 1.0, "negativo": 0.0, "parcial": 0.0,
                                     "total": 1.0, "execucoes": 1}}
        dec = julgar([need], resumo_ok, ["wine:system"])
        self.assertEqual(dec.escolha, "wine:system")
        s = sintetizar_n1([need], dec)
        resumo = {"wine": {"positivo": 0.0, "negativo": 2.0, "parcial": 0.0,
                           "total": 2.0, "execucoes": 2}}
        r = simular(s, [need], resumo)
        self.assertEqual(r.veredito, "FAIL")
        self.assertTrue(r.condenacoes)


if __name__ == "__main__":
    unittest.main()
