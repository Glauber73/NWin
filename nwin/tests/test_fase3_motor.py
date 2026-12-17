import os
import stat
import sys
import tempfile
import textwrap
import unittest

from nwin import capacidades, motor
from nwin.capacidades.execucao import (ErroExecucao, classificar_desfecho,
                                       resolver_comando, rodar_comando)
from nwin.contratos import RunnerEscolha, Sintese


def _stub(codigo: int, log: str = "", pausa_s: int = 0) -> list[str]:
    script = textwrap.dedent(f"""
        import sys, time
        print({log!r})
        sys.stdout.flush()
        time.sleep({pausa_s})
        sys.exit({codigo})
    """)
    fd, caminho = tempfile.mkstemp(suffix=".py")
    with os.fdopen(fd, "w") as f:
        f.write(script)
    os.chmod(caminho, os.stat(caminho).st_mode | stat.S_IEXEC)
    return [sys.executable, caminho]


class TestClassificacao(unittest.TestCase):
    def test_ok_limpo(self):
        desfecho, assinatura, ressalvas = classificar_desfecho(0, ["tudo certo"], 10.0)
        self.assertEqual(desfecho, 2)
        self.assertIsNone(assinatura)
        self.assertEqual(ressalvas, [])

    def test_ok_com_assinatura_no_log_vira_ressalva(self):
        log = ["fixme: algo", "Unhandled page fault on write access"]
        desfecho, assinatura, ressalvas = classificar_desfecho(0, log, 10.0)
        self.assertEqual(desfecho, 1)
        self.assertEqual(assinatura, "excecao-fatal")

    def test_crash_c0000409(self):
        log = ["crash", "c0000409 STATUS_STACK_BUFFER_OVERRUN"]
        desfecho, assinatura, _ = classificar_desfecho(-1073740791, log, 5.0)
        self.assertEqual(desfecho, 0)
        self.assertEqual(assinatura, "c0000409")

    def test_dll_faltante_recebe_nome(self):
        log = ["err:module:import_dll Library zlib1.dll (which is needed by L\"game.exe\") not found"]
        desfecho, assinatura, _ = classificar_desfecho(-1073741515, log, 2.0)
        self.assertEqual(desfecho, 0)
        self.assertEqual(assinatura, "c0000135:zlib1.dll")

    def test_timeout(self):
        desfecho, assinatura, ressalvas = classificar_desfecho(-15, ["qualquer"], 120.0,
                                                               tempo_esgotado=True)
        self.assertEqual(desfecho, 0)
        self.assertEqual(assinatura, "tempo-esgotado")

    def test_codigo_desconhecido_fica_sem_assinatura_e_ressalva(self):
        desfecho, assinatura, ressalvas = classificar_desfecho(37, ["nada relevante"], 1.0)
        self.assertEqual(desfecho, 0)
        self.assertIsNone(assinatura)
        self.assertTrue(ressalvas)


class TestRodarComando(unittest.TestCase):
    def test_sucesso(self):
        r = rodar_comando(_stub(0, "terminou bem"), limite_s=30)
        self.assertEqual(r.desfecho, 2)
        self.assertEqual(r.codigo_saida, 0)

    def test_falha_com_assinatura(self):
        r = rodar_comando(_stub(3, "STATUS_STACK_BUFFER_OVERRUN"), limite_s=30)
        self.assertEqual(r.desfecho, 0)
        self.assertEqual(r.assinatura, "c0000409")

    def test_timeout_mata_o_processo(self):
        r = rodar_comando(_stub(0, "vou demorar", pausa_s=30), limite_s=1)
        self.assertTrue(r.tempo_esgotado)
        self.assertEqual(r.desfecho, 0)
        self.assertEqual(r.assinatura, "tempo-esgotado")
        self.assertLess(r.segundos, 15.0)


class TestResolverComando(unittest.TestCase):
    def test_familia_desconhecida_rejeitada(self):
        with self.assertRaises(ErroExecucao):
            resolver_comando("steam:system", "jogo.exe")

    def test_wine_procura_binario(self):
        from unittest.mock import patch
        with patch("shutil.which", side_effect=lambda n: "/usr/bin/wine" if n == "wine" else None):
            self.assertEqual(resolver_comando("wine:system", "jogo.exe"),
                             ["/usr/bin/wine", "jogo.exe"])

    def test_proton_sem_binario_erro_honesto(self):
        from unittest.mock import patch
        with patch("shutil.which", return_value=None):
            with self.assertRaises(ErroExecucao):
                resolver_comando("proton:UMU-Proton-11", "jogo.exe")


class TestMotorAtiva(unittest.TestCase):
    def test_executar_desabilitado_nunca_toca_no_alvo(self):
        capacidades.habilitar("motor.ativa", False)
        plano = motor.PlanoExecucao("wine:system", {}, ["wine", "jogo.exe"], True, "jogo.exe")
        r = motor.executar(plano)
        self.assertFalse(r["execution_performed"])
        self.assertEqual(r["desfecho"], "DESCONHECIDO")

    def test_executar_habilitado_roda_stub(self):
        capacidades.habilitar("motor.ativa", True)
        try:
            plano = motor.PlanoExecucao("stub", {}, _stub(0, "ok"), True, "alvo.exe")
            r = motor.executar(plano, permitido=True)
            self.assertTrue(r["execution_performed"])
            self.assertEqual(r["desfecho"], "ok")
        finally:
            capacidades.habilitar("motor.ativa", False)

    def test_planejar_inclui_alvo_e_env(self):
        s = Sintese(1, [], RunnerEscolha("wine:system", "INFERIDO"))
        plano = motor.planejar(s, alvo="/caminho/jogo.exe")
        self.assertEqual(plano.alvo, "/caminho/jogo.exe")
        self.assertEqual(plano.argv, ["wine:system"])
        self.assertTrue(plano.valido)


if __name__ == "__main__":
    unittest.main()
