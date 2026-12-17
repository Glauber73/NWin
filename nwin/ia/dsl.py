"""DSL — os átomos são a linguagem da base declarativa (nível 1).

A cura de cada necessidade vem da regra comprovada pelo acervo: o provider
registrado nos relatórios reais (`winetricks:vcrun2022`, `dxvk`,
`vkd3d-proton`, `faudio`...) vira um átomo executável.
"""
from __future__ import annotations

from .regras import REGRAS_DLL
from ..contratos import Atomo, RunnerEscolha, Sintese

_CURAS_ESPECIAIS: dict[str, tuple[str, str]] = {
    "wine-mono / winetricks dotnet*": ("verbo", "dotnet48"),
}


def _cura_de(provider: str | None) -> tuple[str, str] | None:
    p = provider or ""
    if p in _CURAS_ESPECIAIS:
        return _CURAS_ESPECIAIS[p]
    if p.startswith("winetricks:"):
        return ("verbo", p.split(":", 1)[1])
    if p in ("dxvk", "vkd3d-proton"):
        return ("override", p)
    if p == "faudio":
        return ("verbo", "faudio")
    return None


def _regra_da_necessidade(id_nec: str) -> str | None:
    if not id_nec.startswith("regra."):
        return None
    return id_nec[len("regra."):]


def _provider_da_regra(regra: str) -> str | None:
    for _dll, info in sorted(REGRAS_DLL.items()):
        if info["regra"] == regra:
            return info["provider"]
    return None


def sintetizar_n1(necessidades: list, decisao, estados_previos: dict[str, str] | None = None) -> Sintese:
    previos = estados_previos or {}
    atomos: list[Atomo] = []
    for n in necessidades:
        regra = _regra_da_necessidade(n.id)
        if regra is None:
            continue
        cura = _cura_de(_provider_da_regra(regra))
        if cura is None:
            continue
        op, valor = cura
        estado = previos.get(n.id, "INFERIDO")
        atomos.append(Atomo(op, valor, estado, alvo=n.id))
    runner = RunnerEscolha(decisao.escolha, decisao.estado, decisao.abstencao) if decisao else None
    return Sintese(1, atomos, runner)
