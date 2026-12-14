# Estado atual do desenvolvimento — NanoCore / NanoMol alpha28

**Atualização documental:** 14/12/2026  
**Referência técnica:** alpha28 original + revisão incremental R4  
**Situação:** fundação em estabilização; etapa 4E suspensa.

Este documento resume o ponto de continuidade do laboratório. Os resultados abaixo são os registrados na auditoria R4 de 13/12/2026; não representam uma execução nova nesta atualização documental.

## 1. Base preservada

| Item | Identificação |
|---|---|
| Pacote original | `nanomol-v0.6.0-alpha28.zip` |
| SHA-256 do original | `6e7de9f8a90de5012e73174f1104200af21f140194dbec99a494a7efd48a6410` |
| Patch-base R3 | `2f59f9bd2cb24e36f3d0698502023f5ab652a40596ad6d211d97145b5ba592f6` |
| Patch R4 | `98a8354fe6ca2d83cb796565bea7b3839bb7172cfa0430553e43ec3a02e3381b` |
| Pacote completo R4 | `c597966d709cc9de930ea9f823a2d2ee5b0dfd932e84a69a6fa7a379cd8f6c00` |

R4 é uma revisão corretiva e de auditoria, não uma nova versão do produto. `VERSION` e `__version__` foram preservados. O pacote original e as revisões arquivadas não devem ser sobrescritos.

## 2. O que foi verificado

### Testes registrados

| Grupo | Resultado documentado |
|---|---:|
| Módulos com testes | 201 |
| Casos descobertos | 1.508 |
| Aprovados | **1.479** |
| Skips explícitos | 29 |
| Falhas / erros / timeouts | **0 / 0 / 0** |
| Lotes concluídos | 16/16 |
| Bateria TAR / SSE-HTTP / runners | **25/25** |

Os 29 skips têm motivos explícitos, incluindo ausência de PyQt5/ambiente gráfico, biblioteca Rust compilada e fixtures opcionais. Skip não significa aprovação.

### Correções consolidadas na R4

- Extração TAR com validação de caminho e fallback conservador.
- Limpeza de conteúdo parcial antes de tentar fallback após falha do TAR do sistema.
- Política equivalente de extração para runners portáteis.
- Revalidação SSE/HTTP, incluindo Unicode, `Last-Event-ID`, replay, ordenação e coalescing.
- Remoção de dois caminhos de limpeza silenciosa no executor, substituídos por avisos.
- Restauração e conferência dos modos Unix dos 365 arquivos da base original.

## 3. Pendências e limites conhecidos

| Área | Situação | Próxima prova necessária |
|---|---|---|
| Sandbox | **Pendente** | Medir separadamente inicialização e execução; validar memória/timeout em ambientes-alvo; manter honesta a distinção entre contenção por processo e isolamento de SO. |
| Validação eletrônica | **Pendente** | Rejeitar subníveis duplicados e orbitais magnéticos duplicados/ausentes; definir explicitamente o escopo de estados aceitos. |
| Rust nativo | **Não validado** | Compilar com toolchain reproduzível, executar `cargo test`, gerar biblioteca release e executar integração Python/`ctypes` contra ela. |
| Integração cognitiva | **Não concluída** | Testar fluxo ponta a ponta entre indução empírica, Tríade, Livro de Fatos, cristais, diagnóstico e reparação. |
| Desempenho global | **Sem baseline** | Registrar CPU, RAM, latência, I/O, serialização e custo entre módulos com carga e ambiente fixos. |
| GUI e ambiente real | **Parcial / pendente** | Testes Qt em ambiente gráfico e validação final no computador de uso real. |
| Higiene SQLite | **Dívida conhecida** | Investigar os ResourceWarnings registrados e testar ciclo de vida das conexões. |

### Observação sobre o sandbox

A auditoria anterior reproduziu falhas com a política padrão de 2 s e 128 MiB, inclusive em uma função trivial. Uma simulação temporária, em cópia isolada e com limites maiores, passou nos testes específicos, mas isso não define uma configuração universal nem constitui correção homologada. A política deve ser medida e validada antes de ser alterada no produto.

A R4 esclarece que subprocesso com limites de recursos não equivale a isolamento completo do sistema operacional. Não anunciar o backend padrão como sandbox forte para código hostil.

### Observação sobre o GitHub Actions

Os dois workflows Rust/Python existentes são muito semelhantes e atualmente filtram `push` e `pull_request` para a branch `laboratorio/organizacao-inicial`. Isso não cobre automaticamente a integração em `main`. Ainda é necessário consolidar a finalidade dos workflows, corrigir os gatilhos e verificar uma execução real associada ao commit correto. A existência de um arquivo YAML não comprova que a integração tenha passado.

## 4. Plano de desenvolvimento

### Frente A — Correção

1. Fechar o contrato do sandbox e separar orçamento de inicialização do orçamento da tarefa.
2. Revisar validação estrutural de configurações eletrônicas.
3. Manter TAR, SSE/HTTP, persistência e rastreabilidade cobertos por regressões.
4. Corrigir os gatilhos dos workflows e verificar execuções reais no GitHub Actions.

### Frente B — Ampliação

1. Mapear contratos e eventos entre os componentes.
2. Ligar a indução empírica ao ciclo de diagnóstico/reparação.
3. Definir o papel e a proveniência do Livro de Fatos e dos cristais.
4. Criar testes de integração com cenários controlados e recuperação após falhas.

### Frente C — Desempenho

1. Criar baseline por módulo e fluxo completo.
2. Medir tempo frio e aquecido separadamente.
3. Medir memória, CPU, I/O, serialização e custo da ponte Python/Rust.
4. Comparar otimizações mantendo equivalência funcional e precisão.

## 5. Três ambientes de validação

- **A — Análise assistida:** inspeção estática, contratos, hashes, revisão de testes e análise de resultados. Não presumir toolchains ou hardware ausentes.
- **B — GitHub Actions:** testes automatizados, compilação Rust, ABI, integração, regressão e benchmarks controlados.
- **C — Computador real:** distribuição Linux, drivers, GPU, GUI, runtimes, Wine/Proton e desempenho no hardware de destino.

A passagem de um ambiente para o outro depende dos gates anteriores. Não instalar dependências nem modificar o sistema do usuário durante as etapas A e B.

## 6. Regras de continuidade

- `main` permanece preservada.
- A alpha28 original/R4 é referência de comparação, não alvo de sobrescrita.
- Mudanças devem ser pequenas, rastreáveis e acompanhadas de testes.
- Registrar `PASS`, `FAIL`, `SKIP`, `BLOCKED` e `NOT RUN` separadamente.
- Nenhuma reparação ou mudança no sistema é aplicada sem autorização.
- A etapa 4E permanece suspensa até os bloqueios aplicáveis serem resolvidos e comprovados.

## Referências

- [Auditoria da fundação R4](auditorias/NanoMol/ALPHA28_R4.md)
- [Auditoria consolidada](auditorias/NanoMol/AUDITORIA_FUNDACAO_ALPHA28_2026-12-13.md)
- [Plano mestre de testes](auditorias/NanoMol/PLANO_MESTRE_TESTES_ALPHA28.md)
- [Manifesto SHA-256](auditorias/NanoMol/NanoMol_alpha28_auditoria_fundacao_R4_SHA256SUMS.md)
- [Validação da integração Rust/Python](../rust_core/INTEGRATION_VALIDATION.md)

Volte ao [índice do laboratório](README.md).
