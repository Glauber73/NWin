"""Vocabulário canônico de falhas e ruído — a língua que o dataset e os relatórios compartilham."""
from __future__ import annotations

import re

ASSINATURAS = frozenset({
    "vram-ocupada", "crash-precoce", "falha-repetida", "c0000409", "excecao-fatal",
    "dxvk-ausente", "stack-overflow", "zero-curto", "gamemode-sem-efeito", "d3d12-nativa",
    "proton-drive", "saida-255-limpa", "vk-surface-lost", "runner-sumiu", "exec-format-error",
    "c0000135", "tempo-esgotado",
})

NOISE_HINTS = tuple(re.compile(p, re.IGNORECASE) for p in (
    r"^err:winediag", r"^fixme:", r"fsync: up and running", r"esync: up and running",
    r"^err:ole:", r"^ALSA lib", r"^libGL error: MESA_LOADER", r"fontconfig.*(no such|failed)",
    r"^010c:err:hid", r"^Setting timer latency", r"^proton:",
))

_MAPA = (
    (re.compile(r"Exec format error", re.IGNORECASE), "exec-format-error"),
    (re.compile(r"c0000409|STATUS_STACK_BUFFER_OVERRUN", re.IGNORECASE), "c0000409"),
    (re.compile(r"c0000135|import_dll Library|module[^\n]*\.dll[^\n]*not found", re.IGNORECASE), "c0000135"),
    (re.compile(r"Unhandled page fault|STATUS_ACCESS_VIOLATION|c0000005", re.IGNORECASE), "excecao-fatal"),
    (re.compile(r"stack overflow|0xC00000FD", re.IGNORECASE), "stack-overflow"),
    (re.compile(r"out of (video )?memory|VK_ERROR_OUT_OF_DEVICE_MEMORY|VRAM", re.IGNORECASE), "vram-ocupada"),
    (re.compile(r"VK_ERROR_SURFACE_LOST_KHR|vkAcquireNextImageKHR.*lost", re.IGNORECASE), "vk-surface-lost"),
    (re.compile(r"d3d12|Direct3D 12", re.IGNORECASE), "d3d12-nativa"),
    (re.compile(r"dxvk.*not found|DXVK.*(ausente|missing)", re.IGNORECASE), "dxvk-ausente"),
    (re.compile(r"return code (255|-9)|exit code (255|-9)", re.IGNORECASE), "saida-255-limpa"),
)


def classificar_linha(linha: str) -> str | None:
    for ruido in NOISE_HINTS:
        if ruido.search(linha):
            return None
    for padrao, assinatura in _MAPA:
        if padrao.search(linha):
            return assinatura
    return None


def classificar_log(texto: str) -> dict[str, int]:
    contagem: dict[str, int] = {}
    for linha in texto.splitlines():
        sig = classificar_linha(linha)
        if sig:
            contagem[sig] = contagem.get(sig, 0) + 1
    return contagem
