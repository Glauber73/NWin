# Auditoria arquitetural e fundamentos da inteligência molecular — NanoMol alpha28

**Tipo:** relatório técnico-histórico e de pesquisa  
**Base examinada:** `nanomol-v0.6.0-alpha28.zip`  
**SHA-256 da base:** `6e7de9f8a90de5012e73174f1104200af21f140194dbec99a494a7efd48a6410`  
**Escopo:** arquitetura atômica/molecular, raciocínio, aprendizagem, persistência, relações entre módulos e correspondências com química e física  
**Status:** auditoria estática e síntese de pesquisas; não é homologação nem declaração de inteligência geral  
**Branch de documentação:** `laboratorio/auditoria-molecular-pesquisa`

---

## 1. Resumo executivo

A alpha28 contém mecanismos computacionais reais de análise, classificação, aprendizagem estatística limitada, recuperação de conhecimento, composição simbólica, geração de hipóteses, avaliação de evidências, síntese e reparação experimental. Portanto, não é correto descrevê-la como uma simples interface que chama um modelo de linguagem.

Também não é correto afirmar que já exista uma inteligência molecular unificada, autônoma e geral. O código contém **quatro linhas parcialmente sobrepostas de modelagem molecular/simbólica**, além de componentes cognitivos especializados. Elas compartilham conceitos — átomos, elétrons, orbitais, ligações, energia, entropia, evidência e partículas — mas ainda não operam sob um contrato único nem formam, de ponta a ponta, um ciclo integrado de experiência, decisão, ação e aprendizagem.

A conclusão central é:

> A alpha28 possui os elementos de uma arquitetura cognitiva experimental e especializada, mas sua composição ainda é fragmentada. O próximo avanço deve integrar e medir os mecanismos existentes, não iniciar outra reescrita.

A auditoria identifica três prioridades:

1. **Unificação sem apagar especializações:** definir contratos canônicos de átomo, elétron, orbital, ligação, molécula e evento; criar adaptadores para os sistemas existentes.
2. **Integração verificável:** conectar geração de hipóteses, avaliação independente, Livro de Fatos, execução controlada, feedback e cristalização persistente.
3. **Validação científica e computacional:** separar explicitamente metáforas inspiradas na química de cálculos físicos reais, e medir desempenho, estabilidade e qualidade das decisões.

## 2. Escopo, método e limites

A análise foi construída a partir da inspeção dos módulos da alpha28 e da comparação conceitual com fundamentos de química e física. Foram considerados, entre outros:

- `atomic_mol_core/atomo.py`
- `atomic_mol_core/molecula.py`
- `atomic_mol_core/pulso_orbital.py`
- `atomic_mol_core/livro.py`
- `atomic_mol_core/cristal.py`
- `atomic_mol_core/rag_molecular.py`
- `atomic_mol_core/compreensao.py`
- `atomic_mol_core/dialogo.py`
- `atomic_mol_core/sintese.py`
- `atomic_mol_core/autoevolucao.py`
- `atomic_mol_core/decodificador_universal.py`
- `nanocore/atomo_molecular.py`
- `nanocore/consenso_particula.py`
- `nanocore/atomo_central.py`
- `nanocore/juiz_remedio.py`
- `nanocore/energia.py`
- `nanocore/triade_dsl.py`
- `nanocore/ponte_molecular.py`
- caminhos selecionados de GUI e CLI.

**Natureza da evidência:** este documento registra conclusões de inspeção estática e informações de testes já documentadas no histórico do projeto. Não afirma que a suíte completa foi executada nesta auditoria, nem que todos os caminhos foram validados em computador real. Uma chamada encontrada no código demonstra conexão estrutural, não necessariamente eficácia em produção. A ausência de uma chamada localizada na busca realizada é um indício de desconexão, não uma prova matemática de inexistência em qualquer caminho dinâmico.

## 3. Filosofia computacional e vocabulário do projeto

O modelo conceitual do projeto organiza a inteligência em três pilares:

- **Cérebro:** processamento, análise, decomposição e composição.
- **Corpo:** interação com ambiente, ferramentas, execução e observação.
- **Consciência:** avaliação do estado, limites, evidências, incerteza e consistência.

