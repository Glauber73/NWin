# Análise individual dos três protótipos NanoCore / Nano NL

**Data da revisão:** 11 de dezembro de 2026  
**Arquivos examinados:**

1. `nanocore-v1.2.5.9.zip`
2. `nanocore-v1.2.5.9-organico-selado.zip`
3. `nano-nl-0.6.zip`

## Escopo e método

Os três ZIPs foram reabertos a partir dos arquivos originais da conversa, extraídos em diretórios separados e examinados independentemente. Foram verificados integridade dos arquivos compactados, estrutura, README, módulos centrais, caminhos de execução, testes e compilação sintática Python.

Nenhum jogo Windows foi executado durante esta revisão. Não foram montados prefixos Wine/Proton reais, não foi feita instalação de dependências no sistema do usuário e nenhum arquivo original dos ZIPs foi alterado. Os testes foram executados nas cópias de trabalho. Um teste adicional do CAS do protótipo Orgânico foi feito somente em diretório temporário.

---

# 1. NanoCore 1.2.5.9

## 1.1 Identidade do projeto

O NanoCore 1.2.5.9 é o protótipo mais abrangente. Sua finalidade é analisar programas Windows, levantar dependências e características técnicas, confrontá-las com o ambiente Linux e produzir um plano de compatibilidade. Ele também possui uma camada de execução observada para Wine/Proton, histórico, relatórios e aprendizado local.

A arquitetura pode ser resumida assim:

`PE / pasta do programa → perfil técnico → diagnóstico do host → plano → execução observada → relatório / realimentação`

O pacote contém uma aplicação Python com CLI e GUI, módulos de análise, execução, biblioteca de jogos, telemetria, relatórios, núcleo Louco–Born Z–Tríade e um diretório `rust_core` com código Rust.

## 1.2 Análise estática

O módulo `nanocore/pe.py` implementa leitura PE32/PE32+ sem executar o executável analisado. Entre os sinais coletados estão arquitetura, imports, delay imports, metadados .NET, manifesto, TLS, exports, SHA-256, dicas de engine e sinais de proteção/empacotamento.

O modo profundo também percorre executáveis auxiliares da pasta do jogo. Isso é importante porque o primeiro `.exe` encontrado pode ser somente um launcher, enquanto o jogo real pode estar em uma subpasta.

Há uma distinção técnica correta no código: imports são declarações do binário, não prova de que a biblioteca será carregada durante a execução ou de que esteja ausente no host. As dicas de engine e proteção são heurísticas, não identificação definitiva.

**Avaliação:** a camada de percepção é uma das partes mais maduras e úteis do protótipo. O desenho evita tratar uma assinatura isolada como certeza e mantém a análise estática separada da confirmação dinâmica.

## 1.3 Planejamento e execução

`plan.py` combina o perfil extraído, regras locais e informações do host para sugerir runner e ações. `execute.py` reúne preparação do prefixo, variáveis de ambiente, escolha de Wine/Proton/UMU, execução, observação de saída, encerramento e registro.

A aplicação também possui funções de biblioteca de jogos, opções por jogo, backup/restauração de saves, relatórios por execução e interruptores de desempenho. O conjunto é amplo; não se limita a abrir um `.exe`.

O resultado automático de uma execução é tratado com alguma cautela: o projeto diferencia falha, execução com ressalvas e execução aparentemente bem-sucedida. O próprio README lembra que código de saída zero ou tempo de execução não prova que o jogo ficou jogável. O veredito final pode ser informado pelo usuário.

**Limite importante:** o README reconhece que GUI e execução com Wine/Proton reais ainda não haviam sido validadas nessa etapa. Também declara que o isolamento por bubblewrap não está integrado. Portanto, o código de execução existe, mas a validação operacional completa não está demonstrada pelo pacote.

## 1.4 Núcleo Louco, Born Z v2 e Tríade

Os módulos mais relevantes são `louco_v0.py`, `born_z_v2.py`, `juiz_remedio.py`, `atomo_central.py` e `contorno_nucleo.py`.

A organização implementada separa responsabilidades:

- **Louco:** propõe candidatos/átomos a partir de observações e de um catálogo fechado.
- **Born Z v2:** combina sinais positivos e negativos e produz estado/probabilidade, com possibilidade de abstenção.
- **Juiz do Remédio:** avalia evidências de ganho do remédio a partir de resultados registrados.
- **Átomo Central:** aplica barreiras, valida candidatos e impede que a pontuação do gerador seja confundida com evidência independente.
- **Contorno / E5:** coordena ensaios, mede resultados e realimenta o sistema.

