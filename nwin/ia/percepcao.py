"""Percepção — traduz sinais da análise estática em necessidades com estado de evidência.

O mapa de regras é derivado do acervo real (scripts/gerar_regras.py): cada
entrada comprova a regra que os relatórios do nanomol/nanocore validaram.
"""
from __future__ import annotations

from .regras import REGRAS_DLL
from ..contratos import Necessidade
from ..ferramentas.pe_parser import AnalisePE


def id_por_dll(dll: str) -> str:
    info = REGRAS_DLL.get(dll.lower())
    return f"regra.{info['regra']}" if info else f"dll.{dll.lower()}"


def necessidades_de_pe(analise: AnalisePE) -> list[Necessidade]:
    por_id: dict[str, Necessidade] = {}
    for dll in analise.imports:
        nome = dll.lower()
        if nome.startswith("api-ms-"):
            chave = "api.apiset"
            estado, conf = "DESCONHECIDO", 0.3
            evidencia = f"import: {dll}"
        elif nome in REGRAS_DLL:
            chave = id_por_dll(nome)
            estado, conf = "OBSERVADO", REGRAS_DLL[nome]["confianca"]
            evidencia = f"import: {dll} (regra {REGRAS_DLL[nome]['regra']}/{REGRAS_DLL[nome]['provider']})"
        else:
            chave = f"dll.{nome}"
            estado, conf = "DESCONHECIDO", 0.2
            evidencia = f"import: {dll} (sem regra no acervo)"
        existente = por_id.get(chave)
        if existente is None:
            por_id[chave] = Necessidade(chave, estado, [evidencia], conf)
        else:
            existente.evidencia.append(evidencia)
    return list(por_id.values())