Os átomos são unidades funcionais especializadas. Os elétrons representam informações ou evidências que circulam entre essas unidades. Orbitais representam espaços tipados de entrada, saída ou compartilhamento. Ligações representam relações e formas de interação. Moléculas representam composições de unidades capazes de produzir um resultado conjunto.

O modelo Louco representa exploração e geração de possibilidades; Born Z avalia a sustentação das possibilidades; anti-Louco deve conter exploração sem evidência suficiente; Partícula representa a consolidação provisória de uma conclusão.

Esses termos devem ser tratados como **vocabulário de engenharia inspirado em fenômenos naturais**, não como afirmações de que o programa reproduz literalmente átomos, elétrons ou estados quânticos físicos.

Uma regra conceitual importante: uma partícula consolidada não é verdade absoluta. É uma conclusão provisória, acompanhada de evidências, proveniência, confiança, condições de validade e possibilidade de refutação.

## 4. Inventário das arquiteturas encontradas

### 4.1 AtomicMolCore — estrutura atômica e molecular mais elaborada

#### Átomo e nuvem eletrônica

Em `atomic_mol_core/atomo.py`, o átomo contém estado interno, orbitais tipados e uma nuvem local de elétrons. O elétron possui campos como orbital, valor, energia, polaridade, origem, identificador de fato e proveniência.

A nuvem local implementa:
- armazenamento e deduplicação de elétrons;
- capacidade por orbital;
- verificação de incompatibilidade;
- massa/densidade de evidências positivas e negativas;
- dureza e eletronegatividade informacionais;
- entropia de Shannon;
- população e serialização;
- decaimento de ativação local.

Os estados do átomo incluem pronto, inerte por ignorância, conflito, barreira violada e refutado.

**Limites semânticos importantes:**
- polaridade positiva/negativa representa apoio ou oposição de evidência; não é spin físico;
- capacidade padrão de dois elétrons é uma restrição de software inspirada no princípio de Pauli, não uma implementação completa desse princípio;
- `carga_nuclear` conta orbitais de entrada obrigatórios, não prótons nem número atômico;
- população total soma massa/energia de evidência positiva, não número físico de elétrons;
- dureza e eletronegatividade são métricas internas de evidência, não valores DFT, Pauling ou Mulliken;
- entropia de Shannon descreve distribuição informacional, não a entropia de um estado eletrônico físico.

O decaimento local reduz ativação/atenção, mas não deve apagar a fonte histórica do fato no Livro de Fatos.

#### Molécula, ligações e execução

Em `atomic_mol_core/molecula.py`, a molécula mantém átomos, ligações dirigidas, orbital compartilhado, escalonador, snapshots/rollback, execução topológica, detecção de ciclos, SCF, anéis, dureza e CFSE.

A ligação atual conecta a saída de um orbital de um átomo à entrada de outro. Há validação de existência, direção, tipos Python e compatibilidade semântica.

A execução propaga valores pelas ligações em ordem topológica. Ciclos são tratados por uma rotina iterativa de ponto fixo denominada SCF.

**Limites identificados:**
- não há representação rica de ordem de ligação simples/dupla/tripla, distância, orientação, spin, geometria ou sobreposição orbital;
- não há taxonomia operacional completa de ligações covalentes, iônicas, metálicas, coordenadas e intermoleculares;
- a rotina SCF é propagação iterativa de saídas, não Hartree–Fock ou DFT;
- não foram identificados matriz de Fock, matriz densidade, matriz de sobreposição, Hamiltoniano ou integrais eletrônicas;
- CFSE é uma heurística baseada em dureza e valores de ligação, não cálculo físico de energia de estabilização de campo cristalino.

#### Problema crítico no BCP e na energia

A função `_avaliar_bcp()` constrói `rho`, `g`, `v` e `h` por fórmulas heurísticas. Na forma examinada, `h = -(0.35*rho + 0.15)`. Como `rho` é positiva, o resultado é sempre negativo.

Consequentemente, toda ligação válida recebe contribuição estabilizadora por construção. Isso não pode ser interpretado como resultado QTAIM real nem usado como prova de que a ligação é fisicamente estável.