A correção arquitetural mais importante da versão 1.2.5.9 é a separação entre a pontuação do gerador e a evidência usada para aprovar um remédio. O código também separa o contexto do programa da avaliação do remédio: a probabilidade do programa não deve, sozinha, aprovar uma correção.

As barreiras incluem esquema fechado, proteção contra evidência sintética, validação de DLL e isolamento de sugestões externas sem corroboração local.

### O que isso significa em relação a “IA”

Há raciocínio computacional especializado: classificação, regras, pontuação estatística, inferência sobre evidências, memória local e experimentação. Isso é uma forma real de sistema inteligente especializado, mas não equivale a um LLM.

O módulo `mini_gemini.py` implementa principalmente classificação de intenção, respostas organizadas por regras e recuperação de informação. No código examinado não há evidência de um modelo generativo de linguagem incorporado ao NanoCore. Assim, a descrição mais precisa é **sistema de raciocínio técnico especializado com componentes de aprendizado**, e não chatbot generativo.

Os nomes e notações inspirados em Born, amplitudes, orbitais e funções gaussianas devem ser entendidos como formalismo matemático/analogia computacional. O código não é, por isso, um simulador de química quântica nem uma simulação física de um sistema molecular.

## 1.5 Testes e compilação

Resultados reproduzidos nesta revisão:

| Verificação | Resultado |
|---|---:|
| `compileall` | Aprovado |
| Testes F0–F4 (`test_f*.py`) | 64 aprovados |
| Testes específicos das correções 1.2.5.9 | 17 aprovados |
| Total desses grupos | 81 aprovados |
| Suíte completa | Não concluída nesta revisão anterior; execução excedeu o limite disponível |
| Rust (`cargo test` / build) | Não verificado: `cargo` e `rustc` não estavam disponíveis no ambiente |

Os testes focados passam, mas os documentos do próprio projeto declaram que o núcleo novo foi avaliado com fixtures e registros simulados. Não foi fornecido um conjunto de relatórios reais que permita medir generalização para jogos não usados no desenvolvimento.

## 1.6 Pontos fortes

1. A análise PE é concreta, estruturada e anterior à execução.
2. O projeto preserva a distinção entre evidência estática, observação dinâmica e hipótese.
3. A Tríade possui separação crescente entre geração, avaliação, barreiras e experimentação.
4. Os relatórios e o histórico local criam uma base para auditoria e aprendizado posterior.
5. O fluxo considera o host Linux e os runners, em vez de presumir que toda falha é uma DLL ausente.

## 1.7 Limitações e riscos

1. A maior lacuna é a falta de validação do núcleo novo com relatórios reais e programas não usados no treinamento/teste.
2. A suíte completa não foi confirmada como aprovada; os 81 testes focados não substituem a execução integral.
3. GUI, Wine, Proton, DXVK e o fluxo de jogo real precisam de integração validada em máquina-alvo.
4. Bubblewrap não está integrado, portanto prefixo separado não deve ser confundido com sandbox de segurança.
5. O código Rust está incluído, mas não foi compilado nesta revisão.
6. Há muitos módulos e funcionalidades. Sem uma matriz de dependências e contratos, o custo de manutenção pode crescer mais rápido que a confiabilidade.

## 1.8 Parecer individual

**Estado: melhor base para o núcleo de análise e diagnóstico.**

O NanoCore 1.2.5.9 é o protótipo que mais se aproxima do objetivo principal do projeto: compreender o executável e o ambiente antes de escolher como executá-lo. Recomendo preservá-lo como referência da camada de percepção, perfil técnico, plano e núcleo Louco–Born–Tríade.

A próxima evolução de maior valor é a validação com logs reais, divididos por programa e por versão de runner, com testes em programas que não participaram da construção das regras. Mais funcionalidades, sem essa validação, aumentariam o tamanho do protótipo sem demonstrar melhor capacidade de diagnóstico.

---

# 2. NanoCore 1.2.5.9 Orgânico Selado

## 2.1 Identidade do projeto

O Orgânico Selado não é apenas um módulo que pode ser copiado para dentro do NanoCore principal. É uma variante completa do pacote, com uma cópia própria de boa parte da aplicação e modificações em módulos centrais.

