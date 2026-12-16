"""Julgador — recomenda com confiança mensurável e abstenção honesta."""
from __future__ import annotations

import math
from dataclasses import dataclass, field

T_PADRAO = 1.75
LIMITE_ENTROPIA = 0.85
LIMITE_CONFLITO = 0.33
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


def julgar(necessidades: list, resumo: dict[str, dict], candidatos: list[str] | None = None,
           temperatura: float = T_PADRAO) -> Decisao:
    nomes = list(dict.fromkeys((candidatos or []) + list(resumo.keys()) + list(RUNNERS_PADRAO)))
    scores: dict[str, float] = {}
    for nome in nomes:
        r = resumo.get(nome)
        if r is None:
            scores[nome] = 0.0
            continue
        scores[nome] = 3.0 * r["positivo"] - 3.0 * r["negativo"] + 1.0 * r["parcial"]

    maior = max(scores.values(), default=0.0)
    exps = {n: math.exp((scores[n] - maior) / temperatura) for n in nomes}
    soma = sum(exps.values())
    probs = {n: exps[n] / soma for n in nomes}
    h_p = _entropia_normalizada(list(probs.values()))
    hipoteses = [{"runner": n, "score": round(scores[n], 3), "P": probs[n]} for n in nomes]
    hipoteses.sort(key=lambda h: (-h["P"], h["runner"]))

    if not resumo:
        so_fracos = all(n.estado in ("INFERIDO", "DESCONHECIDO") for n in necessidades) if necessidades else True
        if so_fracos:
            return Decisao(None, "DESCONHECIDO",
                           {"motivo": "evidencia_insuficiente",
                            "detalhe": "sem historico e sem necessidade observada"}, h_p, hipoteses)

    for nome, r in resumo.items():
        if r["positivo"] > 0 and r["negativo"] > 0:
            conflito = r["negativo"] / (r["positivo"] + r["negativo"])
            if conflito >= LIMITE_CONFLITO:
                return Decisao(None, "DESCONHECIDO",
                               {"motivo": "conflito_memoria",
                                "detalhe": f"{nome}: ok e falha com pesos semelhantes"}, h_p, hipoteses)

    if h_p > LIMITE_ENTROPIA:
        return Decisao(None, "DESCONHECIDO",
                       {"motivo": "entropia_alta", "detalhe": f"H(P)={h_p:.3f} > {LIMITE_ENTROPIA}"},
                       h_p, hipoteses)

    vencedor = max(nomes, key=lambda n: probs[n])
    r = resumo.get(vencedor)
    if r and r["positivo"] > 0:
        estado = "CONFIRMADO_EM_TESTE"
    elif r:
        estado = "INFERIDO"
    else:
        estado = "INFERIDO"
    return Decisao(vencedor, estado, None, h_p, hipoteses)