A energia molecular também soma contribuições fixas por ligação e o termo heurístico do BCP. O cálculo pode ser útil como função de pontuação interna, mas seu nome e sua interpretação precisam deixar claro que é uma **energia computacional heurística**.

### 4.2 Livro de Fatos e orbital compartilhado

Em `atomic_mol_core/livro.py`, o Livro de Fatos mantém fatos, fontes independentes, refutadores, proprietário, detentores, sinais, eventos, relógio lógico e snapshots/restore.

As operações incluem:
- registrar;
- corroborar;
- refutar;
- compartilhar referência;
- transferir responsabilidade;
- emitir sinal temporário.

A verificação distingue corroborado, refutado e observado. Corroboração exige fontes independentes suficientes e ausência de refutadores conforme a regra implementada. Sinais decaem com o tempo lógico, enquanto o fato pode permanecer registrado.

O módulo é explicitamente um contrato de software, não um modelo de grandezas físicas. O Livro é em memória; snapshots não equivalem a persistência durável.

Em `pulso_orbital.py`, o orbital compartilhado armazena identificadores de fatos e participantes. O escalonador indexa tipos de fatos, identifica átomos afetados, trata rollback e remove referências inexistentes.

**Lacuna de integração:** a inspeção de chamadas encontrou o mecanismo de pulso implementado, mas não localizou uso relevante em caminhos centrais de produção além de testes. O pulso incremental identifica átomos afetados, mas não executa automaticamente esses átomos. O Livro também não foi localizado como instância do runtime de produção na inspeção registrada; os usos encontrados estavam nos testes. Isso precisa ser confirmado por rastreamento dinâmico antes de qualquer conclusão definitiva.

### 4.3 Cristalizador molecular e RAG

`atomic_mol_core/cristal.py` persiste moléculas, scripts, descrições, SDR, delta de energia, contagem de uso, massas positivas/negativas e estado de refutação em SQLite. Também mantém radicais e bacias de ressonância.

A cristalização rejeita soluções com energia heurística não favorável ou massa negativa superior à positiva.

`atomic_mol_core/rag_molecular.py` implementa recuperação híbrida SDR + BM25, com fragmentos e índice invertido.

Distinção necessária:
- cristalização é persistência de artefatos/soluções e seus sinais de avaliação;
- RAG é recuperação de conteúdo;
- persistir uma solução não significa que o modelo estatístico foi treinado;
- recuperar um texto não significa que o sistema aprendeu uma regra nova.

### 4.4 Sistema molecular simplificado em NanoCore

`nanocore/atomo_molecular.py` mantém outra implementação de orbital, elétron, nuvem, átomo e molécula. Usa semântica tipada para observação, remédio válido e ação executável, deduplicação por fonte/valor/polaridade e limites de contribuição por fonte.

Born Z classifica alternativas em SIM, NÃO ou TALVEZ. A composição Percepção → Remédio → Executor exige ligações semânticas e barreiras aprovadas.

É uma composição especializada e relativamente explícita, mas não equivale ao AtomicMolCore e não oferece, isoladamente, uma molécula geral com estado compartilhado complexo.

### 4.5 Consenso Partícula

`nanocore/consenso_particula.py` constrói um caminho de interpretação linguística com:
- tokenização;
- normalização fonética;
- similaridade por trigramas;
- vocabulário controlado;
- propostas lexicais de Louco;
- avaliações Born Z por domínio;
- análise de orbitais compartilhados/exclusivos e entropia molecular;
- resultados como partícula única, molécula composta, dúvida explícita e fora de domínio.

É um pipeline funcional de regras e estatística lexical. Não é compreensão semântica geral nem um modelo de linguagem neural. É utilizado por componentes como `mini_gemini.py`, mas isso não demonstra que toda a arquitetura molecular seja usada em cada interação.

### 4.6 Átomo Central e Juiz do Remédio

`nanocore/atomo_central.py` implementa um dos caminhos mais promissores de separação entre geração e avaliação:

1. Louco propõe elétrons/candidatos.
2. Born Z e fontes independentes avaliam.
3. Barreiras estruturais, sintéticas, DLL e de execução são verificadas.
4. A proposta pode ser executada em prefixo isolado quando aplicável.
5. O resultado pode ser consolidado provisoriamente como partícula.