Na comparação estrutural dos pacotes Python, encontrei 67 módulos com nomes compartilhados: 35 estavam byte a byte idênticos e 32 tinham diferenças. A variante Orgânica também possui módulos adicionais, entre eles `organico.py`, `cas_store.py`, `reg_delta.py`, `doctor.py`, `gui_bridge.py` e `gui_web.py`.

Isso significa que as duas variantes já começaram a divergir. Correções feitas em uma delas não devem ser presumidas na outra.

## 2.2 Objetivo da arquitetura orgânica

O foco da variante é reorganizar o armazenamento e o ciclo de vida dos prefixos. Em vez de manter uma cópia completa e independente do sistema Windows para cada jogo, ela tenta compartilhar uma base de sistema e preservar por jogo somente os dados específicos que mudaram.

Os elementos principais são:

- `sistema/windows` e bases separadas por família de runner, para evitar misturar Wine e Proton;
- `sistema/registro_base`, também separado por runner;
- diretórios por jogo com mapa, saves e `registro.delta.json`;
- sessões efêmeras com `fuse-overlayfs` e tentativa de uso de tmpfs, com fallback para materialização/cópia;
- CAS SHA-256 para armazenar blobs e deduplicar arquivos;
- hibernação e reidratação de prefixos;
- ferramentas de higiene, auditoria de espaço, limpeza e diagnóstico/reparo.

A proposta é válida: separar o que é base compartilhável do que é estado próprio de cada jogo pode reduzir duplicação de dados e tornar a gestão de prefixos mais eficiente.

## 2.3 Sessões efêmeras e registros

`organico.py` prepara a base do sistema, reconstrói arquivos de registro a partir da base e do delta do jogo, injeta saves persistidos, monta uma sessão efêmera e, no encerramento, extrai alterações de registro e saves novos.

A sessão usa `fuse-overlayfs` se a ferramenta existir e o modo estiver habilitado. Quando isso não é possível, o código usa um fallback de materialização mais magro. O uso de tmpfs também é condicional; caso não haja espaço suficiente ou diretório apropriado, usa uma pasta de cache em disco.

A ideia tem mérito, mas as duas rotas — overlay e fallback — precisam ser testadas em ambiente Linux real. Testes unitários não comprovam que o mount, o unmount, a captura de saves e a reconstrução de registros funcionam em todas as famílias de runner.

## 2.4 CAS e deduplicação: falha técnica reproduzida

O `cas_store.py` tenta otimizar armazenamento com objetos identificados por SHA-256, hardlinks e symlinks de fallback. A implementação grava os blobs como somente leitura para proteger a integridade.

Há, porém, um problema importante em `ingerir_arquivo()`:

1. o código tenta criar um hardlink da origem para o objeto temporário do CAS;
2. esse hardlink compartilha o mesmo inode do arquivo original;
3. depois, `_proteger_blob_readonly()` executa `chmod` no objeto;
4. como o inode é compartilhado, a permissão do arquivo original também muda.

Reproduzi esse efeito em um diretório temporário: um arquivo de origem com modo `0644` terminou com modo `0444`; origem e objeto CAS tinham o mesmo inode e dois hardlinks.

Isso é relevante porque `forja.py` chama `ingerir_e_materializar()` sobre DLLs encontradas em instalações de Proton/Wine. Assim, a operação pode deixar arquivos da instalação de origem sem permissão de escrita. Também há chamada pelo processo de deduplicação das camadas superiores.

**Classificação: prioridade alta.** O CAS precisa copiar a origem para um inode próprio antes de aplicar a proteção somente leitura, ou adotar outro método que nunca altere permissões do arquivo de origem. Deve existir um teste de regressão que confirme simultaneamente: conteúdo igual, SHA-256 igual, inode de origem diferente do objeto CAS e modo original preservado.

## 2.5 Hibernação e reidratação

O módulo `higiene.py` empacota estado persistente, produz manifesto com SHA-256 e pode remover o prefixo original depois de verificar o arquivo gerado. A reidratação confere o hash do arquivo e reconstrói os arquivos compactados e os deltas de registro.

A extração ignora links simbólicos e hardlinks presentes no TAR e verifica caminhos absolutos e componentes `..`. Isso é uma defesa útil. Ainda recomendo testar a extração contra diretórios de destino que já contenham symlinks e impor limites de quantidade de arquivos e volume total descompactado. A verificação de hash do manifesto detecta corrupção, mas não é uma assinatura de autenticidade.

