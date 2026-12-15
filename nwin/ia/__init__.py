"""IA (Tríade) — percepção, memória, julgamento e decisão."""
from .percepcao import necessidades_de_pe
from .caderno import registrar, resumo_por_runner, peso
from .julgador import julgar, Decisao
from .dsl import sintetizar_n1

__all__ = ["necessidades_de_pe", "registrar", "resumo_por_runner", "peso", "julgar", "Decisao", "sintetizar_n1"]
