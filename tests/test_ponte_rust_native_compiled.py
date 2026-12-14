"""Integração com a .so real compilada em Rust; não usa stub C."""
from __future__ import annotations

import math
import unittest
from pathlib import Path

from nanocore.ponte_rust import PonteRust


ROOT = Path(__file__).resolve().parents[1]
RUST_SO = ROOT / "rust_core" / "target" / "release" / "libnanocore_triade_rs.so"


@unittest.skipUnless(RUST_SO.is_file(), "biblioteca Rust release ainda não compilada")
class TestPonteRustNativaCompilada(unittest.TestCase):
    def setUp(self):
        self.rust = PonteRust(lib_path=str(RUST_SO))
        self.python = PonteRust(lib_path=str(ROOT / "arquivo-inexistente-nao-usar-rust.so"))
        self.assertTrue(self.rust.ativo)

    def test_todas_as_capacidades_nativas_exportadas(self):
        self.assertEqual(self.rust.capacidades(), {
            "sgd": True,
            "sgd_ponderado": True,
            "born": True,
            "peso_temporal": True,
        })
        self.assertEqual(self.rust.motor_nome(), "rust_c_abi")

    def test_sgd_nativo_tem_paridade_com_fallback_python(self):
        x = [[0.0, 0.0], [0.0, 1.0], [1.0, 0.0], [1.0, 1.0]]
        y = [0.0, 0.0, 1.0, 1.0]
        params = dict(epocas=40, taxa=0.1, l2=0.001)
        w_r, b_r = self.rust.treinar_sgd(x, y, **params)
        w_p, b_p = self.python.treinar_sgd(x, y, **params)
        for a, b in zip(w_r, w_p):
            self.assertTrue(math.isclose(a, b, rel_tol=1e-10, abs_tol=1e-10))
        self.assertTrue(math.isclose(b_r, b_p, rel_tol=1e-10, abs_tol=1e-10))

    def test_sgd_ponderado_e_born_nativos_tem_resultados_validos(self):
        pesos, bias = self.rust.treinar_sgd(
            [[0.0, 0.0], [1.0, 1.0]], [0.0, 1.0],
            epocas=20, sample_weights=[1.0, 0.5],
        )
        self.assertTrue(all(math.isfinite(v) for v in pesos + [bias]))
        for fidelidade in (False, True):
            p = self.rust.avaliar_born(
                [[0.0, 0.0], [0.0, 1.0]],
                [[3.0, 3.0], [3.0, 4.0]],
                [0.0, 0.0], sigma=1.0, fidelidade=fidelidade,
            )
            self.assertTrue(math.isfinite(p))
            self.assertGreaterEqual(p, 0.0)
            self.assertLessEqual(p, 1.0)

    def test_peso_temporal_nativo_tem_paridade(self):
        self.assertTrue(math.isclose(
            self.rust.peso_temporal(10.0, 0.015),
            self.python.peso_temporal(10.0, 0.015),
            rel_tol=1e-12,
            abs_tol=1e-12,
        ))


if __name__ == "__main__":
    unittest.main()
