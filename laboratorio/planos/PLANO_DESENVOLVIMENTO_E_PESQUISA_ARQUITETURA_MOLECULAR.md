# Plano de desenvolvimento e pesquisa — Arquitetura molecular do NanoMol

**Base:** NanoMol alpha28, preservada  
**Natureza:** plano de pesquisa e integração incremental  
**Branch:** `laboratorio/auditoria-molecular-pesquisa`  
**Regra:** não iniciar nova reescrita, não promover versão e não modificar a base sem etapa de aprovação.

## 1. Objetivo geral

Transformar os mecanismos atômicos, moleculares, estatísticos e simbólicos já existentes em uma arquitetura integrada, observável, refutável e eficiente, capaz de:

1. decompor problemas em unidades especializadas;
2. gerar hipóteses sem confundi-las com evidências;
3. compor informações por relações tipadas;
4. avaliar decisões em níveis atômico e molecular;
5. executar experimentos autorizados;
6. registrar resultados com proveniência;
7. aprender com resultados independentes;
8. preservar estabilidade e reduzir custo computacional.

O objetivo não é simular literalmente química quântica nem declarar inteligência geral. É desenvolver uma arquitetura computacional própria, inspirada em princípios de organização molecular e validada por experimentos de software.

## 2. Princípios inegociáveis

- **Preservação:** alpha28/R4 permanece referência imutável.
- **Incrementalidade:** adaptar e integrar antes de substituir.
- **Evidência:** hipótese, observação, previsão e resultado devem ser tipos distintos.
- **Independência:** o gerador não valida a própria hipótese; o desfecho não pode vazar para a previsão.
- **Rastreabilidade:** cada conclusão aponta para fatos, fontes, versões, átomos e ligações utilizados.
- **Refutabilidade:** toda conclusão relevante pode ser revisada por evidência contrária.
- **Reprodutibilidade:** experimentos têm dados, configuração, seed, versão e critérios registrados.
- **Segurança:** execução e mutações exigem sandbox e autorização conforme a política do projeto.
- **Eficiência:** qualquer expansão deve justificar custo em CPU, memória, I/O e latência.
- **Honestidade científica:** analogia química não será anunciada como cálculo físico.

## 3. Organização em frentes

### Frente A — Correção e integridade dos mecanismos existentes

**A1. Corrigir a semântica das métricas moleculares**
- Renomear ou documentar explicitamente métricas heurísticas que hoje parecem grandezas físicas.
- Isolar o BCP heurístico da decisão de estabilidade até que seja substituído ou calibrado.
- Evitar que uma contribuição negativa automática torne toda ligação artificialmente estabilizadora.
- Documentar que SCF atual é ponto fixo de propagação, e que CFSE/LCAO são heurísticas/regras.

**A2. Corrigir o caminho de avaliação**
- Separar treino, validação e teste.
- Bloquear o uso do desfecho como atributo preditivo.
- Exigir núcleo treinado nos caminhos que alegam previsão; caso contrário, retornar estado explícito de insuficiência.
- Corrigir e testar a referência do átomo clonado no fluxo molecular.
- Registrar a versão do modelo e o conjunto de treino usado em cada avaliação.

**A3. Integridade e ciclo de vida**
- Rever Livro de Fatos: persistência, transações, concorrência, snapshots e recuperação.
- Definir política de deduplicação e idempotência de eventos.
- Rever ciclo de vida do cristalizador SQLite e dos índices RAG.
- Garantir que refutação e rollback não apaguem proveniência.

**Critérios de saída A**
- testes de regressão cobrindo cada falha;
- ausência de vazamento do desfecho em avaliação;
- métricas heurísticas identificadas sem ambiguidade;
- Livro e cristalizador com ciclo de vida documentado;
- nenhuma regressão nos testes já existentes.

### Frente B — Unificação de contratos e integração molecular

**B1. Contratos canônicos**
Especificar e versionar contratos de:
- átomo;
- elétron informacional;
- orbital;
- ligação;
- molécula;
- evento;
- fato;
- partícula/conclusão.

Cada contrato define campos obrigatórios, semântica, invariantes, serialização, compatibilidade e erros.

**B2. Adaptadores, não reescrita**
Criar adaptadores entre:
- AtomicMolCore;
- `nanocore/atomo_molecular.py`;
- Consenso Partícula;
- Tríade DSL/Energia;
- Livro de Fatos;
- Cristalizador e RAG.

