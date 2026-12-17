"""Caderno — memória cronológica com peso logarítmico e decaimento temporal.

Identidade de runner em dois níveis: o nome concreto (`proton:Proton-XX`) e a
família (`proton`). O acervo provou que a memória espalhada por variantes de
nome impede a condenação (benchmark: FAIL=0), então a família é cidadã de
primeira classe aqui.
"""
from __future__ import annotations

import math

DECAY_POR_DIA = 0.02
MIN_FALHAS_INVARIANTE = 3
FRACAO_INVARIANTE = 0.8


def familia_de(nome: str | None) -> str:
    return str(nome or "").split(":", 1)[0]


def peso(n_duplicatas: int, dias: float) -> float:
    return (1.0 + math.log(n_duplicatas)) * math.exp(-DECAY_POR_DIA * max(dias, 0.0))


def registrar(historico: list[dict], novo: dict, agora_ts: float) -> list[dict]:
    entrada = dict(novo)
    entrada["ts"] = agora_ts
    return historico + [entrada]


def _normalizar_assinatura(assinatura: str | None) -> str | None:
    if not assinatura:
        return None
    return str(assinatura).split("@", 1)[0]


def _agregar(regs: list[dict], agora_ts: float, chave_grupo) -> dict[str, dict]:
    grupos: dict[str, list[dict]] = {}
    for r in regs:
        nome = chave_grupo(r)
        if not nome:
            continue
        grupos.setdefault(nome, []).append(r)
    saida: dict[str, dict] = {}
    for nome, do_grupo in grupos.items():
        chaves: dict[tuple, int] = {}
        for r in do_grupo:
            k = (r["desfecho"], nome, r.get("ambiente", ""))
            chaves[k] = chaves.get(k, 0) + 1
        pos = neg = parcial = total = 0.0
        for (desfecho, _nome, ambiente), n in chaves.items():
            ts_ref = next((r.get("ts", 0.0) for r in do_grupo
                           if r["desfecho"] == desfecho and r.get("ambiente", "") == ambiente), 0.0)
            dias = (agora_ts - ts_ref) / 86400.0
            p = peso(n, dias)
            total += p
            if desfecho == 2:
                pos += p
            elif desfecho == 0:
                neg += p
            else:
                parcial += p
        saida[nome] = {"positivo": pos, "negativo": neg, "parcial": parcial, "total": total,
                       "execucoes": len(do_grupo)}
    return saida


def resumo_por_runner(historico: list[dict], agora_ts: float) -> dict[str, dict]:
    return _agregar(historico, agora_ts, lambda r: r.get("runner"))


def resumo_por_familia(historico: list[dict], agora_ts: float) -> dict[str, dict]:
    return _agregar(historico, agora_ts, lambda r: familia_de(r.get("runner")))


def condenado(resumo: dict[str, dict]) -> set[str]:
    return {nome for nome, r in resumo.items()
            if r["execucoes"] >= 2 and r["negativo"] > r["positivo"]}


def diagnosticar(historico: list[dict]) -> dict:
    """Detecta falha invariante ao runner: mesma assinatura sob famílias distintas.

    Se o programa falha do mesmo jeito sob wine e sob proton, o runner não é a
    causa — trocar de runner é desperdício (o acervo mostra 6 programas assim).
    """
    falhas = [r for r in historico if r.get("desfecho") == 0]
    com_sig = [r for r in falhas if _normalizar_assinatura(r.get("assinatura"))]
    if len(com_sig) < MIN_FALHAS_INVARIANTE:
        return {"falha_invariante": False}
    por_sig: dict[str, set[str]] = {}
    for r in com_sig:
        por_sig.setdefault(_normalizar_assinatura(r.get("assinatura")), set()).add(
            familia_de(r.get("runner")))
    dominante, familias = max(por_sig.items(), key=lambda kv: (len(kv[1]), sum(
        1 for r in com_sig if _normalizar_assinatura(r.get("assinatura")) == kv[0])))
    ocorrencias = sum(1 for r in com_sig if _normalizar_assinatura(r.get("assinatura")) == dominante)
    if len(familias) >= 2 and ocorrencias / len(com_sig) >= FRACAO_INVARIANTE:
        return {"falha_invariante": True, "assinatura": dominante,
                "familias": sorted(familias), "ocorrencias": ocorrencias}
    return {"falha_invariante": False}
