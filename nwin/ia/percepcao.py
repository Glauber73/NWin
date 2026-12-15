"""Percepção — traduz sinais da análise estática em necessidades com estado de evidência."""
from __future__ import annotations

from ..contratos import Necessidade
from ..ferramentas.pe_parser import AnalisePE

_MAPA_DLL: tuple[tuple[str, str, float], ...] = (
    ("d3d11.dll", "api.graphics.d3d11", 0.9),
    ("d3d9.dll", "api.graphics.d3d9", 0.9),
    ("d3d12.dll", "api.graphics.d3d12", 0.9),
    ("dxgi.dll", "api.graphics.dxgi", 0.85),
    ("opengl32.dll", "api.graphics.opengl", 0.85),
    ("xinput1_4.dll", "input.xinput", 0.85),
    ("xinput9_1_0.dll", "input.xinput", 0.85),
    ("steam_api64.dll", "platform.steam", 0.85),
    ("steam_api.dll", "platform.steam", 0.85),
    ("vcruntime140.dll", "runtime.msvc.2015-2022", 0.85),
    ("msvcp140.dll", "runtime.msvc.2015-2022", 0.85),
    ("msvcr90.dll", "runtime.msvc.2008", 0.85),
    ("msvcp90.dll", "runtime.msvc.2008", 0.85),
    ("mfc90u.dll", "runtime.mfc.2008", 0.85),
    ("d3dx9_43.dll", "runtime.d3dx9", 0.85),
    ("xaudio2_7.dll", "audio.xaudio2", 0.85),
    ("dsound.dll", "audio.directsound", 0.85),
    ("winhttp.dll", "net.winhttp", 0.8),
)


def necessidades_de_pe(analise: AnalisePE) -> list[Necessidade]:
    saida: list[Necessidade] = []
    for dll in analise.imports:
        nome = dll.lower()
        if nome.startswith("api-ms-"):
            saida.append(Necessidade("api.apiset", "DESCONHECIDO", [f"import: {dll}"], 0.3))
            continue
        for padrao, id_nec, conf in _MAPA_DLL:
            if nome == padrao:
                saida.append(Necessidade(id_nec, "OBSERVADO", [f"import: {dll}"], conf))
                break
    vistos: set[str] = set()
    unicos: list[Necessidade] = []
    for n in saida:
        if n.id not in vistos:
            vistos.add(n.id)
            unicos.append(n)
    return unicos
