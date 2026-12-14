# Validação nativa Rust — preparação e execução local

## Estado desta etapa

O pacote R4 contém o código Rust, a ponte Python, os testes nativos e o script de validação. O repositório NWin, porém, ainda funciona como biblioteca de auditorias e índices: o código-fonte completo da alpha28 não foi espelhado na branch. Uma primeira tentativa de CI confirmou essa diferença: o runner instalou Rust 1.100.1 e Python 3.13.18, mas não encontrou `scripts/validar_rust_nativo.sh` na raiz do repositório. **Nenhum teste Rust foi executado nessa tentativa.**

A workflow provisória foi removida para não deixar uma automação que falha por falta de código-fonte. A `main` não foi alterada.

## Como executar no pacote R4

Extraia `NanoMol_alpha28_auditoria_fundacao_R4.zip`, entre na pasta `nanomol_foundation` e execute:

```sh
cd nanomol_foundation
sh scripts/validar_rust_nativo.sh
```

O script:
1. exige `rustc` e `cargo` já disponíveis;
2. executa `cargo test --offline`;
3. compila a biblioteca release;
4. confirma a existência de `rust_core/target/release/libnanocore_triade_rs.so`;
5. executa os testes Python contra a biblioteca real via `ctypes`.

Não instala toolchain nem baixa dependências. O `Cargo.toml` atual não declara crates externos.

## O que a primeira execução de CI realmente comprovou

- Checkout do repositório: concluído.
- Instalação do toolchain Rust: concluída (rustc 1.100.1).
- Preparação Python: concluída (Python 3.13.18).
- Execução do script: bloqueada porque o código-fonte da alpha28 não está no NWin.
- Resultado Rust/Python: **não executado; inconclusivo**, não aprovado nem reprovado.

## Revisão estática preliminar da ABI atual

Antes de ampliar a ABI, ficam registrados estes pontos:

- `nanocore_sgd_fit` e `nanocore_sgd_fit_ponderado` retornam `void`; entradas inválidas são sinalizadas por retorno antecipado, sem código de estado.
- Os comprimentos `n * d`, `k_ok * d` e `k_fl * d` são calculados sem `checked_mul`; em uma fronteira C-ABI isso deve ser corrigido antes de aceitar dimensões não confiáveis.
- `nanocore_born_eval` retorna `0.5` para entradas inválidas, indistinguível de uma probabilidade válida neutra.
- Não há identificador/versão explícita de ABI nem função exportada de versionamento/capacidades.
- Os ponteiros de saída de SGD não carregam comprimento; chamador e callee dependem de concordância perfeita sobre `d`.

Esses pontos não foram alterados. Uma mudança de ABI exige contrato versionado, códigos de erro explícitos, validação de dimensões e testes de compatibilidade Python/Rust.

## Critério de aceite

- Todos os testes Rust do crate passam.
- A biblioteca release é gerada com o nome esperado.
- Os quatro testes Python contra a biblioteca compilada passam.
- Nenhum teste é ignorado por ausência da biblioteca.

Até esses critérios serem observados numa execução real, a ponte nativa permanece **não validada**.
