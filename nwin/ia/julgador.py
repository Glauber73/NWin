"""Julgador — recomenda com confiança mensurável e abstenção honesta.

v0.3: a memória é lida por família de runner, não só pelo nome concreto. Um
candidato genérico (`proton:latest`) herda o histórico das variantes
(`proton:Proton-XX`) com desconto, e a condenação por falhas persistentes
passa a impedir a escolha — no acervo, a condenação nunca disparava porque a
memória ficava sob nomes que o julgador nunca escolhia.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

from .caderno import condenado, diagnosticar, familia_de, resumo_por_familia

T_PADRAO = 1.75
LIMITE_ENTROPIA = 0.85
LIMITE_CONFLITO = 0.33
HERANCA_FAMILIA = 0.7
RUNNERS_PADRAO = ("proton:latest", "wine:system")


@dataclass
class Decisao:
    escolha: str | None
    estado: str
    abstencao: dict | None = None
    h_p: float = 0.0
    hipoteses: list[dict] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {"escolha": self.escolha, "estado": self.estado, "abstencao": self.abstencao,
                "h_p": round(self.h_p, 4),
                "hipoteses": [{**h, "P": round(h["P"], 4)} for h in self.hipoteses]}


def _entropia_normalizada(prob: list[float]) -> float:
    k = len(prob)
    if k <= 1:
        return 0.0
    h = -sum(p * math.log(p) for p in prob if p > 0.0)
    return h / math.log(k)


def _score_de(nome: str, resumo: dict[str, dict]) -> float | None:
    r = resumo.get(nome)
    if r is not None:
        return 3.0 * r["positivo"] - 3.0 * r["negativo"] + 1.0 * r["parcial"]
    r = resumo.get(familia_de(nome))
    if r is not None:
        return (3.0 * r["positivo"] - 3.0 * r["negativo"] + 1.0 * r["parcial"]) * HERANCA_FAMILIA
    return None


def julgar(necessidades: list, resumo: dict[str, dict], candidatos: list[str] | None = None,
           temperatura: float = T_PADRAO, historico: list[dict] | None = None) -> Decisao:
    nomes = list(dict.fromkeys((candidatos or []) + list(resumo.keys()) + list(RUNNERS_PADRAO)))

    diag = diagnosticar(historico or [])
    if diag.get("falha_invariante"):
        return Decisao(None, "DESCONHECIDO",
                       {"motivo": "falha_interna_programa",
                        "detalhe": (f"assinatura {diag['assinatura']} repetida sob "
                                    f"{'+'.join(diag['familias'])}; runner não é a causa")},
                       0.0, [])

    proibidos = condenado(resumo) | condenado(resumo_por_familia(historico or [], _ts_max(historico)))
    livres = [n for n in nomes if n not in proibidos
              and familia_de(n) not in {familia_de(p) for p in proibidos}]
    if nomes and not livres:
        return Decisao(None, "DESCONHECIDO",
                       {"motivo": "falha_sistemica",
                        "detalhe": "todos os runners conhecidos foram condenados pela memória"},
                       0.0, [])

    scores = {n: (_score_de(n, resumo) if n in livres else None) for n in nomes}
    validos = {n: s for n, s in scores.items() if s is not None}
    if not validos and not resumo:
        so_fracos = all(n.estado in ("INFERIDO", "DESCONHECIDO") for n in necessidades) if necessidades else True
        if so_fracos:
            return Decisao(None, "DESCONHECIDO",
                           {"motivo": "evidencia_insuficiente",
                            "detalhe": "sem historico e sem necessidade observada"}, 0.0, [])
    if not validos:
        validos = {n: 0.0 for n in livres}

    maior = max(validos.values())
    exps = {n: math.exp((s - maior) / temperatura) for n, s in validos.items()}
    soma = sum(exps.values())
    probs = {n: exps[n] / soma for n in validos}
    h_p = _entropia_normalizada(list(probs.values()))
    hipoteses = [{"runner": n, "score": round(s, 3), "P": probs[n]} for n, s in validos.items()]
    hipoteses.sort(key=lambda h: (-h["P"], h["runner"]))

    for nome, r in resumo.items():
        if r["positivo"] > 0 and r["negativo"] > 0:
            conflito = r["negativo"] / (r["positivo"] + r["negativo"])
            if conflito >= LIMITE_CONFLITO and nome in validos:
                return Decisao(None, "DESCONHECIDO",
                               {"motivo": "conflito_memoria",
                                "detalhe": f"{nome}: ok e falha com pesos semelhantes"}, h_p, hipoteses)

    if h_p > LIMITE_ENTROPIA and len(validos) > 1:
        return Decisao(None, "DESCONHECIDO",
                       {"motivo": "entropia_alta", "detalhe": f"H(P)={h_p:.3f} > {LIMITE_ENTROPIA}"},
                       h_p, hipoteses)

    vencedor = max(validos, key=lambda n: probs[n])
    r = resumo.get(vencedor) or resumo.get(familia_de(vencedor))
    estado = "CONFIRMADO_EM_TESTE" if r and r["positivo"] > 0 else "INFERIDO"
    return Decisao(vencedor, estado, None, h_p, hipoteses)


def _ts_max(historico: list[dict] | None) -> float:
    return max((r.get("ts", 0.0) for r in historico or []), default=0.0)
