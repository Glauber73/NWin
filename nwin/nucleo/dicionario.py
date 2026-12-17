"""Dicionário de Necessidades — o produto permanente."""
from __future__ import annotations

import hashlib
import time

from ..armazenamento.base import Base
from ..contratos import EntradaDicionario, EntradaHistorico, ProgramaInfo, RelatorioV1
from ..ferramentas import pe_parser
from ..ia.percepcao import necessidades_de_pe


class Dicionario:
    def __init__(self, base: Base) -> None:
        self.base = base

    def analisar(self, caminho: str) -> EntradaDicionario:
        with open(caminho, "rb") as f:
            dados = f.read()
        sha = hashlib.sha256(dados).hexdigest()
        analise = pe_parser.analisar_pe_bytes(dados)
        info = ProgramaInfo(sha, "pe", analise.arquitetura, "windows")
        entrada = EntradaDicionario(
            programa=info,
            necessidades=necessidades_de_pe(analise),
            analise={"execution_performed": False, "pe": analise.to_dict()},
        )
        self.base.salvar_programa(entrada.to_dict())
        return entrada

    def carregar(self, sha256: str) -> EntradaDicionario:
        d = self.base.carregar_programa(sha256)
        if d is None:
            raise KeyError(f"programa nao catalogado: {sha256[:12]}")
        return EntradaDicionario.from_dict(d)

    def salvar(self, entrada: EntradaDicionario) -> None:
        self.base.salvar_programa(entrada.to_dict())

    def aplicar_relatorio(self, entrada: EntradaDicionario, relatorio: RelatorioV1,
                          relatorio_path: str, agora_ts: float,
                          runner_executado: str | None = None) -> dict:
        sintese_aplicada = relatorio.sintese_aplicada
        runner = runner_executado or (sintese_aplicada.get("runner") or {}).get("escolha")
        assinatura = next((e.get("assinatura") for e in relatorio.erros_detectados
                           if isinstance(e, dict) and e.get("assinatura")), None)
        hist = EntradaHistorico(
            data=time.strftime("%Y-%m-%dT%H:%M:%S", time.gmtime(agora_ts)),
            desfecho=relatorio.desfecho,
            ambiente=relatorio.fases.get("execucao", {}).get("sandbox", "laboratorio"),
            evidencia=relatorio_path,
            runner=runner,
            ts=agora_ts,
            assinatura=assinatura,
        )
        antes = len(entrada.historico)
        entrada.historico.append(hist)

        confirmadas: list[str] = []
        if relatorio.desfecho == 2:
            for a in sintese_aplicada.get("atomos", []):
                alvo = a.get("alvo")
                if alvo:
                    for n in entrada.necessidades:
                        if n.id == alvo:
                            n.estado = "CONFIRMADO_EM_TESTE"
                            n.confianca = max(n.confianca, 0.95)
                    confirmadas.append(alvo)

        diff = {"historico_adicionado": len(entrada.historico) - antes,
                "necessidades_confirmadas": confirmadas,
                "sintese_alterada": bool(confirmadas)}
        self.base.salvar_programa(entrada.to_dict())
        return diff
