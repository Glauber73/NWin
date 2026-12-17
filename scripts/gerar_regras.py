"""Gera nwin/ia/regras.py a partir dos relatórios ricos do acervo.

A tabela gerada é a evidência consolidada: cada DLL observada nos relatórios
reais com a regra, o provedor e a confiança que o acervo comprova.

Uso: python3 scripts/gerar_regras.py [caminho/Relatorios]
"""
from __future__ import annotations

import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
PADRAO = Path("/tmp/acervo/Relatorios")


def coletar(pasta: Path) -> dict[str, dict]:
    votos: dict[str, Counter] = defaultdict(Counter)
    for f in sorted(pasta.glob("*.json")):
        try:
            d = json.loads(f.read_text(encoding="utf-8", errors="replace"))
        except (json.JSONDecodeError, OSError):
            continue
        if "programa" not in d:
            continue
        for n in d.get("necessidades") or []:
            if isinstance(n, dict) and n.get("need"):
                votos[n["need"]][f"{n.get('rule') or 'sem-regra'}|{n.get('provider') or 'sem-provider'}"] += 1
    saida: dict[str, dict] = {}
    for need, contador in sorted(votos.items()):
        total = sum(contador.values())
        chave, v = contador.most_common(1)[0]
        regra, provider = chave.split("|", 1)
        saida[need] = {
            "regra": regra,
            "provider": provider,
            "ocorrencias": total,
            "confianca": round(v / total, 2),
        }
    return saida


def escrever(mapa: dict[str, dict], destino: Path) -> None:
    corpo = "\n".join(
        f'    "{need}": {json.dumps(info, ensure_ascii=False, sort_keys=True)},'
        for need, info in mapa.items()
    )
    destino.write_text(
        '"""Regras derivadas do acervo real (gerado por scripts/gerar_regras.py)."""\n'
        "from __future__ import annotations\n\n"
        f"REGRAS_DLL: dict[str, dict] = {{\n{corpo}\n}}\n",
        encoding="utf-8",
    )


def main() -> int:
    pasta = Path(sys.argv[1]) if len(sys.argv) > 1 else PADRAO
    mapa = coletar(pasta)
    if not mapa:
        print(f"nenhuma necessidade encontrada em {pasta}", file=sys.stderr)
        return 1
    destino = RAIZ / "nwin" / "ia" / "regras.py"
    escrever(mapa, destino)
    print(f"{len(mapa)} regras escritas em {destino}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
