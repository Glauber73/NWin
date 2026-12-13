# Validação nativa Rust — execução automatizada

A validação nativa não foi executada no ambiente de auditoria local porque ele não possui `cargo` nem `rustc`. Para não transformar essa limitação em um bloqueio manual, foi adicionada uma workflow de CI em `.github/workflows/rust-native.yml`.

## O que a workflow executa

1. Prepara toolchain Rust estável e Python 3.13 em runner Ubuntu.
2. Executa `cargo test --offline` no crate `rust_core`.
3. Compila a biblioteca compartilhada em modo release.
4. Confirma que `libnanocore_triade_rs.so` foi produzida.
5. Executa `tests.test_ponte_rust_native_compiled` contra a biblioteca Rust real via `ctypes`.

A workflow não modifica a máquina local do usuário e não instala nada no projeto. O runner é descartável. A validação só será considerada concluída quando uma execução real da workflow terminar com sucesso; a criação do arquivo não é evidência de aprovação.

## Revisão estática preliminar da ABI atual

Antes de ampliar a ABI, ficam registrados estes pontos para uma revisão específica:

- `nanocore_sgd_fit` e `nanocore_sgd_fit_ponderado` retornam `void`; entradas inválidas são sinalizadas por retorno antecipado, sem código de estado.
- Os comprimentos `n * d`, `k_ok * d` e `k_fl * d` são calculados sem `checked_mul`; em uma fronteira C-ABI isso deve ser corrigido antes de aceitar dimensões não confiáveis.
- `nanocore_born_eval` retorna `0.5` para entradas inválidas, o que é indistinguível de uma probabilidade válida neutra.
- Não há identificador/versão explícita de ABI nem função de capacidades/versionamento exportada pela biblioteca.
- Os ponteiros de saída de SGD não carregam comprimento; o chamador e o callee dependem de concordância perfeita sobre `d`.

Esses pontos não foram alterados nesta etapa. Uma mudança de ABI exige contrato versionado, códigos de erro explícitos, validação de dimensões e testes de compatibilidade Python/Rust. Primeiro queremos obter uma execução nativa reproduzível da ABI existente.

## Critério de aceite

- Todos os testes Rust do crate passam.
- A biblioteca release é gerada com o nome esperado.
- Os quatro testes Python contra a biblioteca compilada passam.
- Nenhum teste é ignorado por ausência da biblioteca.