## 2.6 Testes, compilação e empacotamento

Resultados reproduzidos:

| Verificação | Resultado |
|---|---:|
| `compileall` | Aprovado, com `SyntaxWarning` em `reg_delta.py:81` |
| Testes F0–F9 | 93 aprovados / 1 falhou |
| Testes específicos F6–F9 executados separadamente | 16 aprovados |
| Teste que falhou | `test_executaveis_0755_e_icones_intactos` |

A falha não é apenas um detalhe do teste. A inspeção dos metadados do ZIP confirmou que os seguintes arquivos foram empacotados com modo `000`:

- `nano`
- `nano-shell.sh`
- `nano-gui.sh`
- `nanocore.py`
- `nano-ui.sh`

O pacote principal, por comparação, contém os lançadores correspondentes com modo `0755`. Portanto, o ZIP Orgânico não está pronto para distribuição como pacote executável: os launchers perdem a permissão de execução ao serem extraídos por ferramentas que respeitam esses metadados.

## 2.7 Pontos fortes

1. A arquitetura de base compartilhada por família de runner tem potencial para economizar espaço.
2. O conceito de estado efêmero por jogo, com saves e deltas persistentes, é coerente.
3. CAS, hibernação e deduplicação atacam um problema real: crescimento dos prefixos.
4. A existência de `doctor.py` e auditoria de integridade aponta para uma tentativa de recuperação controlada.
5. A variante mantém boa parte das capacidades de análise e diagnóstico do NanoCore principal.

## 2.8 Limitações e riscos

1. O pacote falha no teste de permissões executáveis e não deve ser tratado como “selado”/distribuível.
2. O CAS pode alterar as permissões dos arquivos de origem por compartilhar inode com o objeto somente leitura.
3. Overlay, tmpfs, montagem e desmontagem não foram validados em uma instalação real durante esta revisão.
4. A bifurcação já divergiu em 32 módulos compartilhados; manutenção em paralelo cria risco de correções inconsistentes.
5. O `SyntaxWarning` de escape inválido em `reg_delta.py:81` precisa ser corrigido, embora não impeça a compilação sintática atual.
6. Hibernação/reidratação precisa de testes mais rigorosos para interrupções, falta de espaço, destino com links preexistentes e arquivos compactados grandes.

## 2.9 Parecer individual

**Estado: proposta arquitetural promissora, mas ainda não pronta para uso/distribuição.**

O maior valor do Orgânico não é uma nova Tríade: é a tentativa de resolver o ciclo de vida do prefixo e o armazenamento. Eu o trataria como uma linha experimental para evoluir o subsistema de prefixos, não como substituto integral do NanoCore principal neste momento.

Antes de qualquer integração, corrigiria as permissões do ZIP, resolveria o efeito colateral do CAS e acrescentaria testes de regressão que protejam arquivos de origem e instalações externas de Wine/Proton.

---

# 3. Nano NL 0.6

## 3.1 Identidade do projeto

O Nano NL (Nano Native Layer) é um projeto menor e mais concentrado. Ele preserva a ideia de analisar necessidades de programas Windows, mas coloca ênfase em uma camada própria de lançamento do Proton e em leitores estáticos de outros formatos.

Diferentemente do NanoCore, não contém a mesma arquitetura de raciocínio Louco–Born–Tríade nem o mesmo conjunto amplo de módulos de biblioteca e diagnóstico. É melhor entendê-lo como um protótipo especializado de runner/compatibilidade e inspeção multiplataforma.

## 3.2 nano-launch: lançamento de Proton sem UMU

O módulo `compat.py` implementa a camada chamada `nano-launch`. O processo descrito pelo código é:

1. localizar diretórios Steam e bibliotecas adicionais;
2. ler o `toolmanifest.vdf` do Proton;
3. identificar o Steam Linux Runtime exigido, quando corresponde aos IDs conhecidos no código;
4. procurar o runtime já instalado, sem fazer download;
5. montar variáveis `STEAM_COMPAT_*` e IDs do jogo;
6. aplicar correções declarativas de `data/fixes.json` por App ID ou SHA-256;
7. montar o comando de lançamento com `_v2-entry-point` quando o runtime apropriado está disponível, ou chamar Proton diretamente quando não está.