Preservar os modelos especializados. O adaptador traduz dados e capacidades, sem fingir equivalência entre conceitos diferentes.

**B3. Taxonomia de ligações**
Implementar progressivamente:
1. ligação dirigida de entrada/saída atual;
2. compartilhamento referenciado;
3. transferência de responsabilidade;
4. ligação coordenada/doador-receptor;
5. associação contextual fraca;
6. acoplamento distribuído;
7. ligação inibitória/contradição.

Cada tipo terá regras de validade, custo, ciclo de vida, proveniência e teste próprio.

**B4. Orbital compartilhado como espaço de trabalho**
- Definir como os átomos publicam e consomem fatos.
- Diferenciar referência compartilhada de cópia de payload.
- Indexar fatos por tipo, versão e proveniência.
- Integrar o escalonador de pulsos ao runtime real.
- Executar somente átomos afetados, com fallback controlado.

**Critérios de saída B**
- contratos versionados e testes de conformidade;
- adaptadores demonstrados em pelo menos dois caminhos reais;
- compartilhamento idempotente e auditável;
- pulso acionando efetivamente átomos em runtime;
- comparação de execução incremental contra execução global.

### Frente C — Ciclo cognitivo completo e aprendizagem empírica

**C1. Pipeline de referência**
Percepção → Decomposição → Louco → Born Z atômico → Ligações → Born Z molecular → anti-Louco → Partícula provisória → ação autorizada → observação → Livro de Fatos → aprendizagem/cristalização.

**C2. Separação de funções**
- Louco propõe; não comprova.
- Born Z avalia evidência independente; não inventa fonte.
- anti-Louco limita exploração e interrompe ciclos improdutivos.
- Partícula consolida uma hipótese com confiança, proveniência e condição de validade.
- Corpo executa ação autorizada e retorna resultado.
- Livro registra fatos e refutações.
- Aprendizagem atualiza modelos somente com observações adequadas.

**C3. Livro de Fatos e cristais**
- Criar evento canônico de resultado.
- Fazer a persistência do Livro ser transacional e recuperável.
- Definir quando um fato pode reforçar ou refutar um cristal.
- Unificar ou sincronizar, com migração auditável, os registros JSON e SQLite que representam conhecimento relacionado.
- Nunca tratar cristalização como prova definitiva.

**C4. Aprendizagem**
- Treino por programa/jogo com separação de grupos.
- Avaliação temporal: prever antes de observar o desfecho.
- Comparar modelo sem aprendizagem, modelo treinado e baseline de regras.
- Medir precisão, recall, F1 quando aplicável, calibração, falso positivo e cobertura.
- Registrar drift e regressão.

**Critérios de saída C**
- demonstração ponta a ponta em cenário controlado;
- evidência do resultado real ligada à previsão anterior;
- refutação alterando corretamente o estado do conhecimento;
- melhoria demonstrada em conjunto de teste não visto;
- reprodução do resultado com versão e dados registrados.

### Frente D — Desempenho, estabilidade e eficiência

**D1. Baseline antes da otimização**
Medir:
- CPU por processo e, quando viável, por módulo;
- RSS e pico de memória;
- crescimento de memória ao longo do tempo;
- latência fria e aquecida;
- tempo por átomo, ligação e ciclo molecular;
- custo de serialização e comunicação Python/Rust;
- I/O SQLite, bloqueios e duração de transações;
- número de eventos, fatos e reavaliações;
- custo de RAG e reconstrução de modelos.

**D2. Hipóteses de otimização**
- pulso incremental vs. recomputação global;
- cache de modelos vs. reconstrução;
- referências compartilhadas vs. cópias;
- lote de eventos vs. evento individual;
- índices e consultas SQLite;
- redução de serializações redundantes;
- orçamento adaptativo de Louco;
- paralelismo somente quando medição provar benefício.

**D3. Regra de eficiência**
Uma mudança só é aceita se:
- reduzir custo sem degradar qualidade; ou
- melhorar qualidade com custo adicional quantificado e justificável; ou
- resolver uma falha de estabilidade/compatibilidade com impacto documentado.

**Critérios de saída D**
- baseline reproduzível;
- comparação antes/depois;
- nenhuma regressão crítica de estabilidade;
- custo por decisão conhecido;
- orçamento de CPU/memória/latência estabelecido por cenário.

