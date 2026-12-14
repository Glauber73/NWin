# NanoMol alpha28 — Auditoria da fundação R4

**Data:** 13/12/2026  
**Base:** R3 aplicada sobre a base R2.  
**Classificação:** correção incremental e validação ampliada; não é release homologada.  
**Decisão:** preservar a alpha28 original, manter 4E suspensa e manter o backend Linux estrito experimental/opt-in.

## Objetivo e alterações

A R4 corrige os caminhos de extração TAR e revalida SSE/HTTP:
- nanocore/deps_downloader.py: mantém o caminho rápido do tar do sistema; o fallback Python usa tarfile.data_filter quando disponível e, em versões anteriores, aceita somente diretórios e arquivos regulares, validando contenção de caminhos e rejeitando links e tipos especiais.
- Limpa conteúdo parcial do diretório temporário se o tar do sistema falhar antes do fallback Python.
- nanocore/host.py: aplica a mesma política conservadora à instalação de runners portáteis e preserva permissões até 0o755.
- nanocore/execute.py: substitui dois except: pass silenciosos introduzidos na R1 por avisos RuntimeWarning durante a limpeza secundária, preservando a exceção principal.
- atomic_mol_core/sandbox_os.py: deixa explícito que subprocesso + RLIMIT é contenção por processo, não isolamento do sistema operacional. O contrato R3 já reportava isolado_os=False no backend padrão.
- SSE/HTTP revalidado com Unicode/lone surrogates, replay de Last-Event-ID, ordenação e coalescing.
- Criado scripts/validar_suite_alpha28_lotes.py: executa cada módulo em subprocesso independente, com timeout, logs preservados e retomada segura.

Os fixtures históricos foram alinhados aos contratos reais da R1: workspace de prefixos em camadas e user.reg válido, Proton em modo flat, chave efetiva prefix_key na GUI e medição de latência separando chamada fria de chamadas aquecidas. Os casos foram comparados com a alpha28 original/R1/R2 quando aplicável; não houve alteração de produto para mascarar expectativa antiga.

## Proveniência e integridade

- SHA-256 da alpha28 original: 6e7de9f8a90de5012e73174f1104200af21f140194dbec99a494a7efd48a6410.
- SHA-256 do patch R3 usado como base: 2f59f9bd2cb24e36f3d0698502023f5ab652a40596ad6d211d97145b5ba592f6.
- Patch R4 aplicado sem conflito sobre uma cópia limpa da R3.
- Os modos Unix de todos os 365 arquivos da alpha28 original foram comparados com a árvore final: zero divergências. A extração intermediária anterior havia perdido bits executáveis; a R4 os restaura conforme a base.
- Nenhum arquivo original ou pacote arquivado R1/R2/R3 foi alterado. VERSION e __version__ não mudaram.

## Resultado da suíte

Ambiente: Linux x86_64, Python 3.13.5. A suíte descobriu 201 módulos e 1.508 casos, executados em 16 lotes de relatório, com cada módulo em subprocesso independente:

| Métrica | Resultado |
|---|---:|
| Casos executados | 1.508 |
| Aprovados | **1.479** |
| Ignorados explicitamente | **29** |
| Falhas / erros / timeouts | **0 / 0 / 0** |
| Erros de importação | **0** |
| Lotes concluídos | **16/16** |

Dos 29 skips: 21 dependem de PyQt5/ambiente gráfico ausente; 1 depende de PDFs de referência; 1 de gerador de ícone não incluído no pacote de release; 1 de fixture de 32 bits; 1 de _born_cabi.so; e 4 da biblioteca Rust release compilada, ausente no ambiente. Os quatro testes Rust foram ignorados, não aprovados.

A bateria específica final TAR/SSE/runners passou **25/25** (11 downloader, 9 SSE/HTTP e 5 runners). compileall passou em nanocore, atomic_mol_core, tests, tools e scripts. Os logs e o inventário completo estão em evidencias/suite-alpha28-lotes/.

## Avisos e limites

Os logs registram 146 ocorrências textuais de ResourceWarning por conexões SQLite não fechadas (não necessariamente 146 conexões distintas). Não causaram falhas, mas permanecem como dívida de higiene.

Continuam sem validação:
1. Rust nativo/paridade Rust-Python: sem cargo, rustc ou .so release.
2. 21 testes Qt: ignorados por falta de PyQt5/recursos gráficos.
3. Revisão independente do backend Linux estrito; seccomp continua denylist com permissão padrão e o teste foi somente neste Linux x86_64.
4. Homologação de runtime real Wine/Proton/jogos e teste em outra distribuição.
5. Benchmark global de CPU, RAM, I/O e latência.
6. Ciclo cognitivo integrado de ponta a ponta entre indução, Tríade, Livro de Fatos, cristais e reparação.

## Parecer

A R4 fecha as correções TAR/SSE/runners, remove limpeza silenciosa introduzida na R1 e alinha os testes de regressão aos contratos reais. A suíte Python completa descoberta terminou com **1.479 aprovados, 29 skips explícitos e zero falhas, erros ou timeouts**. Isso é evidência forte de consistência automatizada, mas não homologação integral do produto. Rust nativo, GUI com dependências gráficas, revisão independente do sandbox, runtime real, higiene SQLite e integração cognitiva permanecem pendentes. **A etapa 4E continua suspensa.**

## Artefatos

O pacote completo e o patch incremental estão registrados no manifesto SHA-256 R4 e são distribuídos como anexos desta entrega. O pacote contém código, testes, executor por módulos e logs completos.