Um ponto positivo é não aceitar a própria amplitude do gerador como prova independente da hipótese gerada. O sistema procura evidência externa, modelo de remédio, contexto Born e barreiras.

`nanocore/juiz_remedio.py` conta sucessos/falhas por átomo e estratos técnicos e calcula lift. Isso é aprendizagem empírica especializada, não inteligência geral.

### 4.7 Energia e DSL da Tríade

`nanocore/energia.py` implementa pontuação de custo, distribuição de Boltzmann, entropia de Shannon, seleção de candidatos, atualização de pesos por resultado e persistência em `energia_pesos.json`.

Também contém funções chamadas LCAO e CFSE que, na implementação examinada, são regras manuais para combinações de compatibilidade, penalidades e contradições.

`nanocore/triade_dsl.py` define um conjunto fechado de átomos simbólicos, sintetiza receitas a partir de logs usando padrões e regras, pontua receitas e seleciona alternativas.

É um mecanismo simbólico útil para o domínio de compatibilidade. Não é cálculo de orbitais moleculares por LCAO matricial, nem química quântica.

### 4.8 Outros componentes cognitivos e de evolução

- **Compreensão:** estrutura linguística, SDR, intenção, análise AST e validação de código.
- **Diálogo:** contexto conversacional, RAG, agente Linux e gramática gerativa por templates; não é, por si só, um LLM.
- **Síntese:** geração de candidatos via AST, CEGIS/testes, reparação e tradução entre representações/linguagens.
- **Autoevolução:** propõe mutações, aplica barreiras, copia o projeto para sandbox temporário, executa testes e rejeita/refuta falhas antes de promover alterações aprovadas.
- **Decodificador universal:** extrai relações causais por regex/regras e transfere cristais em JSON entre programas.
- **Assistente Tríade:** busca BM25, resumos e relatórios.
- **Mini-Gemini:** roteamento de intenção, recuperação técnica, reflexão por templates e pesquisa externa opcional; não é o núcleo cognitivo.
- **Organico:** organização de runtime/sessão, não o modelo de raciocínio.

Esses módulos não precisam ser fundidos em uma classe ou processo monolítico. Precisam de contratos explícitos e de um mapa de dependências.

## 5. O que é aprendizagem real e o que ainda não é

A alpha28 possui formas distintas de adaptação:

| Mecanismo | O que efetivamente faz | Persistência / limite |
|---|---|---|
| Neurônio | Regressão logística treinada por SGD e regularização L2; usa atributos de relatórios e desfechos | Modelo/fluxo próprio; aprendizagem supervisionada restrita ao domínio |
| Born Z | Ajusta/usa centros, normalização, contagens e evidências para SIM/NÃO/TALVEZ | Núcleo treinado em memória no caminho identificado |
| Louco | Aprende coocorrências/frequências e propõe candidatos | Estatística de relatórios; não é geração geral |
| Juiz do Remédio | Mede sucesso/falha e lift por átomo/estrato | Estrutura empírica especializada |
| Energia | Atualiza pesos conforme resultados | Persiste `energia_pesos.json` |
| Cristalizador | Guarda artefatos, moléculas, resultados e reforços | SQLite; não equivale a retreinar automaticamente o modelo |
| RAG molecular | Recupera fragmentos por SDR/BM25 | Índice de recuperação, não aprendizagem paramétrica |
| Autoevolução | Testa mutações em sandbox e promove as aprovadas | Evolução de código controlada por testes, não autoaperfeiçoamento irrestrito |

### Caminho de avaliação e risco de circularidade

`nanomol/ponte_molecular.py` possui uma função de treinamento que constrói um núcleo com Born Z e Louco. Há um caminho de avaliação que recebe o núcleo treinado. A GUI bridge foi identificada passando o núcleo treinado e reconstruindo-o a partir do histórico de relatórios, com cache curto.

Entretanto, a função de avaliação possui por padrão `usar_desfecho_como_evidencia=True`. As rotas CLI examinadas chamam a avaliação sem fornecer núcleo treinado. Nessas condições, o próprio desfecho observado pode ser usado como evidência, o que não é uma previsão independente do resultado.