## 4. Plano de pesquisa científica

### Linha R1 — Teoria de grafos e sistemas multiagentes
Investigar grafos dirigidos, hipergrafos, grafos tipados, propagação de mensagens, detecção de ciclos e coordenação de unidades especializadas. Pergunta: quais topologias produzem melhor composição com menor custo?

### Linha R2 — Informação, incerteza e evidência
Investigar entropia de Shannon, calibração probabilística, teoria da evidência, independência de fontes, correlação e deduplicação. Pergunta: como evitar contar a mesma evidência várias vezes e como representar ignorância?

### Linha R3 — Química computacional como inspiração formal
Estudar:
- orbitais atômicos e moleculares;
- LCAO e combinações lineares;
- princípio de Pauli e ocupação;
- ligações covalentes, iônicas, coordenadas, metálicas e intermoleculares;
- estabilidade e energia;
- métodos SCF e limites de convergência;
- QTAIM e densidade eletrônica.

Aplicação: traduzir somente princípios matemáticos/organizacionais que tenham correspondência computacional explícita. Não declarar simulação física sem implementar o formalismo e validar resultados.

### Linha R4 — Aprendizagem empírica e causalidade
Investigar validação por grupos, previsão temporal, inferência causal, contrafactuais, feedback e drift. Pergunta: a experiência realmente melhora a decisão em casos futuros ou apenas memoriza resultados?

### Linha R5 — Eficiência e sistemas adaptativos
Investigar escalonamento orientado a eventos, processamento incremental, custo de comunicação, cache, complexidade e orçamento de exploração. Pergunta: a arquitetura consegue fazer mais com menos trabalho redundante?

## 5. Experimentos e desenho de avaliação

| ID | Experimento | Comparação | Métrica principal | Resultado esperado |
|---|---|---|---|---|
| E01 | Ligações tipadas | Grafo atual vs. grafo tipado | Erros de composição | Menos ligações semanticamente inválidas |
| E02 | Louco/Born separados | Avaliação com e sem independência | Falso positivo e calibração | Menor circularidade |
| E03 | Livro persistente | Memória vs. persistência transacional | Recuperação e consistência | Estado reproduzível após reinício |
| E04 | Pulso incremental | Reavaliação global vs. incremental | CPU/latência | Menor trabalho redundante |
| E05 | Cristais integrados | JSON isolado vs. fluxo unificado | Reutilização/refutação | Conhecimento coerente e rastreável |
| E06 | Treino sem vazamento | Split aleatório vs. por programa/jogo | Generalização | Métrica realista em casos não vistos |
| E07 | Composição molecular | Átomos isolados vs. molécula | Qualidade por custo | Evidência de ganho emergente |
| E08 | Orçamento Louco | Exploração fixa vs. adaptativa | Qualidade/tempo | Melhor eficiência |
| E09 | Recuperação RAG | BM25/SDR isolados vs. híbrido | Recall@k e latência | Recuperação melhor mensurada |
| E10 | Reprodutibilidade | Reexecução da mesma experiência | Divergência de resultado | Resultado reproduzível |

Todos os experimentos devem registrar: pergunta, hipótese, versão/commit, dados, seed, ambiente, configuração, passos, resultados brutos, interpretação, limitações e decisão.

## 6. Fases e marcos de desenvolvimento

### Fase 0 — Congelamento e mapa de evidências
- Preservar alpha28 e hashes.
- Catalogar caminhos reais de GUI e CLI.
- Identificar testes existentes por componente.
- Marcar cada integração como demonstrada, parcial, desconectada ou não verificada.

**Gate:** mapa revisado e nenhuma alteração de código.

### Fase 1 — Contratos e correções semânticas
- Especificar contratos canônicos.
- Corrigir vazamento do desfecho e referência do átomo clonado.
- Delimitar BCP/SCF/CFSE/LCAO.
- Definir evento canônico e idempotência.

**Gate:** testes unitários e de conformidade aprovados.

### Fase 2 — Adaptadores e ligações
- Implementar adaptadores pequenos.
- Conectar compartilhamento de fatos.
- Integrar pulso ao runtime em um fluxo piloto.
- Preservar os módulos especializados.

**Gate:** fluxo real com rastreabilidade de cada ligação.

