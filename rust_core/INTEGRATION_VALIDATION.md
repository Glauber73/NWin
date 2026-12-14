# Integração Rust/Python — alpha28 R4

O workflow `.github/workflows/nanomol-rust-native.yml` valida em Linux:

1. `cargo test --offline` para o crate e o contrato ABI.
2. `cargo build --offline --release --lib` para gerar a biblioteca C-ABI.
3. A restauração da implementação original `nanocore/ponte_rust.py` a partir do snapshot comprimido.
4. A conferência SHA-256 da ponte restaurada contra o arquivo R4 original.
5. Os testes de integração `tests/test_ponte_rust_native_compiled.py`, que carregam a biblioteca real via `ctypes` e comparam operações com o fallback Python.

O arquivo-fonte original está preservado em
`laboratorio/snapshots/NanoMol-alpha28-R4/nanocore/ponte_rust.py.gz.b64`.
A restauração ocorre apenas no ambiente temporário do runner; o código da R4 não é reescrito.

Este teste confirma a integração em runner Linux, mas não substitui validações no computador-alvo, em especial ambiente Python/distribuição, arquitetura, drivers, GPU, Wine/Proton ou GUI.