Há uma rota diagnóstica que remove o desfecho e desativa esse uso, mas, sem núcleo treinado, Born pode retornar ignorância/estado insuficiente.

Também foi identificado um possível problema de estado: o átomo de diagnóstico é clonado/adicionado à molécula, mas a leitura posterior usa a referência original, em vez do átomo registrado na molécula. Isso pode fazer com que o resultado consultado não reflita o estado atualizado no objeto molecular.

**Requisito de pesquisa:** separar conjuntos de treino e avaliação, impedir vazamento do rótulo, usar validação por jogo/programa e comparar previsão antes do desfecho com resultado real posterior.

## 6. Correspondências com química e física: o que pode ser aproveitado

### 6.1 Átomos, orbitais e elétrons

Na química, orbitais são funções matemáticas que descrevem estados eletrônicos; não são caixas físicas com trajetórias clássicas. Elétrons são férmions e obedecem ao princípio de exclusão de Pauli. Spin e ocupação orbital têm significado físico preciso.

No software, é produtivo manter a analogia de:
- orbital como espaço de função/contrato;
- elétron como unidade de informação tipada e rastreável;
- polaridade como apoio/oposição de evidência;
- energia como custo/benefício computacional;
- entropia como dispersão/incerteza informacional.

Mas cada grandeza computacional deve receber nome e documentação próprios quando não representar a grandeza física.

### 6.2 Ligações como modelo de relações computacionais

A arquitetura pode se beneficiar de uma taxonomia de ligações, desde que a equivalência seja declaradamente computacional:

| Inspiração química | Contrato computacional proposto | Uso potencial |
|---|---|---|
| Covalente | Compartilhamento referenciado de informação, com proveniência e política de leitura | Evidência compartilhada entre átomos |
| Iônica | Transferência explícita de responsabilidade/posse, com registro de origem e destino | Delegação de uma tarefa ou estado |
| Coordenada (dativa) | Relação dirigida em que um átomo fornece um recurso/argumento para outro | Ferramentas, dependências e contexto |
| Metálica | Compartilhamento distribuído entre vários átomos por um espaço comum | Memória de trabalho coletiva |
| Ponte de hidrogênio | Associação fraca, contextual e reversível | Contexto auxiliar ou associação de baixa confiança |
| Dispersiva/dipolar | Acoplamento temporário e de baixa intensidade | Sinais, correlações e sugestões transitórias |
| Antiligação | Relação inibitória que penaliza incompatibilidade ou contradição | Bloqueio, refutação e prevenção de combinações inválidas |

A ligação deve declarar tipo, direção, participantes, orbital de origem/destino, payload ou referência, força computacional, confiança, proveniência, condições de validade, custo, política de ciclo de vida e possibilidade de reversão.

A analogia covalente não significa que compartilhar um ponteiro seja uma ligação química real. Transferir propriedade de um objeto não é o mecanismo físico de ligação iônica. Os termos servem como modelos de interação, não como identidade física.

### 6.3 LCAO e composição de informação

A ideia LCAO — combinação linear de orbitais atômicos para construir orbitais moleculares — inspira uma arquitetura em que resultados especializados possam ser combinados em uma representação comum.

Uma versão computacional honesta poderia combinar vetores de evidência, estados tipados e pesos aprendidos, preservando a contribuição de cada origem. Para isso, seria necessário definir:
- representação numérica comum;
- normalização;
- correlação entre fontes;
- tratamento de evidências duplicadas;
- pesos e incerteza;
- explicação da contribuição de cada átomo;
- regras de conflito e cancelamento.

Isso não deve ser chamado de cálculo quântico. É uma composição algébrica inspirada em LCAO.

### 6.4 SCF e estabilidade

O método SCF físico procura uma solução autoconsistente para um problema eletrônico definido por equações e operadores. O SCF atual da molécula é um processo iterativo de propagação de saídas até convergência.

A inspiração útil é o ciclo:
1. produzir estado inicial;
2. propagar informações;
3. recomputar avaliações;
4. medir diferença entre iterações;
5. parar por convergência, limite ou oscilação;
6. registrar histórico e motivo da parada.

