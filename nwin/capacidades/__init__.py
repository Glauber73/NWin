"""CAPACIDADES — extensões opcionais com degradação honesta. Nada aqui é requisito do núcleo."""
from __future__ import annotations

_REGISTRO: dict[str, bool] = {
    "motor.ativa": False,
    "rust.accel": False,
    "llm.local": False,
}

_NOMES = frozenset(_REGISTRO)


def ativa(nome: str) -> bool:
    return _REGISTRO.get(nome, False)


def habilitar(nome: str, valor: bool = True) -> None:
    if nome not in _NOMES:
        raise KeyError(f"capacidade desconhecida: {nome}")
    _REGISTRO[nome] = valor


def catalogo() -> dict[str, bool]:
    return dict(_REGISTRO)