O código não usa UMU. Também não executa scripts de correções de terceiros por meio do sistema de fixes; os dados são convertidos em variáveis, overrides e argumentos.

Essa separação é interessante porque deixa explícito o contrato de execução que o projeto tenta cumprir fora da Steam. Ao mesmo tempo, é preciso cuidado com a expressão “substitui o UMU”: os testes comprovam a montagem de comandos e variáveis em cenários simulados, não a compatibilidade completa com todos os caminhos internos do UMU ou da Steam.

## 3.3 Analisadores adicionais

O pacote possui leitores específicos:

- `pe.py`: inspeção PE básica de executáveis Windows;
- `iso.py`: leitura de ISO 9660, `SYSTEM.CNF`, caminho de boot, região e identificação de executável;
- `elf.py`: leitura de cabeçalho ELF e identificação de arquitetura;
- `apk.py`: leitura do ZIP APK, AndroidManifest binário (AXML), permissões, SDK, atividades e bibliotecas nativas.

O README delimita corretamente o escopo: identificar e inspecionar imagens e pacotes de PS2/Android não significa executá-los. O Nano NL 0.6 não executa jogos PS2 nem aplicativos Android.

## 3.4 Execução, histórico e interface

`execute.py` prepara prefixos por SHA-256, monta ambiente de Wine ou Proton, aplica verbos do Winetricks quando o runner é Wine e registra a execução. O pacote também oferece uma interface web local e uma janela Qt opcional.

A execução é menos abrangente que a do NanoCore principal. Isso é coerente com o foco do protótipo, mas significa que biblioteca, observação, relatório, telemetria e aprendizado ainda não têm a mesma profundidade.

## 3.5 Testes e compilação

| Verificação | Resultado |
|---|---:|
| `compileall` | Aprovado |
| Suíte de testes | 54 aprovados |
| Integração real com Proton/jogo | Não demonstrada |

Os testes usam executáveis e ferramentas dublês para simular situações de Wine/Proton. Durante a suíte apareceram `ResourceWarning` relativos a arquivos de teste abertos sem fechamento explícito; isso não causou falha, mas é uma melhoria de qualidade recomendável.

## 3.6 Pontos fortes

1. O escopo é mais delimitado que o do NanoCore.
2. A camada nano-launch explicita a busca de Proton/runtime e a construção do ambiente de compatibilidade.
3. O projeto evita downloads automáticos de runtimes, tornando as dependências externas visíveis.
4. Os leitores ISO, ELF e APK ampliam o alcance da inspeção sem fingir que já executam esses formatos.
5. Os 54 testes passaram na execução reproduzida.

## 3.7 Limitações e riscos

1. Não há validação real de jogo com Proton nesta entrega.
2. O suporte de runtime está limitado aos IDs reconhecidos no código; novos layouts ou requisitos precisam ser tratados explicitamente.
3. `toolmanifest.vdf` e `libraryfolders.vdf` são lidos por expressões regulares simples, não por um parser VDF geral. É adequado aos casos cobertos pelos testes, mas precisa de validação com arquivos reais de instalações diferentes.
4. O projeto não incorpora ProtonFixes e assume conscientemente a responsabilidade de um conjunto menor de variáveis e correções.
5. Os analisadores PS2/Android são somente de inspeção; não devem ser confundidos com emulação ou execução.
6. A camada de diagnóstico e raciocínio é mais simples que a do NanoCore principal.

## 3.8 Parecer individual

**Estado: protótipo funcional em testes automatizados, aguardando validação real de runner.**

O Nano NL 0.6 tem valor como experimento independente da camada de execução Proton e como conjunto de parsers de formatos adicionais. Não o trataria como substituto do NanoCore, pois os objetivos e a profundidade de análise são diferentes.

O teste decisivo é executá-lo com uma instalação real de Proton, com e sem Steam Linux Runtime disponível, usando um prefixo descartável e jogos de referência. É importante registrar o comando efetivo, as variáveis, o runtime selecionado, o log e o resultado observável.

---

# 4. Síntese: o que cada um representa

