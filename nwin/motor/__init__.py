"""MOTOR — decide apenas o COMO. A execução real é uma capacidade separada e desativada por padrão."""
from __future__ import annotations

import dataclasses
from dataclasses import dataclass, field

from ..contratos import Sintese
from ..ia.caderno import familia_de
from ..ia.regras import REGRAS_DLL

_COBERTURA_DO_RUNNER = frozenset({"dxvk", "vkd3d-proton"})


def _coberta_pelo_runner(id_necessidade: str) -> bool:
    if not id_necessidade.startswith("regra."):
        return False
    regra = id_necessidade[len("regra."):]
    for info in REGRAS_DLL.values():
        if info["regra"] == regra:
            return info["provider"] in _COBERTURA_DO_RUNNER
    return False

VEREDITOS = ("PASS", "FAIL", "NOT_VERIFIED")


@dataclass
class PlanoExecucao:
    runner: str | None
    env: dict = field(default_factory=dict)
    argv: list[str] = field(default_factory=list)
    valido: bool = False
    alvo: str | None = None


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


def planejar(sintese: Sintese, alvo: str | None = None) -> PlanoExecucao:
    env: dict[str, str] = {}
    for a in sintese.atomos:
        if a.op == "env":
            chave, _, valor = a.valor.partition("=")
            if chave:
                env[chave] = valor
    runner = sintese.runner.escolha if sintese.runner else None
    argv = [runner] if runner else []
    return PlanoExecucao(runner, env, argv, bool(runner), alvo)


def executar(plano: PlanoExecucao, limite_s: float = 120.0,
             permitido: bool | None = None) -> dict:
    """Executa o plano de verdade — apenas com a capacidade `motor.ativa` habilitada.

    Sem a capacidade, o desfecho é DESCONHECIDO e nada toca no alvo: o NWin
    nunca executa por padrão. Com a capacidade, o desfecho e a assinatura de
    falha seguem o vocabulário canônico do acervo.
    """
    from .. import capacidades
    if permitido is None:
        permitido = capacidades.ativa("motor.ativa")
    if not permitido:
        return {"desfecho": "DESCONHECIDO", "execution_performed": False,
                "motivo": "capacidade motor.ativa nao habilitada; NWin nunca executa por padrao"}
    from ..capacidades.execucao import rodar_plano
    resultado = rodar_plano(plano, limite_s)
    d = resultado.to_dict()
    d["execution_performed"] = True
    d["desfecho"] = {2: "ok", 1: "ok-ressalvas", 0: "fail"}[resultado.desfecho]
    return d


def simular(sintese: Sintese | None, necessidades: list, resumo: dict[str, dict]) -> ResultadoSimulacao:
    """Pré-voo: valida a síntese contra o Dicionário e a memória, sem tocar no alvo.

    PASS valida cobertura de cura e ausência de condenação — não garante o
    funcionamento interno do programa (um jogo com bug próprio falha mesmo
    com PASS; o julgador sinaliza isso com falha_interna_programa).
    """
    avisos: list[str] = []
    nao_cobertos: list[str] = []
    condenacoes: list[str] = []

    if sintese is None or sintese.runner is None:
        return ResultadoSimulacao("NOT_VERIFIED",
                                  avisos + ["sintese ausente ou com abstencao; nada a validar"])

    runner = sintese.runner.escolha
    if sintese.runner.abstencao is not None:
        motivo = sintese.runner.abstencao.get("motivo")
        detalhe = sintese.runner.abstencao.get("detalhe", "")
        return ResultadoSimulacao("NOT_VERIFIED",
                                  avisos + [f"julgador absteve ({motivo}): {detalhe}"])

    r = resumo.get(runner)
    if r is None:
        familia = familia_de(runner)
        r = resumo.get(familia)
        if r is not None:
            avisos.append(f"runner {runner} julgado pela família {familia}")
    if r is None:
        avisos.append(f"runner {runner} sem evidencia local (INFERIDO)")
    elif r["execucoes"] >= 2 and r["negativo"] > r["positivo"]:
        condenacoes.append(runner)
        return ResultadoSimulacao("FAIL", avisos, nao_cobertos, condenacoes)

    curados = {a.alvo for a in sintese.atomos if a.alvo}
    for n in necessidades:
        if n.estado == "OBSERVADO" and n.id not in curados and not _coberta_pelo_runner(n.id):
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
