# Validação nativa Rust — estado e execução

## Estado verificado em 14/12/2026

O repositório NWin contém:
- `rust_core/Cargo.toml`, fontes Rust em `rust_core/src/` e contrato de testes em `rust_core/tests/abi_contract.rs`;
- `scripts/validar_rust_nativo.sh`;
- `tests/test_ponte_rust_native_compiled.py`;
- a ponte Python R4 comprimida em `laboratorio/snapshots/NanoMol-alpha28-R4/nanocore/ponte_rust.py.gz.b64`.

Portanto, a afirmação anterior de que o script e o contrato Rust estavam ausentes do repositório já não descreve a árvore atual. A ponte completa é restaurada no runner a partir do snapshot e conferida por SHA-256.

Nesta retomada, o ambiente de análise não possui `rustc` nem `cargo`. Os quatro testes Python que exigem a biblioteca release foram corretamente ignorados por ausência do artefato compilado. A integração nativa continua **não validada**; o fallback Python e os testes de stub não comprovam a ABI real.

## Workflows existentes e problema de acionamento

Existem dois workflows:
- `.github/workflows/nanomol-rust-native.yml`
- `.github/workflows/nanomol-rust-python-integration.yml`

Eles executam praticamente os mesmos passos e filtram `push` e `pull_request` para a branch `laboratorio/organizacao-inicial`. Isso não dispara automaticamente para PRs destinados a `main` nem para pushes em `main`. Ambos possuem `workflow_dispatch`, mas não foi localizada execução associada ao commit de integração do PR #3.

Próxima ação: consolidar os dois workflows em um único fluxo, ajustar os filtros para a linha principal e observar uma execução real antes de declarar a integração validada.

## Execução local

Com Rust já instalado e sem iniciar instalação automática:

```sh
sh scripts/validar_rust_nativo.sh
```

O script:
1. exige `rustc` e `cargo`;
2. executa `cargo test --offline`;
3. compila a biblioteca release;
4. verifica `rust_core/target/release/libnanocore_triade_rs.so`;
5. executa `tests.test_ponte_rust_native_compiled` via Python/`ctypes`.

## Revisão estática preliminar da ABI

A leitura atual de `rust_core/src/lib.rs` registra estes pontos para tratamento antes de ampliar a ABI:

- dimensões `n * d`, `k_ok * d` e `k_fl * d` sem `checked_mul`;
- funções SGD retornam `void` e silenciam entradas inválidas por retorno antecipado;
- `nanocore_born_eval` retorna `0.5` em entradas inválidas, indistinguível de resultado válido;
- ponteiros de saída não carregam comprimentos explícitos;
- não há função formal de versão/capacidades da ABI.

Esses pontos são achados de revisão estática, não bugs confirmados por execução. Antes de modificar as assinaturas, documentar o contrato atual, definir estratégia de compatibilidade e adicionar testes de fronteira.

## Critério de aceite

- CI executa em PR destinado a `main`.
- Todos os testes Rust passam.
- A biblioteca release é gerada e inspecionada.
- Os quatro testes Python via `ctypes` executam contra a biblioteca real, sem skip.
- A paridade numérica com o fallback Python respeita tolerâncias declaradas.
- Versões de toolchain, hash da ponte, logs e artefato são preservados.

Até esses critérios serem observados numa execução real, a ponte nativa permanece **não validada**.