### Fase 3 — Livro, cristais e ciclo de feedback
- Persistir Livro de Fatos.
- Ligar resultado real ao evento canônico.
- Unificar/sincronizar JSON e SQLite com migração auditável.
- Demonstrar refutação e recuperação após reinício.

**Gate:** teste ponta a ponta repetível.

### Fase 4 — Avaliação cognitiva
- Executar experimentos E01–E10.
- Comparar baseline e arquitetura integrada.
- Verificar generalização, calibração e custo.
- Medir capacidade emergente sem presumir sua existência.

**Gate:** ganho mensurável em pelo menos um critério primário sem regressão crítica.

### Fase 5 — Desempenho e validação real
- Otimizar somente gargalos medidos.
- Rodar suíte completa.
- Validar GUI, runtime, armazenamento e comportamento no computador de uso real.
- Documentar limites de plataforma.

**Gate:** estabilidade, reprodutibilidade, custo e compatibilidade demonstrados.

## 7. Matriz de decisão sobre componentes existentes

| Componente | Direção | Justificativa |
|---|---|---|
| AtomicMolCore | Aproveitar e adaptar | Estrutura mais rica de átomo/molécula |
| Livro de Fatos | Aproveitar e ampliar | Proveniência e refutação são centrais; falta persistência integrada |
| Pulso Orbital | Adaptar e integrar | Bom mecanismo incremental ainda sem uso produtivo demonstrado |
| Cristalizador SQLite | Aproveitar e integrar | Persistência de soluções já existe |
| RAG molecular | Aproveitar | Recuperação é capacidade distinta de aprendizagem |
| `atomo_molecular.py` | Adaptar | Pipeline tipado útil para contratos e barreiras |
| Consenso Partícula | Aproveitar como especialista | Interpretação lexical/domínio restrito |
| Átomo Central/Juiz | Aproveitar e testar | Separação gerador/avaliador é um princípio forte |
| Energia/Tríade DSL | Adaptar | Regras úteis; nomes físicos precisam de delimitação |
| Síntese/Autoevolução | Aproveitar com barreiras | Teste e promoção controlada são úteis |
| Diálogo/Mini-Gemini | Manter como interface/orquestração | Não devem ser confundidos com o núcleo cognitivo |

## 8. Gestão de risco

| Risco | Mitigação |
|---|---|
| Unificação virar reescrita | Adaptadores e contratos pequenos; preservar APIs existentes |
| Metáforas serem confundidas com ciência | Glossário formal e nomes explícitos para heurísticas |
| Aprendizagem circular | Separação treino/teste e bloqueio de vazamento |
| Fontes duplicadas inflarem confiança | IDs de fonte, deduplicação e independência explícita |
| Livro e cristais divergirem | Evento canônico, transação e reconciliação |
| Pulso perder eventos | Sequência, idempotência, replay e fallback |
| Mais módulos aumentarem custo | Baseline e orçamento por decisão |
| Resultado não reproduzível | Seeds, versões, hashes e dados controlados |
| Mutação causar dano | Sandbox, testes, aprovação e rollback |

## 9. Registro de progresso

Cada marco deve atualizar:
- estado: NOT STARTED / IN PROGRESS / BLOCKED / PASS / FAIL;
- commit/branch;
- arquivos envolvidos;
- testes executados;
- ambiente;
- evidências;
- riscos;
- decisão de avançar ou recuar.

Não usar “concluído” quando houve apenas inspeção estática. Não somar baterias de testes diferentes como se fossem uma suíte única.

## 10. Primeira sequência prática recomendada

1. Concluir mapa de chamadas de GUI/CLI e testes de cada componente.
2. Escrever os contratos canônicos em documento, sem alterar código.
3. Escolher um único fluxo piloto: hipótese de compatibilidade → avaliação independente → execução autorizada → resultado → Livro → cristal.
4. Fazer o fluxo funcionar com adaptadores, sem fundir as arquiteturas.
5. Medir custo e qualidade contra o caminho anterior.
6. Só então ampliar a taxonomia de ligações e o espaço de trabalho compartilhado.

**Decisão final:** a próxima etapa é uma fase de especificação e integração controlada, não uma nova versão do produto. A alpha28 continua como base preservada; o avanço depende de evidências de integração, aprendizagem e eficiência.
