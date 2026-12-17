"""Constrói os corpora do benchmark a partir dos relatórios ricos do acervo.

Normaliza os dois esquemas de relatório encontrados no acervo para o formato
de replay: schema A (rico, com necessidades e desfecho) e schema B (antigo).

Uso: python3 scripts/construir_corpus.py [pasta/Relatorios] [pasta_saida]
"""
from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
PADRAO_FONTE = Path("/tmp/acervo/Relatorios")
PADRAO_SAIDA = RAIZ / "scripts" / "benchmark_corpus"


def normalizar_rico(d: dict, fonte: str) -> dict | None:
    if "programa" not in d:
        return None
    resultado = d.get("resultado") or {}
    desf = resultado.get("desfecho")
    if desf == "unknown":
        return None
    necessidades = d.get("necessidades") or []
    return {
        "sha": (d.get("sha256") or "")[:12],
        "prog": d["programa"],
        "quando": d.get("quando"),
        "runner": d.get("runner"),
        "tipo": (d.get("runner_info") or {}).get("tipo") or str(d.get("runner") or "").split(":")[0],
        "desf": desf,
        "needs": [n["need"] for n in necessidades if isinstance(n, dict) and n.get("need")],
        "ativos": [n["need"] for n in necessidades
                  if isinstance(n, dict) and n.get("active") and n.get("need")],
        "sem_regra": d.get("sem_regra") or [],
        "assinatura": resultado.get("assinatura_falha"),
        "fonte": fonte,
    }


def main() -> int:
    fonte = Path(sys.argv[1]) if len(sys.argv) > 1 else PADRAO_FONTE
    saida_dir = Path(sys.argv[2]) if len(sys.argv) > 2 else PADRAO_SAIDA
    saida_dir.mkdir(parents=True, exist_ok=True)

    chaves_a: set[tuple] = set()
    linhas_a: list[str] = []
    descartes: Counter = Counter()
    anteriores = saida_dir / "corpus_a.jsonl"
    if anteriores.exists():
        for linha in anteriores.read_text(encoding="utf-8").splitlines():
            if not linha.strip():
                continue
            reg = json.loads(linha)
            chave = (reg.get("sha"), reg.get("quando"))
            chaves_a.add(chave)
            linhas_a.append(json.dumps({**reg, "fonte": reg.get("fonte", "legado")}, ensure_ascii=False))
    for f in sorted(fonte.glob("*.json")):
        try:
            d = json.loads(f.read_text(encoding="utf-8", errors="replace"))
        except (json.JSONDecodeError, OSError):
            descartes["json_invalido"] += 1
            continue
        reg = normalizar_rico(d, "acervo")
        if reg is None:
            descartes["sem_schema_rico_ou_unknown"] += 1
            continue
        chave = (reg["sha"], reg["quando"])
        if chave in chaves_a:
            descartes["duplicata"] += 1
            continue
        chaves_a.add(chave)
        linhas_a.append(json.dumps(reg, ensure_ascii=False))

    chaves_b: set[tuple] = set()
    linhas_b: list[str] = []
    anteriores_b = saida_dir / "corpus_b.jsonl"
    if anteriores_b.exists():
        for linha in anteriores_b.read_text(encoding="utf-8").splitlines():
            if not linha.strip():
                continue
            partes = linha.split("|")
            if len(partes) > 6:
                chaves_b.add((partes[1], partes[6], partes[2]))
            linhas_b.append(linha)
    for f in sorted(fonte.glob("*.json")):
        try:
            d = json.loads(f.read_text(encoding="utf-8", errors="replace"))
        except (json.JSONDecodeError, OSError):
            continue
        if "jogo" not in d:
            continue
        resultado = d.get("resultado") or {}
        runner = (d.get("runner_info") or {}).get("tipo") or d.get("runner") or "?"
        codigo = resultado.get("codigo_saida")
        duracao = resultado.get("segundos")
        linha = ("B|" + "|".join([
            d["jogo"], runner, resultado.get("desfecho") or "?",
            "" if codigo is None else str(codigo),
            "" if duracao is None else str(duracao),
            d.get("quando") or "",
        ]))
        chave = (d["jogo"], d.get("quando"), runner)
        if chave in chaves_b:
            descartes["duplicata_b"] += 1
            continue
        chaves_b.add(chave)
        linhas_b.append(linha)

    (saida_dir / "corpus_a.jsonl").write_text("\n".join(linhas_a) + "\n", encoding="utf-8")
    (saida_dir / "corpus_b.jsonl").write_text("\n".join(linhas_b) + "\n", encoding="utf-8")
    print(f"schema A: {len(linhas_a)} execuções | schema B: {len(linhas_b)} | descartes: {dict(descartes)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
