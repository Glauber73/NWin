"""Coordenação — o ciclo do M0: analisar → sintetizar → (executar) → relatar → aprender."""
from __future__ import annotations

import time

from ..armazenamento.base import Base
from ..contratos import RelatorioV1
from ..ia.caderno import resumo_por_runner
from ..ia.dsl import sintetizar_n1
from ..ia.julgador import julgar
from ..motor import executar as executar_plano
from ..motor import planejar, simular
from .dicionario import Dicionario

MOTIVO_MOTOR = "execucao real requer capacidade motor.ativa; sem ela o desfecho e DESCONHECIDO"


class Ciclo:
    def __init__(self, base: Base, agora_ts: float | None = None) -> None:
        self.base = base
        self.dicionario = Dicionario(base)
        self._agora_fixo = agora_ts

    def _agora(self) -> float:
        return self._agora_fixo if self._agora_fixo is not None else time.time()

    def analisar(self, caminho: str) -> dict:
        return self.dicionario.analisar(caminho).to_dict()

    def sintetizar(self, sha256: str, candidatos: list[str] | None = None,
                   temperatura: float = 1.75) -> dict:
        entrada = self.dicionario.carregar(sha256)
        resumo = resumo_por_runner(
            [h.__dict__ for h in entrada.historico] if entrada.historico else [], self._agora())
        decisao = julgar(entrada.necessidades, resumo, candidatos, temperatura)
        previos = {n.id: n.estado for n in entrada.necessidades}
        sintese = sintetizar_n1(entrada.necessidades, decisao, previos)
        entrada.sintese = sintese
        self.dicionario.salvar(entrada)
        simulacao = simular(sintese, entrada.necessidades, resumo)
        return {"decisao": decisao.to_dict(), "sintese": sintese.to_dict(),
                "simulacao": simulacao.to_dict()}

    def executar(self, sha256: str, alvo: str | None = None,
                 limite_s: float = 120.0) -> dict:
        from .. import capacidades
        if not capacidades.ativa("motor.ativa"):
            return {"desfecho": "DESCONHECIDO", "execution_performed": False, "motivo": MOTIVO_MOTOR}
        entrada = self.dicionario.carregar(sha256)
        if entrada.sintese is None:
            return {"desfecho": "DESCONHECIDO", "execution_performed": False,
                    "motivo": "sem síntese: chame sintetizar() antes de executar"}
        plano = planejar(entrada.sintese, alvo)
        resultado = executar_plano(plano, limite_s, permitido=True)
        if not resultado.get("execution_performed"):
            return resultado
        desfecho = {"ok": 2, "ok-ressalvas": 1, "fail": 0}.get(resultado.get("desfecho"), 1)
        erros = []
        if resultado.get("assinatura"):
            erros.append({"assinatura": resultado["assinatura"],
                          "codigo_saida": resultado.get("codigo_saida"),
                          "tempo_esgotado": resultado.get("tempo_esgotado", False)})
        fecho = self.fechar_ciclo(sha256, desfecho, erros, ambiente="local",
                                  duracao_s=resultado.get("segundos", 0.0),
                                  runner_executado=plano.runner)
        return {"execucao": resultado, **fecho}

    def fechar_ciclo(self, sha256: str, desfecho: int, erros: list[dict] | None = None,
                     ambiente: str = "laboratorio", duracao_s: float = 0.0,
                     limpeza_ok: bool = True, runner_executado: str | None = None) -> dict:
        entrada = self.dicionario.carregar(sha256)
        sintese = entrada.sintese
        abstencao = sintese.runner.abstencao if (sintese and sintese.runner) else None
        runner = runner_executado or (sintese.runner.escolha if sintese and sintese.runner else None)
        resumo = resumo_por_runner([h.__dict__ for h in entrada.historico], self._agora())
        simulacao = simular(sintese, entrada.necessidades, resumo)
        relatorio = RelatorioV1(
            programa={"sha256": sha256, "nome": entrada.programa.sha256[:12], "frontend": "windows"},
            fases={"analise": {"realizada": True, "resumo": "estatica"},
                   "simulacao": {"realizada": True, **simulacao.to_dict()},
                   "diagnostico": {"realizada": True, "h_p": 1.0 if abstencao else 0.0,
                                   "abstencao": abstencao},
                   "execucao": {"realizada": True, "sandbox": ambiente}},
            sintese_aplicada=sintese.to_dict() if sintese else {},
            desfecho=desfecho,
            erros_detectados=erros or [],
            duracao_s=duracao_s,
            limpeza={"processos_restantes": 0, "sandbox_removido": limpeza_ok},
            aprendizado={"dicionario_alterado": False, "curas_promovidas": [], "condenacoes": []},
        )
        caminho = self.base.registrar_relatorio(relatorio.to_dict())
        diff = self.dicionario.aplicar_relatorio(entrada, relatorio, str(caminho), self._agora(),
                                                 runner_executado=runner)
        return {"relatorio": str(caminho), "diff_dicionario": diff}

    def estado(self, sha256: str) -> dict:
        return self.dicionario.carregar(sha256).to_dict()
