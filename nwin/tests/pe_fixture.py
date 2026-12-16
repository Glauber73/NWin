import struct


def pe_fixture(machine: int, dlls: list[str] | None = None, imports_rva: int = 0) -> bytes:
    pe32plus = machine in (0x8664, 0xAA64)
    size_opt = 240 if pe32plus else 224
    n_dirs = 16
    dados = bytearray(0x600)
    dados[0:2] = b"MZ"
    struct.pack_into("<I", dados, 0x3C, 0x80)
    struct.pack_into("<I", dados, 0x80, 0x00004550)
    struct.pack_into("<HHIIIHH", dados, 0x84, machine, 1, 0, 0, 0, size_opt, 0x0022)

    opt = 0x98
    struct.pack_into("<H", dados, opt, 0x20B if pe32plus else 0x10B)
    struct.pack_into("<B", dados, opt + 2, 14)
    struct.pack_into("<B", dados, opt + 3, 0)
    struct.pack_into("<I", dados, opt + 4, 0x200)
    struct.pack_into("<I", dados, opt + 16, 0x1000)
    if pe32plus:
        struct.pack_into("<Q", dados, opt + 24, 0x140000000)
        struct.pack_into("<H", dados, opt + 68, 2)
        num_dirs_off = opt + 108
        dirs_base = opt + 112
    else:
        struct.pack_into("<I", dados, opt + 28, 0x400000)
        struct.pack_into("<H", dados, opt + 64, 2)
        num_dirs_off = opt + 92
        dirs_base = opt + 96
    struct.pack_into("<I", dados, opt + 32, 0x1000)
    struct.pack_into("<I", dados, opt + 36, 0x200)
    struct.pack_into("<I", dados, opt + 52, 0x2000)
    struct.pack_into("<I", dados, opt + 56, 0x200)
    struct.pack_into("<I", dados, num_dirs_off, n_dirs)
    struct.pack_into("<II", dados, dirs_base + 8, imports_rva, 0x100)

    secao = opt + size_opt
    dados[secao:secao + 8] = b".text\x00\x00\x00"
    struct.pack_into("<IIII", dados, secao + 8, 0x400, 0x1000, 0x400, 0x200)
    struct.pack_into("<I", dados, secao + 36, 0x60000020)
    fim = secao + 40
    if len(dados) < fim:
        dados.extend(b"\x00" * (fim - len(dados)))
    while len(dados) < 0x200:
        dados.append(0)

    if dlls:
        struct.pack_into("<II", dados, dirs_base + 8, 0x1000, 0x100)
        base = 0x200
        off_desc = base
        rva_nome = 0x1000 + 0x100
        for i, dll in enumerate(dlls):
            rva = rva_nome + sum(len(d) + 1 for d in dlls[:i])
            struct.pack_into("<IIIII", dados, off_desc + i * 20, 0, 0, 0, rva, 0)
        struct.pack_into("<IIIII", dados, off_desc + len(dlls) * 20, 0, 0, 0, 0, 0)
        pos = base + 0x100
        for dll in dlls:
            nome = dll.encode("ascii") + b"\x00"
            dados[pos:pos + len(nome)] = nome
            pos += len(nome)
    return bytes(dados)
