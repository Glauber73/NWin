# Plano mestre de testes — NanoMol alpha28

**Base de referência:** pacote `NanoMol_alpha28_auditoria_fundacao_R4.zip`  
**Repositório:** `Glauber73/NWin`  
**Branch de trabalho:** `laboratorio/organizacao-inicial`  
**Regra:** a branch `main` permanece intacta. Nenhuma etapa autoriza integração automática na linha principal.

## 1. Objetivo

Preparar uma validação em três ambientes, usando cada um para o que consegue comprovar:

1. **Ambiente de análise assistida:** inspeção de arquivos, revisão estática, desenho de testes, conferência de contratos, hashes e análise de resultados. Não presumir disponibilidade de Rust, toolchains, hardware ou serviços que não estejam instalados.
2. **GitHub Actions:** ambiente limpo e reproduzível para compilar, executar testes automatizados, matrizes de versões, integração e benchmarks controlados.
3. **Computador de uso real:** validar integração com o sistema operacional, drivers, GPU, runtimes, interface, desempenho real e comportamento que dependa da máquina.

Um resultado de uma camada não substitui a seguinte. Cada teste deve indicar claramente o ambiente e o que ele efetivamente comprova.

## 2. Princípios de segurança e reprodutibilidade

- Preservar alpha28/R4 como referência imutável; mudanças de código ficam em commits separados.
- Não instalar pacotes, alterar o sistema operacional ou executar reparações no computador do usuário durante as fases A e B.
- CI sem privilégios elevados, sem segredos por padrão e sem acesso a dados pessoais.
- Testes de sandbox, extração e reparação usam diretórios temporários e fixtures controladas.
- Dependências fixadas quando possível; builds Rust em modo offline após preparação explícita do cache.
- Não executar código de pull requests não confiáveis com segredos.
- Guardar logs, versões de toolchain, hashes, duração, contagens e artefatos de teste.
- Distinguir PASS, FAIL, SKIP, BLOCKED e NOT RUN. Um teste ignorado nunca conta como aprovado.
- Nenhum benchmark é comparável sem registrar runner, carga, versão e condições.

## 3. Etapa A — análise e preparação antes do GitHub

### A1. Inventário e proveniência
- Conferir estrutura do ZIP R4 e manifesto SHA-256.
- Identificar arquivos-fonte, testes, scripts, fixtures, dependências e documentação.
- Comparar a cópia que será publicada no laboratório com os arquivos do pacote R4.
- Criar manifesto por arquivo e registrar o commit de origem.
- Separar snapshot de validação de qualquer cópia editável de desenvolvimento.

### A2. Revisão estática
- Inspecionar imports, dependências, chamadas externas, subprocessos e operações de arquivo.
- Revisar fronteiras C-ABI, ponte Python/Rust, validação de argumentos e tratamento de erros.
- Revisar sandbox, SSE/HTTP, extração TAR, persistência e limpeza de recursos.
- Classificar achados por severidade, evidência e teste de regressão necessário.
- Não mudar a ABI atual antes de registrar contrato, compatibilidade e plano de migração.

### A3. Preparação de testes
- Validar sintaxe Python e consistência dos testes.
- Conferir se testes não dependem de estado externo, rede ou caminhos absolutos.
- Construir fixtures pequenas, determinísticas e isoladas.
- Definir comandos, timeouts e critérios de aceite por lote.
- Preparar relatórios legíveis por máquina e por pessoa.

**Limite desta etapa:** se o ambiente assistido não possuir compilador Rust ou dependência específica, registrar BLOCKED e transferir a execução para o runner GitHub; não simular aprovação.

## 4. Etapa B — GitHub Actions

Criar workflows independentes, com execução sob demanda inicialmente e gatilhos por caminho depois da estabilização.

| Workflow | Escopo | Critério principal |
|---|---|---|
| `quality-python.yml` | sintaxe, imports e testes Python por lotes | zero falhas não justificadas |
| `rust-native.yml` | cargo test, build release e ABI | biblioteca real compilada e testes ctypes executados |
| `security-regression.yml` | TAR, sandbox, SSE/HTTP, persistência e erros | fixtures isoladas, sem escape ou corrupção |
| `integration.yml` | Tríade, Livro de Fatos, cristais, indução e reparação | fluxo ponta a ponta reproduzível |
| `compatibility.yml` | matriz de Python e Linux | diferenças documentadas e sem regressões |
| `performance.yml` | CPU, memória, latência e throughput | baseline e variação registradas |

### B1. Ordem de implantação
1. Publicar snapshot mínimo e verificável do código necessário.
2. Fazer workflow de qualidade Python.
3. Fazer workflow Rust nativo e ponte ctypes.
4. Adicionar segurança e regressão.
5. Adicionar integração.
6. Adicionar matriz de compatibilidade.
7. Adicionar benchmarks em runner dedicado ou execução manual.

