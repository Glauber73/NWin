"""INTERFACE (CLI) — mesma fachada dos serviços; sem lógica de negócio própria."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys

from ..armazenamento.base import Base
from ..nucleo.coordenacao import Ciclo


def _raiz(padrao: str | None) -> str:
    return padrao or os.environ.get("PROJETO_HOME", os.path.expanduser("~/NWin"))


def _sha_de(caminho: str) -> str:
    with open(caminho, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="nwin")
    p.add_argument("--raiz", default=None, help="raiz do projeto ($PROJETO_HOME)")
    sub = p.add_subparsers(dest="cmd", required=False)
    a1 = sub.add_parser("analisar")
    a1.add_argument("arquivo")
    a2 = sub.add_parser("julgar")
    a2.add_argument("arquivo")
    a2.add_argument("--candidatos", default="")
    a3 = sub.add_parser("estado")
    a3.add_argument("arquivo")
    a4 = sub.add_parser("ciclo")
    a4.add_argument("arquivo")
    a4.add_argument("--desfecho", type=int, required=True, choices=(0, 1, 2))
    a4.add_argument("--erros", default="")
    a4.add_argument("--runner", default=None, help="runner realmente executado")
    args = p.parse_args(argv)

    if args.cmd is None:
        p.print_help()
        return 0

    ciclo = Ciclo(Base(_raiz(args.raiz)))
    if args.cmd == "analisar":
        saida = ciclo.analisar(args.arquivo)
    elif args.cmd == "julgar":
        saida = ciclo.sintetizar(_sha_de(args.arquivo),
                                 [c for c in args.candidatos.split(",") if c] or None)
    elif args.cmd == "estado":
        saida = ciclo.estado(_sha_de(args.arquivo))
    else:
        erros = [{"assinatura": s} for s in args.erros.split(",") if s]
        saida = ciclo.fechar_ciclo(_sha_de(args.arquivo), args.desfecho, erros,
                                   runner_executado=args.runner)
    print(json.dumps(saida, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
