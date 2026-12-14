> **Atualização R5/R1 — 14/12/2026:** este resumo mais recente complementa os registros históricos abaixo. A candidata `0.6.0-alpha28 R5/R1` foi montada, extraída e testada: 181 testes selecionados executados, 180 aprovados, 1 ignorado, zero falhas e zero ResourceWarnings. O SHA-256 do pacote é `3aeb66e89212f7cee7aec7a512d3f9f7ab337a390ec180b9aaf942ebb2270ff0`. O relatório atualizado está em [ALPHA28_R5_R1.md](auditorias/NanoMol/ALPHA28_R5_R1.md). A suíte completa de 1.508 casos, o teste de GUI em computador de destino, Wine/Proton real e a integração do pulso orbital continuam pendentes. O texto histórico abaixo deve ser lido considerando essa atualização posterior.

# Estado atual do NanoMol

**Atualização:** 14/12/2026  
**Base preservada:** alpha28 + revisão de auditoria R4  
**Próxima etapa:** R5 — consolidação, integração comprovável e validação nativa  
**Situação:** desenvolvimento em andamento; não é uma release homologada.

Este documento separa resultados históricos da R4 dos testes executados novamente em 14/12/2026. Um teste aprovado em uma execução específica não comprova automaticamente integração completa nem segurança em todos os ambientes.

## 1. Base e proveniência

| Item | Identificação |
|---|---|
| Pacote original | `nanomol-v0.6.0-alpha28.zip` |
| SHA-256 do original | `6e7de9f8a90de5012e73174f1104200af21f140194dbec99a494a7efd48a6410` |
| Pacote completo R4 | `NanoMol_alpha28_auditoria_fundacao_R4.zip` |
| SHA-256 do pacote R4 | `c597966d709cc9de930ea9f823a2d2ee5b0dfd932e84a69a6fa7a379cd8f6c00` |
| Patch R4 | `98a8354fe6ca2d83cb796565bea7b3839bb7172cfa0430553e43ec3a02e3381b` |

O pacote R4 foi recuperado do acervo e seu SHA-256 foi conferido nesta retomada. A extração de validação foi feita com `unzip`, preservando os modos Unix registrados no arquivo. A extração por `zipfile.extractall` não preservou o bit executável no ambiente de teste e provocou um falso negativo em um teste de permissão; após extração que preserva os modos, o teste passou. O arquivo original permanece intocado.

R4 é revisão de auditoria/correção, não versão estável do produto. Não iniciar uma reescrita nem sobrescrever a alpha28 original.

## 2. Auditoria da situação real do código

A revisão direta dos fontes R4 mostrou que dois itens descritos como pendências em relatórios anteriores já possuem implementação no código:

### Sandbox

A política atual em `atomic_mol_core/sandbox_os.py` separa:
- inicialização do worker: `timeout_inicio_s = 5.0`;
- execução solicitada: `timeout_s = 2.0`;
- memória virtual: `512 MiB`;
- CPU: `10 s`;
- arquivos abertos: `64`;
- arquivo/core dump: limite zero por padrão.

O backend padrão é explicitamente **subprocesso com RLIMIT, sem isolamento do sistema operacional**. O campo `isolado_os` inicia como falso. O backend `linux_estrito` adiciona namespaces, chroot, tmpfs e seccomp, permanece experimental e deve falhar fechado. Portanto, o defeito histórico de orçamento de inicialização não deve continuar descrito como se os defaults antigos de 128 MiB/2 s ainda fossem o código atual. A pendência agora é validar portabilidade, limites e a fronteira de segurança em ambientes-alvo, com revisão independente do backend estrito.

### Validação eletrônica

`validar_configuracao()` já rejeita subníveis duplicados, orbitais magnéticos duplicados ou ausentes, estados quânticos repetidos, violações de Pauli/Hund e ocupações incompatíveis com o estado fundamental aproximado aceito pelo MVP. Há testes explícitos para esses casos. O trabalho restante é ampliar a revisão de domínio científico e documentar precisamente o escopo, não reimplementar uma correção que já está presente.

Essas constatações corrigem a descrição do estado do código; não apagam os limites dos relatórios históricos nem equivalem a uma homologação completa.

## 3. Testes executados nesta retomada

Ambiente local de análise: Linux x86_64, Python 3.13.5; Rust/Cargo não estão disponíveis localmente. CI: Ubuntu 24.04.5, Rust/Cargo 1.100.1 e Python 3.12.3.

