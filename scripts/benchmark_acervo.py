"""Benchmark: a Tríade do NWin contra as execuções reais dos protótipos (acervo Drive).

Replay honesto: para cada programa do acervo, as execuções são reproduzidas em
ordem cronológica. Antes de cada execução real, o NWin julga com a memória
daquele momento (julgador + caderno de verdade), e o veredito é comparado com
o que de fato aconteceu no host do autor. Nada é inventado: o corpus é o
conjunto de relatórios JSON que os protótipos gravaram.

Uso: python3 scripts/benchmark_acervo.py
Saída: stdout (resumo) + evidencias/benchmark-acervo.json (detalhes).
"""
from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from nwin.contratos import Necessidade
from nwin.ia.caderno import resumo_por_runner
from nwin.ia.dsl import sintetizar_n1
from nwin.ia.julgador import julgar
from nwin.ia.regras import REGRAS_DLL
from nwin.motor import simular

RAIZ = Path(__file__).resolve().parent
CORPUS = RAIZ / "benchmark_corpus"
DESFECHO = {"ok": 2, "ok-ressalvas": 1, "fail": 0}


def ts_de(reg: dict) -> float:
    quando = reg.get("quando") or ""
    for fmt in ("%Y-%m-%d %H:%M:%S", "%Y%m%d_%H%M%S"):
        try:
            return datetime.strptime(quando, fmt).replace(tzinfo=timezone.utc).timestamp()
        except ValueError:
            continue
    return 0.0


def necessidades_nwin(reg: dict) -> list[Necessidade]:
    saida: list[Necessidade] = []
    ativos = set(reg.get("ativos") or [])
    for dll in reg.get("needs") or []:
        if dll in ativos:
            saida.append(Necessidade(f"dll.{dll}", "OBSERVADO", [f"acervo: {dll}"], 0.85))
        else:
            saida.append(Necessidade(f"dll.{dll}", "INFERIDO", [f"acervo: {dll}"], 0.4))
    if not saida:
        saida.append(Necessidade("acervo.sem-necessidade-classificada", "INFERIDO",
                                 ["acervo: nanomol não classificou necessidade"], 0.3))
    return saida


def carregar_a(caminho: Path) -> dict[str, list[dict]]:
    grupos: dict[str, list[dict]] = {}
    for linha in caminho.read_text(encoding="utf-8").splitlines():
        if not linha.strip():
            continue
        reg = json.loads(linha)
        reg["_ts"] = ts_de(reg)
        grupos.setdefault(reg["sha"], []).append(reg)
    for lista in grupos.values():
        lista.sort(key=lambda r: r["_ts"])
    return grupos


def carregar_b(caminho: Path) -> list[dict]:
    vistos: set[tuple] = set()
    saida: list[dict] = []
    for linha in caminho.read_text(encoding="utf-8").splitlines():
        if not linha.strip():
            continue
        partes = linha.split("|")
        if len(partes) < 7 or partes[0] != "B":
            continue
        _, jogo, runner_base, tipo, code, dur, quando = partes[:7]
        chave = (jogo, quando, runner_base)
        if chave in vistos:
            continue
        vistos.add(chave)
        saida.append({"jogo": jogo, "runner": runner_base, "tipo": tipo,
                      "code": int(code) if code.lstrip("-").isdigit() else None,
                      "dur": float(dur) if dur else None, "quando": quando})
    return saida


