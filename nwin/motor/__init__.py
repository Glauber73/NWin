"""MOTOR — decide apenas o COMO. A execução real é uma capacidade separada e desativada por padrão."""
from __future__ import annotations

import dataclasses
from dataclasses import dataclass, field

from ..contratos import Sintese

VEREDITOS = ("PASS", "FAIL", "NOT_VERIFIED")


@dataclass
class PlanoExecucao:
    runner: str | None
    env: dict = field(default_factory=dict)
    argv: list[str] = field(default_factory=list)
    valido: bool = False


@dataclass
class ResultadoSimulacao:
    veredito: str
    avisos: list[str] = field(default_factory=list)
    nao_cobertos: list[str] = field(default_factory=list)
    condenacoes: list[str] = field(default_factory=list)

    def __post_init__(self) -> None:
        if self.veredito not in VEREDITOS:
            raise ValueError(f"veredito invalido: {self.veredito!r}")

    def to_dict(self) -> dict:
        return dataclasses.asdict(self)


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


def simular(sintese: Sintese | None, necessidades: list, resumo: dict[str, dict]) -> ResultadoSimulacao:
    """Pré-voo: valida a síntese contra o Dicionário e a memória, sem tocar no alvo."""
    avisos: list[str] = []
    nao_cobertos: list[str] = []
    condenacoes: list[str] = []

    if sintese is None or sintese.runner is None:
        return ResultadoSimulacao("NOT_VERIFIED",
                                  avisos + ["sintese ausente ou com abstencao; nada a validar"])

    runner = sintese.runner.escolha
    if sintese.runner.abstencao is not None:
        return ResultadoSimulacao("NOT_VERIFIED",
                                  avisos + [f"julgador absteve ({sintese.runner.abstencao.get('motivo')})"])

    r = resumo.get(runner)
    if r is None:
        avisos.append(f"runner {runner} sem evidencia local (INFERIDO)")
    elif r["execucoes"] >= 2 and r["negativo"] > r["positivo"]:
        condenacoes.append(runner)
        return ResultadoSimulacao("FAIL", avisos, nao_cobertos, condenacoes)

    curados = {a.alvo for a in sintese.atomos if a.alvo}
    for n in necessidades:
        if n.estado == "OBSERVADO" and n.id not in curados and not n.id.startswith("api.graphics"):
            nao_cobertos.append(n.id)
    if nao_cobertos:
        avisos.append(f"{len(nao_cobertos)} necessidade(s) observada(s) sem cura conhecida")

    vistos: set[tuple] = set()
    for a in sintese.atomos:
        chave = (a.op, a.alvo)
        if chave in vistos:
            avisos.append(f"atomo duplicado: {a.op} {a.alvo}")
        vistos.add(chave)
        if a.op == "env" and "=" not in a.valor:
            return ResultadoSimulacao("FAIL", avisos + [f"atom env malformado: {a.valor}"],
                                      nao_cobertos, condenacoes)

    veredito = "PASS" if not condenacoes else "FAIL"
    return ResultadoSimulacao(veredito, avisos, nao_cobertos, condenacoes)
