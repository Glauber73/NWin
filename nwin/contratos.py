"""Contratos de dados versionados. Nenhum módulo conversa sem passar por aqui."""
from __future__ import annotations

import dataclasses
from dataclasses import dataclass, field

ESTADOS_EVIDENCIA = frozenset({"OBSERVADO", "INFERIDO", "CONFIRMADO_EM_TESTE", "DESCONHECIDO"})
OPS_ATOMO = frozenset({"verbo", "override", "env", "runner", "winver", "dxvk", "dxvk_conf"})
MOTIVOS_ABSTENCAO = frozenset({"conflito_memoria", "evidencia_insuficiente", "entropia_alta",
                               "falha_interna_programa", "falha_sistemica"})


class ErroContrato(ValueError):
    pass


def _exigir(condicao: bool, msg: str) -> None:
    if not condicao:
        raise ErroContrato(msg)


@dataclass
class ProgramaInfo:
    sha256: str
    formato: str
    arquitetura: str
    frontend: str

    def to_dict(self) -> dict:
        return dataclasses.asdict(self)

    @staticmethod
    def from_dict(d: dict) -> "ProgramaInfo":
        return ProgramaInfo(d["sha256"], d["formato"], d["arquitetura"], d["frontend"])


@dataclass
class Necessidade:
    id: str
    estado: str
    evidencia: list[str] = field(default_factory=list)
    confianca: float = 0.0

    def __post_init__(self) -> None:
        _exigir(bool(self.id), "necessidade sem id")
        _exigir(self.estado in ESTADOS_EVIDENCIA, f"estado invalido: {self.estado!r}")
        _exigir(0.0 <= self.confianca <= 1.0, "confianca fora de [0,1]")

    def to_dict(self) -> dict:
        return dataclasses.asdict(self)

    @staticmethod
    def from_dict(d: dict) -> "Necessidade":
        return Necessidade(d["id"], d["estado"], list(d.get("evidencia", [])), float(d.get("confianca", 0.0)))


@dataclass
class Atomo:
    op: str
    valor: str
    estado: str
    alvo: str | None = None

    def __post_init__(self) -> None:
        _exigir(self.op in OPS_ATOMO, f"op invalida: {self.op!r}")
        _exigir(bool(self.valor), "atomo sem valor")
        _exigir(self.estado in ESTADOS_EVIDENCIA, f"estado invalido: {self.estado!r}")

    def to_dict(self) -> dict:
        return dataclasses.asdict(self)

    @staticmethod
    def from_dict(d: dict) -> "Atomo":
        return Atomo(d["op"], d["valor"], d["estado"], d.get("alvo"))


@dataclass
class RunnerEscolha:
    escolha: str | None
    estado: str
    abstencao: dict | None = None

    def __post_init__(self) -> None:
        if self.abstencao is not None:
            _exigir(self.abstencao.get("motivo") in MOTIVOS_ABSTENCAO, "motivo de abstencao invalido")
            _exigir(self.escolha is None, "abstencao nao pode ter escolha")
        _exigir(self.estado in ESTADOS_EVIDENCIA, f"estado invalido: {self.estado!r}")

    def to_dict(self) -> dict:
        return dataclasses.asdict(self)

    @staticmethod
    def from_dict(d: dict) -> "RunnerEscolha":
        return RunnerEscolha(d.get("escolha"), d["estado"], d.get("abstencao"))


@dataclass
class Sintese:
    nivel: int
    atomos: list[Atomo] = field(default_factory=list)
    runner: RunnerEscolha | None = None

    def __post_init__(self) -> None:
        _exigir(self.nivel in (1, 2, 3), "nivel de sintese invalido")

    def to_dict(self) -> dict:
        return {"nivel": self.nivel, "atomos": [a.to_dict() for a in self.atomos],
                "runner": self.runner.to_dict() if self.runner else None}

    @staticmethod
    def from_dict(d: dict) -> "Sintese":
        return Sintese(d["nivel"], [Atomo.from_dict(a) for a in d.get("atomos", [])],
                       RunnerEscolha.from_dict(d["runner"]) if d.get("runner") else None)


@dataclass
class EntradaHistorico:
    data: str
    desfecho: int
    ambiente: str
    evidencia: str
    runner: str | None = None
    peso: float = 0.0
    ts: float = 0.0
    assinatura: str | None = None

    def __post_init__(self) -> None:
        _exigir(self.desfecho in (0, 1, 2), "desfecho invalido (0,1,2)")

    def to_dict(self) -> dict:
        return dataclasses.asdict(self)


@dataclass
class EntradaDicionario:
    programa: ProgramaInfo
    necessidades: list[Necessidade] = field(default_factory=list)
    sintese: Sintese | None = None
    historico: list[EntradaHistorico] = field(default_factory=list)
    analise: dict = field(default_factory=dict)
    schema: str = "necessidades/v0"

    def to_dict(self) -> dict:
        return {
            "schema": self.schema,
            "programa": self.programa.to_dict(),
            "necessidades": [n.to_dict() for n in self.necessidades],
            "sintese": self.sintese.to_dict() if self.sintese else None,
            "historico": [h.to_dict() for h in self.historico],
            "analise": dict(self.analise),
        }

    @staticmethod
    def from_dict(d: dict) -> "EntradaDicionario":
        _exigir(d.get("schema") == "necessidades/v0", "schema incompativel")
        return EntradaDicionario(
            programa=ProgramaInfo.from_dict(d["programa"]),
            necessidades=[Necessidade.from_dict(n) for n in d.get("necessidades", [])],
            sintese=Sintese.from_dict(d["sintese"]) if d.get("sintese") else None,
            historico=[EntradaHistorico(**h) for h in d.get("historico", [])],
            analise=dict(d.get("analise", {})),
        )


@dataclass
class RelatorioV1:
    programa: dict
    fases: dict
    sintese_aplicada: dict
    desfecho: int
    erros_detectados: list[dict] = field(default_factory=list)
    duracao_s: float = 0.0
    limpeza: dict = field(default_factory=dict)
    aprendizado: dict = field(default_factory=dict)
    schema: str = "relatorio/v1"

    def __post_init__(self) -> None:
        _exigir(self.desfecho in (0, 1, 2), "desfecho invalido (0,1,2)")
        _exigir(bool(self.programa.get("sha256")), "relatorio sem sha256 do programa")
        _exigir(bool(self.fases), "relatorio sem fases")

    def to_dict(self) -> dict:
        d = dataclasses.asdict(self)
        d["schema"] = self.schema
        return d
