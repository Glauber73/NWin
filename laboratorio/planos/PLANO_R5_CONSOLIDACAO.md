# NanoMol R5 — plano de consolidação e validação

**Base:** alpha28 + R4  
**Tipo de entrega:** revisão incremental de desenvolvimento/auditoria; não é release estável nem uma nova reescrita.  
**Objetivo:** transformar a fundação já corrigida em uma base comprovável, integrada e mensurável.

## Princípios

- Preservar a alpha28 original, o pacote R4 e seus hashes.
- Não abrir uma nova série de módulos nem recomeçar a arquitetura.
- Fazer mudanças pequenas, rastreáveis e reversíveis.
- Não confundir teste unitário, integração real, execução nativa e homologação no computador de destino.
- Não contar skips, testes bloqueados ou execuções interrompidas como aprovações.
- Não instalar dependências nem alterar o sistema do usuário durante análise e testes automatizados.

## Frente A — correção e confiabilidade

### A1. Atualizar a verdade técnica
- Reconciliar relatórios históricos com o código R4 efetivamente distribuído.
- Manter separados: problema histórico, correção implementada, teste atual e homologação ainda pendente.
- Registrar ambiente, versão Python, toolchain, hashes, comandos e logs.

### A2. SQLite e ciclo de vida
- Inventariar cada criação de `RAGMolecular`, `CristalizadorMolecular` e `IndiceSolucoesFTS5`.
- Identificar proprietário, duração esperada, compartilhamento entre threads e caminho de fechamento.
- Reproduzir os ResourceWarnings históricos com a suíte completa ou com casos mínimos. **Concluído em casos mínimos:** `tracemalloc` localizou o cristalizador descartável na síntese AST e os índices SQLite criados sem fechamento.
- Remover o banco efêmero; encaminhar o cristalizador persistente do bridge para síntese; fechar índices FTS auto-criados e cache RAG no encerramento.
- Fechar os recursos próprios das fixtures, sem usar `__del__` como substituto de ownership explícito.
- **Candidata R5:** 23 + 48 testes aprovados com `-W error::ResourceWarning`, total de 71, zero warnings. A execução foi repetida após extrair o ZIP candidato.
- Ainda falta executar a suíte completa e ampliar a matriz de ambientes.

**Aceite parcial:** ownership explícito e 71 testes focados sem warnings. Aceite global depende da suíte completa e da validação adicional.

### A3. Sandbox
- Preservar a separação entre `timeout_inicio_s` e `timeout_s`.
- Medir inicialização fria e execução aquecida separadamente.
- Testar limites de memória, CPU, arquivos abertos, tamanho de payload e saída.
- Manter explícito que backend padrão é subprocesso + RLIMIT, sem isolamento do SO.
- Manter o backend Linux estrito opt-in e falha fechada; revisão independente antes de qualquer promessa de segurança forte.

**Aceite:** matriz de testes reproduzível em pelo menos dois ambientes Linux; nenhum fallback silencioso de estrito para padrão.

## Frente B — Rust nativo e contrato C-ABI

### B1. Build reproduzível
- Consolidar os workflows redundantes em um fluxo principal.
- Corrigir filtros para que pull requests destinados a `main` e pushes na linha principal sejam cobertos.
- Executar `cargo test --offline`, build release e testes Python via `ctypes` usando a biblioteca recém-compilada.
- Guardar versão de Rust/Cargo, artefato, logs e resultado.
- **Concluído no PR #4:** 5 testes Rust passaram; biblioteca release e quatro símbolos exportados verificados; hash da ponte R4 conferido; 4 testes ctypes passaram em Ubuntu 24.04.5, Rust/Cargo 1.100.1 e Python 3.12.3. [Log da execução](https://github.com/Glauber73/NWin/actions/runs/49209316920).

### B2. Revisão do contrato
A execução CI do contrato atual passou, mas a leitura estática de `rust_core/src/lib.rs` encontrou riscos que precisam ser resolvidos antes de ampliar o uso da ABI:

- cálculos de comprimento como `n * d`, `k_ok * d` e `k_fl * d` sem `checked_mul`;
- funções SGD com retorno `void`, que silenciam entradas inválidas por retorno antecipado;
- `nanocore_born_eval` retorna `0.5` para entradas inválidas, indistinguível de um resultado numérico neutro válido;
- ponteiros de saída dependem de o chamador e a biblioteca concordarem sobre `d`, sem comprimento explícito;
- falta um identificador formal de versão/capacidades da ABI.

Antes de mudar:
1. documentar as assinaturas e o contrato de propriedade/tamanho dos buffers;
2. definir códigos de estado e política de erro;
3. definir como a ABI anuncia versão e capacidades;
4. planejar compatibilidade com a ponte Python existente;
5. adicionar testes para dimensões inválidas, overflow, ponteiros nulos e resultados não finitos;
6. só então implementar e validar em CI.

**Aceite inicial cumprido no runner Ubuntu 24.04:** Cargo passou, biblioteca release foi produzida, os quatro testes nativos via `ctypes` executaram sem skip e as comparações implementadas passaram. A etapa seguinte é endurecer a ABI e ampliar casos de fronteira; a aprovação atual não cobre todas as entradas inválidas.

## Frente C — integração cognitiva

### C1. Estado encontrado na inspeção
A leitura estática encontrou dois caminhos de aprendizagem que ainda não formam um único circuito:

