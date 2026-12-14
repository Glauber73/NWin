#!/usr/bin/env sh
set -eu

ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
RUST_DIR="$ROOT/rust_core"

if ! command -v rustc >/dev/null 2>&1 || ! command -v cargo >/dev/null 2>&1; then
    echo "ERRO: rustc e cargo são necessários; nenhum download ou instalação será iniciado." >&2
    exit 2
fi

rustc --version
cargo --version

cargo test --offline --manifest-path "$RUST_DIR/Cargo.toml"
cargo build --offline --release --lib --manifest-path "$RUST_DIR/Cargo.toml"

if [ ! -f "$RUST_DIR/target/release/libnanocore_triade_rs.so" ]; then
    echo "ERRO: artefato C-ABI esperado não foi produzido." >&2
    exit 3
fi

cd "$ROOT"
PYTHONPATH="$ROOT${PYTHONPATH:+:$PYTHONPATH}" python3 -m unittest tests.test_ponte_rust_native_compiled -v
