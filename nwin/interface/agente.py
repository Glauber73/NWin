"""Agente — o intérprete único de comandos conversacionais.

Lei "uma fachada, um catálogo": qualquer superfície (CLI de terminal, aba Agente,
futura GUI ou LLM local) executa por aqui, com os mesmos serviços e a mesma auditoria.
"""
from __future__ import annotations

import json

from ..armazenamento.base import Base
from .. import capacidades
from ..nucleo.coordenacao import Ciclo

AJUDA = """comandos do agente:
  analisar <arquivo>                    análise estática (nunca executa o alvo)
  julgar <arquivo> [cand1,cand2]        sintetiza a base N1 com confiança H(P)
  motor on|off                          habilita/desabilita a execução real (opt-in)
  executar <arquivo> [limite_s]         analisa → julga → executa (exige motor on)
  ciclo <arquivo> <0|1|2> [runner]      fecha o ciclo: relatório + aprendizado
  estado <arquivo>                      estado do Dicionário para o programa
  ajuda                                 esta mensagem
exemplos:
  analisar ~/jogos/portal2.exe
  motor on
  executar ~/jogos/portal2.exe 300
  ciclo ~/jogos/portal2.exe 2 proton:latest
"""


class Agente:
    def __init__(self, raiz: str) -> None:
        self.ciclo = Ciclo(Base(raiz))

    def executar(self, texto: str) -> str:
        partes = texto.strip().split()
        if not partes:
            return AJUDA
        cmd, args = partes[0].lower(), partes[1:]
        try:
            return self._despachar(cmd, args)
        except (FileNotFoundError, KeyError, ValueError) as e:
            return f"erro: {e}"

    def _despachar(self, cmd: str, args: list[str]) -> str:
        if cmd in ("ajuda", "help", "?"):
            return AJUDA
        if cmd not in ("analisar", "julgar", "motor", "executar", "ciclo", "estado"):
            return f"comando desconhecido: {cmd}\n\n{AJUDA}"
        if cmd == "motor":
            if args and args[0] in ("on", "off"):
                capacidades.habilitar("motor.ativa", args[0] == "on")
                return f"motor.ativa = {capacidades.ativa('motor.ativa')}"
            return f"motor.ativa = {capacidades.ativa('motor.ativa')} (uso: motor on|off)"
        if cmd in ("analisar", "executar", "julgar", "ciclo", "estado") and not args:
            return f"erro: {cmd} exige um arquivo"
        caminho = args[0] if args else ""
        if cmd == "motor":
            if args and args[0] in ("on", "off"):
                capacidades.habilitar("motor.ativa", args[0] == "on")
                return f"motor.ativa = {capacidades.ativa('motor.ativa')}"
            return f"motor.ativa = {capacidades.ativa('motor.ativa')} (uso: motor on|off)"
        if cmd == "executar" and not capacidades.ativa("motor.ativa"):
            return "erro: execução real desabilitada; use 'motor on' para autorizar"
        if cmd == "analisar":
            d = self.ciclo.analisar(caminho)
            return json.dumps({"sha256": d["programa"]["sha256"][:12],
                               "necessidades": [n["id"] for n in d["necessidades"]],
                               "execution_performed": d["analise"]["execution_performed"]},
                              ensure_ascii=False, indent=2)
        if cmd == "executar":
            limite = float(args[1]) if len(args) > 1 else 120.0
            sha = self._sha(caminho)
            if self.ciclo.dicionario.carregar(sha).sintese is None:
                self.ciclo.sintetizar(sha)
            d = self.ciclo.executar(sha, alvo=caminho, limite_s=limite)
            return json.dumps(d, ensure_ascii=False, indent=2)
        if cmd == "julgar":
            candidatos = [c for c in args[1].split(",") if c] if len(args) > 1 else None
            d = self.ciclo.sintetizar(self._sha(caminho), candidatos)
            return json.dumps(d, ensure_ascii=False, indent=2)
        if cmd == "ciclo":
            desfecho = int(args[1]) if len(args) > 1 and args[1] in ("0", "1", "2") else None
            if desfecho is None:
                return "erro: ciclo <arquivo> <0|1|2> [runner]"
            runner = args[2] if len(args) > 2 else None
            d = self.ciclo.fechar_ciclo(self._sha(caminho), desfecho, runner_executado=runner)
            return json.dumps(d, ensure_ascii=False, indent=2)
        if cmd == "estado":
            return json.dumps(self.ciclo.estado(self._sha(caminho)), ensure_ascii=False, indent=2)
        return AJUDA

    def _sha(self, caminho: str) -> str:
        import hashlib
        with open(caminho, "rb") as f:
            return hashlib.sha256(f.read()).hexdigest()