- `LivroDeFatos` é um modelo de domínio em memória, com snapshot/restore, sem repositório durável.
- `Molecula` possui escalonador de eventos e orbital compartilhado, mas recebe o Livro externamente; não há instanciação do Livro no runtime de produção.
- Os testes de fundamentos, pulso e rollback passaram (39 testes com warnings como erro), porém exercitam o contrato isolado.

- `nanocore/gui_bridge.py` coleta o resultado real de uma execução e, para mutações `causal_universal`, chama `registrar_resultado_cristal()`;
- `registrar_resultado_cristal()` grava regras no arquivo `cristais_universais.json`;
- `CristalizadorMolecular` guarda moléculas/cristais em SQLite;
- `LivroDeFatos` é definido e testado, e `PulsoOrbital` consome a interface do Livro, mas a busca estática não encontrou `LivroDeFatos()` instanciado no runtime de produção.

Não presumir que o registro JSON, o cristal SQLite e o Livro de Fatos já compartilham identidade, proveniência ou eventos. Essa ligação precisa ser projetada e demonstrada. Ver [análise R5 do Livro de Fatos](../auditorias/NanoMol/ALPHA28_R5_LIVRO_DE_FATOS.md).

### C2. Mapear o caminho alvo
Desenhar o fluxo de dados e eventos entre:
- indução empírica e resultados de execução;
- Tríade e geração/seleção de hipóteses;
- Livro de Fatos e proveniência das evidências;
- cristais e reutilização/refutação de soluções;
- sintetizador/reparador e validação pós-alteração.

Cada transição precisa dizer: entrada, saída, identificador de correlação, fonte, confiança/estado, efeito persistido e condição de falha.

### C3. Cenários controlados
Construir fixtures em diretórios temporários com:
- caso positivo: evidência suficiente e reparação validada;
- caso negativo: hipótese refutada e não cristalizada como solução;
- caso parcial: resultado inconclusivo, sem promover hipótese a fato;
- caso de falha: etapa intermediária falha e o ciclo preserva estado consistente;
- reinício: persistência recupera fatos/cristais e mantém a proveniência.

**Aceite:** pelo menos um teste ponta a ponta demonstra o encadeamento completo, e os cenários negativos impedem aprendizado indevido. Testes unitários dos componentes não substituem esse gate. O Livro/Pulso tem 39 testes isolados aprovados, mas ainda não possui persistência nem ligação no runtime principal.

### Pendência de integração confirmada
A inspeção não encontrou `LivroDeFatos()` instanciado no runtime de produção. O fluxo empírico do `gui_bridge` registra determinados resultados em `cristais_universais.json`, enquanto o `CristalizadorMolecular` usa SQLite. A integração deve começar por contratos/proveniência entre esses três componentes, não por mais testes isolados.

## Frente D — desempenho e eficiência

Só iniciar benchmarks comparativos depois de os caminhos funcionais estarem aprovados.

Medir:
- latência fria e aquecida;
- CPU e pico de memória;
- I/O e persistência;
- custo de serialização e passagem entre módulos;
- overhead Python/Rust;
- throughput sob carga fixa.

Usar os mesmos dados e ambiente em todas as comparações. Guardar mediana, dispersão, tamanho da amostra, versão e hash. Otimização só entra se preservar a equivalência funcional e reduzir custo medido.

**Aceite:** baseline reproduzível por módulo e pelo fluxo completo, com regressões e ganhos quantificados.

## Sequência e gates

| Gate | Condição para avançar |
|---|---|
| G0 — proveniência | R4 íntegra, hashes conferidos, cópia de trabalho separada. |
| G1 — correção | regressões de sandbox, estrutura eletrônica, TAR, SSE e SQLite com estados claros. |
| G2 — Rust | build nativo, testes Rust e ctypes contra biblioteca real, sem skips críticos. |
| G3 — integração | fluxo empírico → Tríade → Livro → cristais → reparação comprovado. |
| G4 — desempenho | baseline e comparações reproduzíveis, sem regressão funcional. |
| G5 — ambiente real | GUI, distribuição e runtimes testados no computador de destino com autorização e logs. |

Uma falha bloqueia o gate dependente. Não reduzir cobertura para produzir um resultado verde.

### B3. Avisos do compilador
O CI atual conclui com sucesso, mas registra avisos de código não utilizado em `rust_core/src/energia.rs` e no campo `ModeloLinear.w`. Na etapa de higiene, decidir se esses itens fazem parte de uma interface futura ou se são código morto; não silenciar warnings sem justificativa.

## Fora do escopo desta revisão

- Reescrever a alpha28.
- Promover automaticamente alpha28/R4 a release.
- Ativar o backend estrito como padrão.
- Alterar o sistema operacional do usuário.
- Declarar Rust nativo validado sem biblioteca compilada e testes reais.
- Declarar a integração cognitiva concluída com base apenas em testes unitários.

## Primeira execução de trabalho

1. Corrigir os documentos que ainda descrevem como pendentes implementações já presentes em R3/R4. **Concluído no PR #4.**
2. Consolidar o CI Rust e obter uma execução real em PR. **Concluído no PR #4: 5 testes Rust + 4 testes ctypes passaram.**
3. Rastrear a origem dos ResourceWarnings. **Causa localizada e correção preparada na candidata R5; 71 testes focados sem warnings.**
4. Especificar o contrato de eventos do ciclo cognitivo antes de alterar módulos. **Próxima frente de código.**