| Grupo | Resultado observado | Interpretação |
|---|---:|---|
| Downloader, sandbox padrão, estrutura eletrônica, ponte e SQLite — pytest | **53 aprovados, 4 ignorados, 76 subtestes aprovados** | Os 4 skips são os testes que dependem da biblioteca Rust release compilada. |
| Transporte HTTP/SSE, runners portáteis e SQLite — unittest | **29 aprovados** | Inclui Unicode/lone surrogates, replay `Last-Event-ID`, coalescing, fallback Qt/HTTP e TAR sem `data_filter`. |
| Sandbox Linux estrito, capacidades/stub Rust, Rust nativo e estrutura eletrônica | **35 aprovados, 4 ignorados** | Os 4 ignorados exigem a biblioteca Rust nativa compilada. |
| SQLite/RAG/cristais com `ResourceWarning` tratado como erro | **13 aprovados** | Não reproduziu warning nesses módulos específicos; não elimina a dívida histórica global sem uma execução completa. |
| Indução, síntese, CLI e integração cognitiva selecionada | **20 testes aprovados antes da interrupção externa** | A execução foi interrompida pelo limite da ferramenta durante o teste seguinte; não é aprovação do módulo inteiro nem do fluxo cognitivo completo. |
| GUI/bateria de estresse UI | **4 aprovados** | Passaram depois de extrair o ZIP preservando permissões Unix. |
| Inventário da suíte completa | **201 módulos, 1.508 casos, zero erros de importação** | A suíte completa não foi concluída nesta retomada. Uma tentativa foi interrompida pelo limite externo de execução; não declarar 1.508 casos aprovados. |

**Validação nativa via GitHub Actions:** o workflow consolidado executou com sucesso no PR #4 (execução [49209316920](https://github.com/Glauber73/NWin/actions/runs/49209316920)). Foram aprovados 5 testes Rust do contrato ABI, compilada a biblioteca release, verificados os quatro símbolos exportados, conferido o SHA-256 da ponte restaurada e aprovados 4 testes Python/ctypes contra a biblioteca real. Isso valida o contrato atual nesse runner Linux; não resolve os riscos de desenho da ABI nem substitui validação em outras distribuições/arquiteturas.

**Revalidação do pacote candidato R5:** foi preparado o arquivo `NanoMol_alpha28_auditoria_fundacao_R5_candidate.zip`, SHA-256 `57765c70aea58bc92db44e11c81cfeaaf93b702b83ee5eff0cb2e6bd2e68b2b4`. Após extrair esse próprio ZIP, foram executados dois grupos independentes com `-W error::ResourceWarning`: 23 testes de radicais/RAG/bridge/conversa e 48 testes de transporte, runners, SQLite concorrente, indução, síntese, CLI e lacunas — **71 aprovados, zero falhas e zero ResourceWarnings**. O relatório e os hashes dos arquivos alterados estão dentro do pacote. É uma candidata R5, não uma release pública nem uma alpha29.

**Testes adicionais do Livro de Fatos:** 39 testes passaram em uma terceira execução com `-W error::ResourceWarning`, cobrindo identidade, fontes, refutação, relações, rollback, sinais e pulso. São testes do contrato isolado, não da integração com o runtime. Total desta retomada: **110 testes focados aprovados** em três grupos independentes, sem warnings de recurso. Consulte [análise do Livro de Fatos](auditorias/NanoMol/ALPHA28_R5_LIVRO_DE_FATOS.md).

Os resultados acima são execuções novas e limitadas aos grupos indicados. Não devem ser somados como se fossem uma única suíte sem sobreposição.

### Resultado histórico R4

A auditoria R4 registrou 1.479 aprovados, 29 skips e zero falhas/erros/timeouts em 1.508 casos distribuídos por 16 lotes. A bateria TAR/SSE/runners registrou 25/25. Esses números pertencem à execução histórica documentada em 13/12/2026, não à retomada atual.

## 4. Pendências reais

| Área | Situação atual | Próxima prova |
|---|---|---|
| Rust nativo / C-ABI | **Validado no CI para o contrato atual** | Preservar o teste em PR/main e ampliar os testes de fronteira antes de alterar a ABI. |
| Contrato C-ABI | **Revisão necessária** | Tratar overflow de dimensões, códigos de erro, versão/capacidades da ABI e comprimentos de saída antes de ampliar consumidores. |
| Workflows | **Consolidados; CI executado com sucesso** | Manter o gatilho em PR/main e monitorar futuras regressões. |
| SQLite | **Correção candidata aplicada e 71 testes limpos** | Expandir a cobertura e executar a suíte completa; confirmar o comportamento em mais ambientes. |
| Integração cognitiva | **Parcial; componentes ainda separados** | Demonstrar em cenário controlado o encadeamento indução → Tríade → Livro de Fatos → cristais → síntese/reparação, com proveniência e feedback. |
| Sandbox | **Implementação atualizada; homologação pendente** | Matriz de inicialização/execução, limites RLIMIT e revisão independente do backend estrito. |
| Desempenho global | **Sem baseline comparável** | Medir CPU, RAM, latência fria/aquecida, I/O e custo da ponte com carga fixa. |
| GUI e computador real | **Pendente** | Testar em ambiente gráfico e distribuição-alvo, sem inferir compatibilidade de execução a partir de testes headless. |

### Evidência de integração cognitiva

