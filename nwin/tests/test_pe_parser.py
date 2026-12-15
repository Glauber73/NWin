import struct
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from pe_fixture import pe_fixture
from nwin.ferramentas import pe_parser


class TestParserPE(unittest.TestCase):
    def test_pe64_com_imports(self):
        r = pe_parser.analisar_pe_bytes(pe_fixture(0x8664, ["d3d11.dll", "msvcr90.dll"]))
        self.assertTrue(r.valido)
        self.assertEqual(r.arquitetura, "x86_64")
        self.assertEqual(r.subsistema, "gui")
        self.assertEqual(r.imports, ["d3d11.dll", "msvcr90.dll"])
        self.assertEqual(r.erros, [])

    def test_pe32_sem_imports(self):
        r = pe_parser.analisar_pe_bytes(pe_fixture(0x14C))
        self.assertTrue(r.valido)
        self.assertEqual(r.arquitetura, "x86")
        self.assertEqual(r.imports, [])

    def test_arm64(self):
        r = pe_parser.analisar_pe_bytes(pe_fixture(0xAA64))
        self.assertTrue(r.valido)
        self.assertEqual(r.arquitetura, "arm64")

    def test_nao_pe(self):
        r = pe_parser.analisar_pe_bytes(b"nao e um executavel" * 10)
        self.assertFalse(r.valido)
        self.assertTrue(r.erros)

    def test_truncado(self):
        r = pe_parser.analisar_pe_bytes(b"MZ\x00\x01")
        self.assertFalse(r.valido)
        self.assertTrue(r.erros)

    def test_pe_com_secao_fantasma(self):
        dados = bytearray(pe_fixture(0x8664, ["d3d11.dll"]))
        dados[0x84:0x86] = struct.pack("<H", 5)
        r = pe_parser.analisar_pe_bytes(bytes(dados))
        self.assertTrue(r.valido)
        self.assertEqual(r.arquitetura, "DESCONHECIDO")
        self.assertTrue(r.erros)


if __name__ == "__main__":
    unittest.main()