É necessário explicitar tolerância, máximo de iterações, critério de convergência, detecção de oscilação e estado não convergente. O nome pode ser mantido como analogia interna, mas a documentação deve chamá-lo de ponto fixo computacional.

### 6.5 QTAIM, BCP e energia

QTAIM interpreta propriedades da densidade eletrônica e seus pontos críticos. A rotina BCP atual não calcula densidade física nem derivadas espaciais; portanto, não pode sustentar inferências QTAIM.

A fórmula atual produz estabilização por construção. Até que seja substituída por um escore com significado e calibração empírica, deve ser tratada apenas como heurística de pontuação e não como evidência de estabilidade molecular.

## 7. Arquitetura cognitiva integrada proposta

A proposta não é reescrever os módulos. É definir um circuito comum que permita aos sistemas atuais colaborar e que possa ser testado.

### 7.1 Contratos fundamentais

**Átomo**
- identidade estável e versão do contrato;
- domínio e capacidade;
- estado;
- entradas/saídas tipadas;
- estado interno explícito;
- métricas de custo e saúde;
- proveniência e ciclo de vida.

**Elétron**
- identificador;
- conteúdo ou referência;
- tipo semântico;
- fonte e cadeia de proveniência;
- polaridade informacional;
- confiança/incerteza;
- timestamp lógico;
- validade/expiração;
- custo e estado.

**Orbital**
- nome e semântica;
- direção;
- tipo aceito;
- cardinalidade/capacidade;
- política de deduplicação;
- política de compartilhamento;
- regras de compatibilidade.

**Ligação**
- tipo de relação;
- origem e destino;
- direção e participantes;
- orbital de cada ponta;
- referência/payload;
- força ou peso computacional;
- proveniência;
- condição de validade;
- custo;
- ciclo de vida e reversibilidade.

**Molécula**
- identidade e versão;
- átomos e ligações;
- estado de execução;
- memória de trabalho;
- grafo de dependências;
- política de ciclo e convergência;
- snapshots;
- explicação da conclusão;
- métricas de custo.

**Evento**
- tipo;
- fato relacionado;
- fonte;
- átomos afetados;
- idempotency key;
- sequência/versão;
- estado de processamento;
- resultado e erro.

### 7.2 Ciclo de pensamento proposto

1. **Percepção:** receber tarefa, programa, relatório ou observação.
2. **Decomposição:** selecionar átomos especializados e contratos necessários.
3. **Louco:** gerar hipóteses e candidatos, com orçamento de exploração.
4. **Born Z atômico:** avaliar cada hipótese com evidência independente e incerteza.
5. **Composição molecular:** conectar candidatos por ligações tipadas, preservando proveniência.
6. **Born Z molecular:** avaliar coerência, cobertura, contradições e suficiência conjunta.
7. **Anti-Louco:** conter combinações sem evidência, ciclos improdutivos e expansão excessiva.
8. **Partícula:** registrar uma conclusão provisória, explicável e refutável.
9. **Corpo/experimento:** executar apenas ações autorizadas, em ambiente controlado.
10. **Observação do resultado:** coletar resultado real e telemetria.
11. **Livro de Fatos:** registrar observação, fontes independentes, corroboradores e refutadores.
12. **Aprendizagem/cristalização:** atualizar os modelos estatísticos e persistir soluções apenas conforme critérios explícitos.
13. **Reavaliação:** comparar previsão com resultado e medir se a experiência melhorou decisões futuras.

A geração de hipótese não pode servir como prova da própria hipótese. O desfecho não pode entrar no conjunto de atributos usados para prever esse mesmo desfecho.

## 8. Lacunas de integração que precisam ser resolvidas