def main() -> int:
    corpus_a = Path(sys.argv[1]) if len(sys.argv) > 1 else CORPUS / "corpus_a.jsonl"
    corpus_b_c = Path(sys.argv[2]) if len(sys.argv) > 2 else CORPUS / "corpus_b.jsonl"
    grupos = carregar_a(corpus_a)
    corpus_b = carregar_b(corpus_b_c)
    linhas: list[dict] = []
    regra_conhecida = 0
    regra_total = 0
    dll_cobertas_nwin: set[str] = set()
    dll_desconhecidas_nwin: dict[str, int] = {}
    mapa_nwin = {dll.lower() for dll in REGRAS_DLL}

    for sha, regs in sorted(grupos.items()):
        historico: list[dict] = []
        for reg in regs:
            agora = reg["_ts"]
            resumo = resumo_por_runner(historico, agora)
            needs = necessidades_nwin(reg)
            decisao = julgar(needs, resumo, None, historico=historico)
            previos = {n.id: n.estado for n in needs}
            sintese = sintetizar_n1(needs, decisao, previos)
            simulacao = simular(sintese, needs, resumo)
            desfecho = DESFECHO.get(reg.get("desf"), 1)
            previo = len(historico) > 0
            linhas.append({
                "sha": sha, "prog": reg["prog"], "quando": reg["quando"],
                "previo": previo,
                "escolha": decisao.escolha, "estado": decisao.estado,
                "abstencao": decisao.abstencao, "h_p": round(decisao.h_p, 4),
                "veredito": simulacao.veredito, "condenacoes": simulacao.condenacoes,
                "real_runner": reg["runner"], "real_tipo": reg["tipo"],
                "desfecho": desfecho, "desf_rotulo": reg.get("desf"),
            })
            for dll in reg.get("needs") or []:
                regra_total += 1
                dll_cobertas_nwin.add(dll)
                if dll in mapa_nwin:
                    regra_conhecida += 1
                else:
                    dll_desconhecidas_nwin[dll] = dll_desconhecidas_nwin.get(dll, 0) + 1
            historico.append({"runner": reg["runner"], "desfecho": desfecho,
                              "ambiente": "acervo", "ts": agora,
                              "assinatura": reg.get("assinatura")})

    com_previo = [d for d in linhas if d["previo"]]
    sem_previo = [d for d in linhas if not d["previo"]]
    absteve_previo = [d for d in com_previo if d["escolha"] is None]
    escolheu = [d for d in com_previo if d["escolha"] is not None]

    def tipo_de(nome: str | None) -> str:
        return str(nome).split(":")[0] if nome else ""

    acertou_tipo = [d for d in escolheu if tipo_de(d["escolha"]) == d["real_tipo"]]
    acertou_nome = [d for d in escolheu if d["escolha"] == d["real_runner"]]

    real_sucesso = [d for d in escolheu if d["desfecho"] == 2]
    acertou_com_sucesso = [d for d in acertou_tipo if d["desfecho"] == 2]
    real_falha = [d for d in escolheu if d["desfecho"] == 0]

    pos_contagem: dict[str, list] = {}
    for sha, regs in sorted(grupos.items()):
        contador = 0
        for d in [x for x in linhas if x["sha"] == sha]:
            contador += 1
            rotulo = "1a" if contador == 1 else ("2a" if contador == 2 else "3a+")
            pos_contagem.setdefault(rotulo, []).append(d)

    falhas_anticipadas = [d for d in linhas if d["veredito"] == "FAIL" and d["desfecho"] == 0]
    pass_com_sucesso = [d for d in linhas if d["veredito"] == "PASS" and d["desfecho"] == 2]
    pass_com_falha = [d for d in linhas if d["veredito"] == "PASS" and d["desfecho"] == 0]

    b_jogos: dict[str, dict[str, list]] = {}
    for r in corpus_b:
        if r["tipo"] in ("?", ""):
            continue
        info = b_jogos.setdefault(r["jogo"], {})
        info.setdefault(r["tipo"], []).append(r)

    resumo_b = {}
    for jogo, por_tipo in sorted(b_jogos.items()):
        resumo_b[jogo] = {tipo: {
            "execucoes": len(regs),
            "sucessos": sum(1 for r in regs if r["code"] == 0),
            "tempo_total_s": sum(r["dur"] or 0 for r in regs),
        } for tipo, regs in sorted(por_tipo.items())}

    saida = {
        "gerado_em": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "corpus": {"schema_a_execucoes": len(linhas), "programas": len(grupos),
                   "schema_b_execucoes": len(corpus_b), "jogos_b": len(resumo_b)},
        "julgamento": {
            "primeira_execucao_por_programa": len(sem_previo),
            "abstencoes_na_1a": sum(1 for d in sem_previo if d["escolha"] is None),
            "execucoes_com_memoria": len(com_previo),
            "abstencoes_com_memoria": len(absteve_previo),
            "motivos_abstencao_com_memoria": sorted(
                {d["abstencao"]["motivo"] for d in absteve_previo if d["abstencao"]}),
            "escolhas": len(escolheu),
            "acerto_tipo": len(acertou_tipo), "acerto_nome": len(acertou_nome),
            "acerto_tipo_quando_real_ok": f"{len(acertou_com_sucesso)}/{len(real_sucesso)}",
            "real_falha_com_escolha": len(real_falha),
        },
        "por_posicao_na_memoria": {
            rotulo: {
                "n": len(ds),
                "abstencoes": sum(1 for d in ds if d["escolha"] is None),
                "acertos_tipo": sum(1 for d in ds
                                    if d["escolha"] and tipo_de(d["escolha"]) == d["real_tipo"]),
            } for rotulo, ds in sorted(pos_contagem.items())
        },
        "simulacao_pre_voo": {
            "FAIL_antes_de_falha_real": len(falhas_anticipadas),
            "PASS_com_sucesso_real": len(pass_com_sucesso),
            "PASS_com_falha_real": len(pass_com_falha),
        },
        "regras": {
            "dlls_classificadas_pelo_nanomol": regra_total,
            "que_a_percepcao_nwin_conhece": regra_conhecida,
            "cobertura": round(regra_conhecida / regra_total, 3) if regra_total else 0.0,
            "dlls_unicas_no_corpus": len(dll_cobertas_nwin),
            "dlls_unicas_conhecidas": len(dll_cobertas_nwin & mapa_nwin),
            "dlls_fora_do_mapa_nwin": dict(sorted(dll_desconhecidas_nwin.items(),
                                                  key=lambda kv: -kv[1])),
        },
        "esquema_b_por_jogo": resumo_b,
        "decisoes": linhas,
    }
    destino = Path(sys.argv[3]) if len(sys.argv) > 3 else RAIZ.parent / "evidencias" / "benchmark-acervo.json"
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text(json.dumps(saida, ensure_ascii=False, indent=1), encoding="utf-8")

    j = saida["julgamento"]
    print(f"corpus: {len(linhas)} execuções (schema A) de {len(grupos)} programas "
          f"+ {len(corpus_b)} execuções (schema B) de {len(resumo_b)} jogos")
    print(f"1ª execução de cada programa: {j['primeira_execucao_por_programa']} "
          f"→ abstenção em {j['abstencoes_na_1a']}")
    print(f"com memória: {j['execucoes_com_memoria']} execuções → "
          f"{j['abstencoes_com_memoria']} abstenções "
          f"({j['motivos_abstencao_com_memoria']}), {j['escolhas']} escolhas")
    print(f"acerto por tipo de runner: {j['acerto_tipo']}/{j['escolhas']} "
          f"(por nome exato: {j['acerto_nome']}/{j['escolhas']})")
    print(f"quando a execução real foi sucesso: acertou {j['acerto_tipo_quando_real_ok']}")
    print(f"por posição: {saida['por_posicao_na_memoria']}")
    print(f"pré-voo: FAIL antes de falha real={len(falhas_anticipadas)}, "
          f"PASS com sucesso={len(pass_com_sucesso)}, PASS com falha={len(pass_com_falha)}")
    print(f"cobertura de regras: {saida['regras']['cobertura']} "
          f"({regra_conhecida}/{regra_total}); dlls fora do mapa NWin: "
          f"{list(saida['regras']['dlls_fora_do_mapa_nwin'])[:12]}")
    print(f"detalhes: {destino}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
