"""Capacidade `motor.ativa` — execução real de runners, nunca por padrão.

Só roda com a capacidade habilitada pelo usuário. O desfecho e a assinatura
de falha seguem o vocabulário canônico do acervo (ferramentas.assinaturas),
para que cada execução local alimente o caderno na mesma língua do replay.
"""
from __future__ import annotations

import os
import re
import shutil
import subprocess
import tempfile
import time
from dataclasses import dataclass, field

from ..ferramentas.assinaturas import ASSINATURAS, classificar_log
from ..ia.caderno import familia_de

CAUDA_LINHAS = 200
GRACE_S = 10.0
_PADRAO_DLL_FALTANTE = re.compile(
    r"import_dll Library (\S+?)|module[^\n]*?(\w+\.dll)[^\n]*not found|c0000135",
    re.IGNORECASE)


class ErroExecucao(RuntimeError):
    pass


@dataclass
class ResultadoExecucao:
    desfecho: int
    assinatura: str | None = None
    ressalvas: list[str] = field(default_factory=list)
    codigo_saida: int | None = None
    segundos: float = 0.0
    cauda: list[str] = field(default_factory=list)
    comando: list[str] = field(default_factory=list)
    tempo_esgotado: bool = False

    def to_dict(self) -> dict:
        return {
            "desfecho": self.desfecho,
            "assinatura": self.assinatura,
            "ressalvas": self.ressalvas,
            "codigo_saida": self.codigo_saida,
            "segundos": round(self.segundos, 2),
            "cauda_do_log": self.cauda,
            "comando": self.comando,
            "tempo_esgotado": self.tempo_esgotado,
        }


def resolver_comando(runner: str | None, alvo: str) -> list[str]:
    familia = familia_de(runner)
    if familia == "wine":
        binario = shutil.which("wine") or shutil.which("wine64")
        if not binario:
            raise ErroExecucao("wine não encontrado no PATH")
        return [binario, alvo]
    if familia == "proton":
        umu = shutil.which("umu-run")
        if umu:
            return [umu, alvo]
        proton = shutil.which("proton")
        if proton:
            return [proton, "run", alvo]
        raise ErroExecucao("runner proton não encontrado no PATH (umu-run ou proton)")
    raise ErroExecucao(f"família de runner não suportada: {familia!r}")


def _dll_faltante(cauda: list[str]) -> str | None:
    for linha in cauda:
        m = _PADRAO_DLL_FALTANTE.search(linha)
        if m:
            nome = m.group(1) or m.group(2)
            if nome:
                return nome.strip(",;")
    return None


def _assinatura_dominante(cauda: list[str]) -> str | None:
    contagem = classificar_log("\n".join(cauda))
    if not contagem:
        return None
    return max(contagem.items(), key=lambda kv: kv[1])[0]


def classificar_desfecho(codigo: int | None, cauda: list[str], segundos: float,
                         tempo_esgotado: bool = False) -> tuple[int, str | None, list[str]]:
    if tempo_esgotado:
        return 0, "tempo-esgotado", [f"processo excedeu o limite de {segundos:.0f}s"]
    if codigo is not None and codigo == 0:
        dominante = _assinatura_dominante(cauda)
        if dominante:
            return 1, dominante, [f"saiu com 0 mas o log registra {dominante}"]
        return 2, None, []
    assinatura = _assinatura_dominante(cauda)
    if assinatura == "c0000135":
        dll = _dll_faltante(cauda)
        if dll:
            assinatura = f"c0000135:{dll}"
    if assinatura is None and codigo is not None and codigo == 255:
        assinatura = "saida-255-limpa"
    ressalvas: list[str] = []
    if assinatura is None:
        ressalvas.append(f"código {codigo} sem assinatura reconhecida no log")
    elif assinatura not in ASSINATURAS and not assinatura.startswith("c0000135:"):
        ressalvas.append(f"assinatura {assinatura!r} fora do vocabulário canônico")
    return 0, assinatura, ressalvas


def rodar_comando(comando: list[str], env: dict[str, str] | None = None,
                  limite_s: float = 120.0) -> ResultadoExecucao:
    ambiente = dict(os.environ)
    if env:
        ambiente.update({k: v for k, v in env.items() if k and "=" not in k})
    inicio = time.monotonic()
    tempo_esgotado = False
    with tempfile.TemporaryDirectory(prefix="nwin-motor-") as tmp:
        saida_path = os.path.join(tmp, "saida.log")
        with open(saida_path, "wb") as bruto:
            proc = subprocess.Popen(comando, stdout=bruto, stderr=subprocess.STDOUT, env=ambiente)
            try:
                proc.wait(timeout=limite_s)
            except subprocess.TimeoutExpired:
                tempo_esgotado = True
                proc.terminate()
                try:
                    proc.wait(timeout=GRACE_S)
                except subprocess.TimeoutExpired:
                    proc.kill()
                    proc.wait(timeout=GRACE_S)
        with open(saida_path, "r", encoding="utf-8", errors="replace") as f:
            linhas = f.read().splitlines()
    segundos = time.monotonic() - inicio
    cauda = linhas[-CAUDA_LINHAS:]
    codigo = None if proc.returncode is None else proc.returncode
    desfecho, assinatura, ressalvas = classificar_desfecho(codigo, cauda, segundos, tempo_esgotado)
    return ResultadoExecucao(desfecho, assinatura, ressalvas, codigo, segundos,
                             cauda, comando, tempo_esgotado)


def rodar_plano(plano, limite_s: float = 120.0) -> ResultadoExecucao:
    if not plano.alvo:
        raise ErroExecucao("plano sem alvo: nada para executar")
    if plano.argv and plano.argv[0] == plano.runner and plano.runner:
        comando = resolver_comando(plano.runner, plano.alvo)
    else:
        comando = plano.argv
    if not comando:
        raise ErroExecucao("plano sem comando resolvível")
    return rodar_comando(comando, plano.env, limite_s)
