"""MOTOR — decide apenas o COMO. A execução real é uma capacidade separada e desativada por padrão."""
from __future__ import annotations

from dataclasses import dataclass, field

from ..contratos import Sintese


@dataclass
class PlanoExecucao:
    runner: str | None
    env: dict = field(default_factory=dict)
    argv: list[str] = field(default_factory=list)
    valido: bool = False


def planejar(sintese: Sintese) -> PlanoExecucao:
    env: dict[str, str] = {}
    for a in sintese.atomos:
        if a.op == "env":
            chave, _, valor = a.valor.partition("=")
            if chave:
                env[chave] = valor
    runner = sintese.runner.escolha if sintese.runner else None
    return PlanoExecucao(runner, env, [runner] if runner else [], bool(runner))


def executar(plano: PlanoExecucao) -> dict:
    return {"desfecho": "DESCONHECIDO", "execution_performed": False,
            "motivo": "capacidade motor.ativa nao habilitada; NWin nunca executa por padrao"}
