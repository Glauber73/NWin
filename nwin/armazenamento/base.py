"""ARMAZENAMENTO — raiz dos dados. Nada interpreta aqui; só guarda com atomicidade e imutabilidade."""
from __future__ import annotations

import json
import os
import time
from pathlib import Path


def _escrita_atomica(caminho: Path, texto: str) -> None:
    caminho.parent.mkdir(parents=True, exist_ok=True)
    tmp = caminho.with_suffix(caminho.suffix + f".tmp-{os.getpid()}-{time.time_ns()}")
    tmp.write_text(texto, encoding="utf-8")
    os.replace(tmp, caminho)


class Base:
    def __init__(self, raiz: str | os.PathLike) -> None:
        self.raiz = Path(raiz)
        for sub in ("base/programas", "relatorios", "aprendizado", "logs"):
            (self.raiz / sub).mkdir(parents=True, exist_ok=True)

    def _programa_path(self, sha256: str) -> Path:
        return self.raiz / "base" / "programas" / f"{sha256}.json"

    def salvar_programa(self, entrada: dict) -> Path:
        sha = entrada["programa"]["sha256"]
        _escrita_atomica(self._programa_path(sha), json.dumps(entrada, ensure_ascii=False, indent=2))
        return self._programa_path(sha)

    def carregar_programa(self, sha256: str) -> dict | None:
        p = self._programa_path(sha256)
        if not p.exists():
            return None
        return json.loads(p.read_text(encoding="utf-8"))

    def listar_programas(self) -> list[dict]:
        saida = []
        for p in sorted((self.raiz / "base" / "programas").glob("*.json")):
            d = json.loads(p.read_text(encoding="utf-8"))
            saida.append({"sha256": d["programa"]["sha256"], "sintese": bool(d.get("sintese")),
                          "execucoes": len(d.get("historico", []))})
        return saida

    def registrar_relatorio(self, relatorio: dict) -> Path:
        alvo = self.raiz / "relatorios" / f"{time.strftime('%Y%m%d-%H%M%S')}-{relatorio['programa']['sha256'][:8]}.json"
        n = 0
        while alvo.exists():
            n += 1
            alvo = alvo.with_name(f"{alvo.stem}-{n}.json")
        _escrita_atomica(alvo, json.dumps(relatorio, ensure_ascii=False, indent=2))
        return alvo

    def listar_relatorios(self) -> list[Path]:
        return sorted((self.raiz / "relatorios").glob("*.json"))