### B2. Controles de execução
- Usar runners hospedados padrão inicialmente.
- Limitar concorrência e cancelar execuções antigas do mesmo grupo quando apropriado.
- Usar cache apenas para acelerar, nunca como fonte de verdade.
- Upload de relatórios mesmo em falha, com retenção moderada.
- Separar falha de preparação (ambiente/caminho/dependência) de falha de teste.
- Não marcar workflow como verde se etapas críticas forem puladas.

### B3. Nota sobre o primeiro CI
A tentativa anterior instalou Rust e Python, mas falhou porque o repositório ainda não continha o caminho `scripts/validar_rust_nativo.sh`. Nenhum teste Rust foi executado. A workflow provisória foi removida. Essa execução é BLOCKED por ausência do snapshot, não evidência contra o código Rust.

## 5. Etapa C — integração e desempenho

### C1. Integração funcional
- Validar interfaces entre módulos e formatos de dados.
- Confirmar rastreabilidade de eventos e decisões.
- Testar Livro de Fatos e cristais com entradas controladas.
- Verificar se indução empírica alimenta o ciclo de diagnóstico/reparação sem alterar dados de referência.
- Testar recuperação após falhas e reinício.

### C2. Desempenho
- Medir operações isoladas e fluxos completos.
- Comparar Python puro com Rust nativo usando as mesmas entradas.
- Medir overhead da ponte, alocação, serialização e comunicação entre módulos.
- Medir CPU, memória, tempo e throughput.
- Não usar runner compartilhado como benchmark definitivo; resultados CI são indicativos. Repetir benchmarks estáveis em hardware controlado.

## 6. Etapa D — validação real no computador do usuário

Só iniciar depois dos gates A–C. Esta etapa cobre o que CI não reproduz fielmente:

- distribuição Linux e configuração real;
- drivers gráficos, GPU e aceleração;
- Wine/Proton e runtimes instalados;
- interface gráfica e interação real;
- permissões, sandbox e integração com diretórios reais;
- comportamento com aplicações e arquivos reais autorizados;
- consumo de recursos e latência no hardware de destino.

Procedimentos devem ser reversíveis, com backup/fixtures, confirmação antes de ações que alterem o sistema e coleta explícita de logs. Testes de jogos ou aplicações reais serão feitos sem alegar compatibilidade apenas por compilação.

## 7. Classificação dos testes por ambiente

| Classe | Análise assistida | GitHub | Computador real |
|---|---:|---:|---:|
| Revisão estática e contratos | principal | — | — |
| Sintaxe e testes unitários Python | parcial | principal | confirmação opcional |
| Compilação e testes Rust | se toolchain existir | principal | confirmação opcional |
| Python/Rust via biblioteca compilada | preparar/revisar | principal | confirmação opcional |
| TAR e sandbox com fixtures | revisar casos | principal | validação adicional |
| Integração entre módulos | preparar | principal | confirmar ambiente real |
| Matriz de Python/Linux | — | principal | versão efetivamente usada |
| Drivers, GPU, Wine/Proton | não conclusivo | limitado | obrigatório |
| Interface gráfica real | não conclusivo | limitado/headless | obrigatório |
| Benchmark de hardware de destino | não conclusivo | indicativo | obrigatório |
| Compatibilidade com aplicações reais | não conclusivo | limitada | obrigatório |

## 8. Gates de aprovação

- **Gate A:** inventário fechado, hashes conferidos, testes classificados e achados críticos documentados.
- **Gate B1:** Python automatizado executa sem falhas ocultas ou skips indevidos.
- **Gate B2:** Rust compila; testes Rust passam; biblioteca release existe; testes ctypes executam contra essa biblioteca.
- **Gate B3:** segurança/regressão passa em fixtures isoladas.
- **Gate C:** integração ponta a ponta passa e os resultados de desempenho têm baseline reproduzível.
- **Gate D:** validação real no computador passa para os cenários declarados, com logs e ambiente identificados.

Uma falha em gate bloqueia a etapa seguinte correspondente; não será contornada reduzindo silenciosamente a cobertura.

## 9. Estado inicial e próximos passos

- R4: pacote de referência disponível; suíte anterior documentada com 1.508 casos, 1.479 aprovados, 29 skips e nenhuma falha naquela execução Python.
- Ponte Rust/Python: ainda não validada nativamente.
- NWin: repositório público de documentação/laboratório; o snapshot de código ainda precisa ser publicado.
- Próximo passo técnico: inventariar o pacote R4, selecionar o snapshot de validação e gerar manifesto SHA-256 antes de criar workflows.
- Não executar ainda testes no computador do usuário.
