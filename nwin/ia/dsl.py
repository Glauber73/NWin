"""DSL — os átomos são a linguagem da base declarativa (nível 1)."""
from __future__ import annotations

from ..contratos import Atomo, RunnerEscolha, Sintese

_MAPA_CURAS: dict[str, tuple[str, str]] = {
    "runtime.msvc.2015-2022": ("verbo", "vcrun2022"),
    "runtime.msvc.2008": ("verbo", "vcrun2008"),
    "runtime.mfc.2008": ("verbo", "vcrun2008"),
    "runtime.d3dx9": ("verbo", "d3dx9"),
}


def sintetizar_n1(necessidades: list, decisao, estados_previos: dict[str, str] | None = None) -> Sintese:
    previos = estados_previos or {}
    atomos: list[Atomo] = []
    for n in necessidades:
        cura = _MAPA_CURAS.get(n.id)
        if cura is None:
            continue
        op, valor = cura
        estado = previos.get(n.id, "INFERIDO")
        atomos.append(Atomo(op, valor, estado, alvo=n.id))
    runner = RunnerEscolha(decisao.escolha, decisao.estado, decisao.abstencao) if decisao else None
    return Sintese(1, atomos, runner)
