"""Parser PE mínimo, somente leitura, zero dependência. Malformado nunca levanta: degrada para DESCONHECIDO."""
from __future__ import annotations

import dataclasses
import struct
from dataclasses import dataclass, field

MACHINES = {0x14C: "x86", 0x8664: "x86_64", 0xAA64: "arm64"}
SUBSYSTEMS = {1: "native", 2: "gui", 3: "console", 9: "wince_gui", 10: "efi", 12: "boot", 14: "posix"}
LIMITE_IMPORTS = 4096


@dataclass
class AnalisePE:
    valido: bool
    arquitetura: str = "DESCONHECIDO"
    subsistema: str = "DESCONHECIDO"
    imports: list[str] = field(default_factory=list)
    erros: list[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return dataclasses.asdict(self)


def _rva_para_off(secoes: list[tuple[int, int, int, int]], rva: int) -> int | None:
    for va, vsize, praw, rsize in secoes:
        if va <= rva < va + max(vsize, rsize):
            return praw + (rva - va)
    return None


def _cstring(data: bytes, off: int, limite: int = 256) -> str:
    if off is None or off < 0 or off >= len(data):
        return ""
    fim = data.find(b"\x00", off, off + limite)
    if fim < 0:
        return ""
    try:
        return data[off:fim].decode("ascii")
    except UnicodeDecodeError:
        return ""


def analisar_pe_bytes(data: bytes) -> AnalisePE:
    resultado = AnalisePE(valido=False)
    if len(data) < 0x40 or data[:2] != b"MZ":
        resultado.erros.append("cabecalho DOS ausente")
        return resultado
    e_lfanew = struct.unpack_from("<I", data, 0x3C)[0]
    if e_lfanew + 24 > len(data) or data[e_lfanew:e_lfanew + 4] != b"PE\x00\x00":
        resultado.erros.append("assinatura PE ausente")
        return resultado
    coff = e_lfanew + 4
    machine, n_secoes, _ts, _ptr, _nsym, size_opt, _chars = struct.unpack_from("<HHIIIHH", data, coff)
    resultado.arquitetura = MACHINES.get(machine, "DESCONHECIDO")
    if resultado.arquitetura == "DESCONHECIDO":
        resultado.erros.append(f"machine desconhecida: {machine:#x}")
    opt = coff + 20
    if opt + 2 > len(data):
        resultado.erros.append("optional header truncado")
        return resultado
    magic = struct.unpack_from("<H", data, opt)[0]
    if magic == 0x20B:
        num_dirs_off, base_dirs = opt + 108, opt + 112
    elif magic == 0x10B:
        num_dirs_off, base_dirs = opt + 92, opt + 96
    else:
        resultado.erros.append(f"magic opcional desconhecido: {magic:#x}")
        return resultado
    if opt + size_opt > len(data):
        resultado.erros.append("optional header menor que declarado")
        return resultado
    if num_dirs_off + 4 > len(data):
        resultado.erros.append("numero de diretorios ilegivel")
        return resultado
    num_dirs = struct.unpack_from("<I", data, num_dirs_off)[0]
    subsistema = struct.unpack_from("<H", data, opt + (68 if magic == 0x20B else 64))[0]
    resultado.subsistema = SUBSYSTEMS.get(subsistema, "DESCONHECIDO")
    resultado.valido = True

    fim_secoes = opt + size_opt
    secoes: list[tuple[int, int, int, int]] = []
    for i in range(min(n_secoes, 96)):
        s = fim_secoes + i * 40
        if s + 40 > len(data):
            break
        vsize, va, rsize, praw = struct.unpack_from("<IIII", data, s + 8)
        secoes.append((va, vsize, praw, rsize))

    if num_dirs < 2:
        return resultado
    dir_imp = base_dirs + 8
    rva_imp, _tam = struct.unpack_from("<II", data, dir_imp)
    if rva_imp == 0:
        return resultado
    off_imp = _rva_para_off(secoes, rva_imp)
    if off_imp is None:
        resultado.erros.append("diretorio de imports fora das secoes")
        return resultado
    try:
        for i in range(LIMITE_IMPORTS):
            d = off_imp + i * 20
            if d + 20 > len(data):
                break
            _oft, _ts, _fc, rva_nome, _ft = struct.unpack_from("<IIIII", data, d)
            if rva_nome == 0 and _oft == 0 and _ft == 0:
                break
            off_nome = _rva_para_off(secoes, rva_nome)
            nome = _cstring(data, off_nome)
            if nome:
                resultado.imports.append(nome)
    except struct.error:
        resultado.erros.append("tabela de imports malformada")
    return resultado


def analisar_pe(caminho: str) -> AnalisePE:
    with open(caminho, "rb") as f:
        return analisar_pe_bytes(f.read())
