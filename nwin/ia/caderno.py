"""Caderno — memória cronológica com peso logarítmico e decaimento temporal."""
from __future__ import annotations

import math

DECAY_POR_DIA = 0.02


def peso(n_duplicatas: int, dias: float) -> float:
    return (1.0 + math.log(n_duplicatas)) * math.exp(-DECAY_POR_DIA * max(dias, 0.0))


def registrar(historico: list[dict], novo: dict, agora_ts: float) -> list[dict]:
    entrada = dict(novo)
    entrada["ts"] = agora_ts
    return historico + [entrada]


def resumo_por_runner(historico: list[dict], agora_ts: float) -> dict[str, dict]:
    grupos: dict[str, list[dict]] = {}
    for r in historico:
        runner = r.get("runner")
        if not runner:
            continue
        grupos.setdefault(runner, []).append(r)
    saida: dict[str, dict] = {}
    for runner, regs in grupos.items():
        chaves: dict[tuple, int] = {}
        for r in regs:
            k = (r["desfecho"], runner, r.get("ambiente", ""))
            chaves[k] = chaves.get(k, 0) + 1
        pos = neg = parcial = total = 0.0
        for (desfecho, _runner, ambiente), n in chaves.items():
            ts_ref = next((r.get("ts", 0.0) for r in regs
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
        saida[runner] = {"positivo": pos, "negativo": neg, "parcial": parcial, "total": total,
                         "execucoes": len(regs)}
    return saida