| Dimensão | NanoCore 1.2.5.9 | Orgânico Selado | Nano NL 0.6 |
|---|---|---|---|
| Centro de gravidade | Análise, diagnóstico e raciocínio | Gestão de prefixos e armazenamento | Lançamento Proton e parsers adicionais |
| PE/Windows | Mais completo | Herda e modifica o NanoCore | Mais enxuto |
| Tríade Louco–Born–Átomo–Contorno | Sim | Herda com alterações | Não no mesmo formato |
| Wine/Proton | Execução observada ampla, ainda sem validação real nesta entrega | Execução com arquitetura orgânica opcional | nano-launch próprio, sem UMU |
| ISO/ELF/APK | Não é o foco do pacote | Não é o foco da variante | Sim, inspeção estática |
| Gestão de prefixos | Prefixo por programa | Base compartilhada, sessão efêmera, delta, CAS, hibernação | Prefixo por SHA-256 mais simples |
| Testes reproduzidos | 81 focados aprovados; suíte completa inconclusiva | 93/94 F0–F9 | 54/54 |
| Situação | Melhor base de análise | Promissor, bloqueado por defeitos importantes | Bom protótipo especializado, integração real pendente |

## 4.1 Fronteiras que eu manteria

Não recomendo fundir os três diretórios inteiros nem escolher um como vencedor absoluto. Cada um tem uma especialidade:

- **NanoCore principal:** referência da análise PE, perfil técnico, plano, observação e núcleo de raciocínio.
- **Orgânico:** laboratório da arquitetura de prefixos, persistência, deduplicação e hibernação — após as correções críticas.
- **Nano NL:** laboratório do contrato de lançamento Proton e dos leitores ISO/ELF/APK.

Uma integração futura deveria ocorrer por contratos explícitos, por exemplo:

1. `ProgramProfile`: identidade SHA-256, arquitetura, imports, engine e requisitos detectados.
2. `RunnerDescriptor`: tipo, caminho, versão, runtime, arquitetura e capacidades.
3. `ExecutionPlan`: runner, ambiente, ações autorizadas e riscos.
4. `ExecutionObservation`: comando, ambiente relevante, logs, retorno, duração e eventos.
5. `CompatibilityVerdict`: resultado observado, evidências, grau de confiança e ressalvas.
6. `PrefixHandle`: local, família de runner, modo de isolamento e política de persistência.

Assim, o NanoCore pode decidir e explicar; o Nano NL pode executar através do contrato Proton; e o módulo Orgânico pode cuidar do ciclo de vida do prefixo sem duplicar a lógica de diagnóstico.

## 4.2 Ordem de trabalho recomendada

**Prioridade imediata — Orgânico:**

1. Corrigir os metadados do ZIP para que os launchers sejam empacotados com `0755` e manter um teste que inspecione o próprio ZIP, não somente a pasta antes da compactação.
2. Corrigir a ingestão CAS para nunca alterar as permissões do arquivo de origem; acrescentar teste de inode e modo original.
3. Testar hibernação/reidratação com diretório temporário, falha durante escrita, falta de espaço, arquivos grandes e destinos com links preexistentes.
4. Só depois realizar testes reais com fuse-overlayfs e prefixos Wine/Proton descartáveis.

**Prioridade seguinte — NanoCore:**

1. Executar a suíte completa em CI e registrar duração e resultado por teste.
2. Montar corpus de relatórios/logs reais, sem dados sintéticos misturados, separado por programa e por runner.
3. Avaliar o núcleo em programas não usados na construção das regras.
4. Validar GUI, Wine, Proton e o caminho de execução do jogo real.

**Prioridade seguinte — Nano NL:**

1. Validar nano-launch com Proton real e runtimes sniper/soldier presentes e ausentes.
2. Testar `toolmanifest.vdf` e `libraryfolders.vdf` de instalações Steam diferentes.
3. Medir comportamento em jogos de referência e comparar com o lançamento convencional pelo Proton.
4. Formalizar o contrato do runner antes de integrar o Nano NL ao NanoCore.

## Conclusão

O **NanoCore 1.2.5.9** é a base mais forte para compreender programas Windows e raciocinar sobre compatibilidade. O **Orgânico Selado** introduz a proposta mais ambiciosa para reduzir e organizar o armazenamento dos prefixos, mas tem um problema comprovado no CAS e falha no empacotamento executável. O **Nano NL 0.6** é o experimento mais focado em lançamento Proton independente e análise de outros formatos, mas ainda precisa provar o comportamento com um runner real.

A direção mais consistente é preservar essas três linhas como subsistemas especializados e integrá-las por contratos. Isso evita perder a análise e a Tríade do NanoCore, aproveita a inovação de armazenamento do Orgânico depois de corrigida e permite testar o nano-launch sem misturar as responsabilidades.