1. **Múltiplas implementações:** AtomicMolCore, átomo molecular NanoCore, Consenso Partícula e DSL da Tríade têm conceitos semelhantes, mas contratos diferentes.
2. **Livro de Fatos:** modelo em memória, sem persistência durável integrada ao runtime identificado.
3. **Pulso orbital:** implementação existente, mas uso em caminhos centrais de produção não demonstrado na inspeção.
4. **Cristais duplicados:** feedback empírico JSON e cristalizador SQLite são mecanismos separados; não há prova de sincronização automática.
5. **Ciclo de aprendizagem:** treinamento, avaliação, execução, feedback e persistência não estão demonstrados como um único ciclo ponta a ponta.
6. **Vazamento de desfecho:** caminhos CLI podem avaliar sem núcleo treinado e com desfecho disponível como evidência.
7. **Estado clonado:** possível leitura de referência original em vez do átomo atualizado na molécula.
8. **Métricas físicas nomeadas:** BCP, SCF, CFSE e LCAO têm implementações heurísticas e precisam de delimitação nominal.
9. **Observabilidade:** falta um traço padronizado que mostre quais átomos executaram, quais ligações foram usadas, quais fatos influenciaram a decisão e qual custo foi gerado.
10. **Desempenho:** sem baseline comum não se pode afirmar que maior composição produziu mais eficiência ou inteligência.

## 9. Critérios de qualidade e hipóteses falsificáveis

A arquitetura molecular só deve ser considerada melhor se demonstrar, em comparação controlada:

- maior precisão ou melhor calibração de confiança;
- menor taxa de falso positivo;
- maior capacidade de detectar contradições;
- melhor explicabilidade e rastreabilidade;
- melhoria após experiências independentes;
- menor custo por decisão ou melhor qualidade por unidade de custo;
- ausência de regressão relevante em estabilidade;
- capacidade de reproduzir resultados com os mesmos dados e versões.

Hipóteses de pesquisa:
- H1: ligações tipadas reduzem incompatibilidades e erros de composição em comparação com chamadas diretas não tipadas.
- H2: separar Louco gerador e Born Z avaliador reduz circularidade e falso positivo.
- H3: Livro de Fatos persistente com proveniência melhora a refutabilidade e a reprodução de decisões.
- H4: o pulso orientado por eventos reduz trabalho redundante em comparação com reavaliação global.
- H5: a seleção molecular com orçamento de energia reduz custo sem degradar a qualidade.
- H6: modelos treinados sem vazamento do desfecho generalizam melhor para programas/jogos não vistos.
- H7: uma representação comum consegue integrar os sistemas existentes sem exigir reescrita dos módulos especializados.

## 10. Conclusão

A alpha28 já contém mecanismos valiosos: modelos estatísticos especializados, avaliação por evidência, geração de hipóteses, DSL, memória persistente de soluções, RAG, síntese, testes e mutação controlada.

O principal problema não é ausência de ideias ou de módulos. É a distância entre a riqueza dos conceitos e a integração operacional demonstrada.

A direção recomendada é preservar a base, formalizar os contratos, conectar os caminhos reais e submeter cada hipótese a experimentos reproduzíveis. A química e a física oferecem princípios de organização, composição, estabilidade e autoconsistência; não devem ser usadas para atribuir ao código cálculos ou fenômenos que ele ainda não implementa.

**Decisão arquitetural recomendada:** evoluir por integração incremental com adaptadores, rastreabilidade, métricas e critérios de aceitação. Não iniciar nova reescrita nem declarar inteligência molecular geral antes das provas.

## 11. Referências científicas e conceituais

A pesquisa deve manter como fontes primárias e de consulta:

- IUPAC, *Compendium of Chemical Terminology (Gold Book)* — definições de ligação química, covalente, iônica e ligação de hidrogênio.
- OpenStax, *Chemistry 2e* — estrutura eletrônica, orbitais atômicos e moleculares, ligações e forças intermoleculares.
- Szabo, A.; Ostlund, N. S., *Modern Quantum Chemistry: Introduction to Advanced Electronic Structure Theory* — fundamentos de Hartree–Fock e métodos SCF.
- Literatura introdutória de QTAIM e análise de pontos críticos da densidade eletrônica — para delimitar o que seria necessário a um BCP físico.
- Shannon, C. E. (1948), “A Mathematical Theory of Communication” — entropia informacional, sem confundi-la com entropia termodinâmica ou eletrônica.

As fontes devem ser fixadas por edição, DOI ou URL permanente no caderno bibliográfico de pesquisa antes de qualquer implementação que alegue equivalência física.

---

**Registro de integridade:** o hash SHA-256 identifica o pacote alpha28 analisado; não comprova correção, completude ou validade científica do conteúdo. Este relatório é um documento de auditoria e planejamento, não um laudo de homologação.