A inspeção estática encontrou caminhos parciais, mas não um circuito unificado: `nanocore/gui_bridge.py` coleta resultado real da execução, chama telemetria e, em uma ramificação de mutação `causal_universal`, registra sucesso/falha por `registrar_resultado_cristal()`. Essa função persiste regras em `cristais_universais.json`. Já `CristalizadorMolecular` mantém cristais em SQLite. São mecanismos distintos; não há evidência de que o registro JSON atual alimente automaticamente o cristalizador SQLite.

Também não foi encontrada instanciação de `LivroDeFatos()` no código de produção (`nanocore/` e `atomic_mol_core/`); as instanciações localizadas estão nos testes. O Livro é um modelo em memória: oferece snapshot/restore, mas não persistência durável. `Molecula` mantém o escalonador e o orbital compartilhado, porém recebe o Livro externamente por `pulsar_eventos(livro)`. Portanto, a ligação indução → Tríade → Livro → cristais → reparação ainda precisa ser implementada e testada como integração. Os 39 testes do Livro/Pulso aprovados nesta retomada comprovam seus contratos isolados, não a ligação ao runtime.

### Correção de ciclo de vida SQLite na candidata R5

A investigação com `tracemalloc` localizou um vazamento real em `nanocore/atomo_codigo.py`: a síntese criava `CristalizadorMolecular(":memory:")`), gravava um radical e descartava o banco junto com a conexão. O radical não era reutilizável e a conexão emitia `ResourceWarning`. A candidata R5 remove o banco efêmero e encaminha o cristalizador persistente do bridge apenas para intenções de programação. Também fecha o FTS5 criado automaticamente pelo Mini-Gemini, mantém índices do chamador sob responsabilidade do chamador e fecha o cache técnico RAG no encerramento. As fixtures de testes agora fecham seus próprios recursos.

O teste de síntese via bridge confirma que um radical aprovado é persistido no banco pertencente ao bridge. A correção ainda precisa da suíte completa e validação em outros ambientes antes de promoção.

### Observação sobre SQLite

`RAGMolecular` e `CristalizadorMolecular` oferecem `fechar()` e suporte a context manager; os proprietários principais também possuem caminhos explícitos de fechamento. Não adicionar destrutores como correção automática. Primeiro mapear quem cria cada conexão, quem é seu proprietário, quando encerra e quais testes deixam objetos vivos. A meta é fechar o ciclo de vida sem introduzir fechamento prematuro em objetos compartilhados.

## 5. Plano R5 — ordem de trabalho

1. **Evidência e rastreabilidade:** manter a alpha28/R4 imutável, reconciliar relatórios com o código e guardar resultados reproduzíveis.
2. **Rust nativo e ABI:** validar build/testes reais no CI; revisar contrato e só então alterar a ABI, com testes de compatibilidade.
3. **SQLite e recursos:** localizar a origem dos warnings e corrigir a propriedade/encerramento das conexões, com regressões.
4. **Integração cognitiva:** mapear contratos/eventos e testar o ciclo empírico de ponta a ponta, inclusive feedback positivo, negativo e parcial.
5. **Desempenho:** criar baseline por módulo e fluxo completo; comparar Python/Rust somente com equivalência funcional comprovada.
6. **Validação ambiental:** GUI, outra distribuição e computador de uso real somente depois dos gates automatizados.

O plano detalhado e os critérios de aceite estão em [Plano R5](planos/PLANO_R5_CONSOLIDACAO.md).

## 6. Regras de avanço

- A branch `main` permanece protegida por revisão; mudanças entram por PR.
- Alpha28/R4 e seus hashes são referência imutável.
- Mudanças pequenas, com teste de regressão e evidência associada.
- Classificar cada caso como `PASS`, `FAIL`, `SKIP`, `BLOCKED` ou `NOT RUN`.
- Um skip não é aprovação; timeout externo da ferramenta não é falha do produto.
- Nenhuma instalação, reparação ou alteração do sistema do usuário nas etapas de análise e testes automatizados.
- A etapa 4E permanece suspensa até os gates aplicáveis serem demonstrados.
- Não criar alpha29 nem declarar release estável antes da validação dos gates. R5 é uma revisão incremental de consolidação, não uma nova identidade de produto.

## Referências

- [Auditoria da fundação R4](auditorias/NanoMol/ALPHA28_R4.md)
- [Auditoria consolidada](auditorias/NanoMol/AUDITORIA_FUNDACAO_ALPHA28_2026-12-13.md)
- [Plano mestre de testes](auditorias/NanoMol/PLANO_MESTRE_TESTES_ALPHA28.md)
- [Validação nativa Rust/Python](auditorias/NanoMol/RUST_NATIVE_VALIDATION.md)
- [Correção SQLite e evidências R5](auditorias/NanoMol/ALPHA28_R5_SQLITE_CICLO_VIDA.md)
- [Análise do Livro de Fatos e integração](auditorias/NanoMol/ALPHA28_R5_LIVRO_DE_FATOS.md)
- [Manifesto SHA-256 R4](auditorias/NanoMol/NanoMol_alpha28_auditoria_fundacao_R4_SHA256SUMS.md)

Volte à [apresentação do NanoMol](../README.md).
