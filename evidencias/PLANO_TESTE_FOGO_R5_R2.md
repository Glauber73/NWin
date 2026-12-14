# Plano de teste de fogo — NanoMol alpha28 R5/R2

**Pacote:** `NanoMol-0.6.0-alpha28-R5-R2-Qt-Compatibility.zip`  
**SHA-256:** `ab4670fd6afc8dfe9094848bc78363e713252bf1645aacf0074ead3ad87e9e7d`  
**Identidade interna:** `0.6.0-alpha28`  
**Base comparativa:** R5/R1 publicado; R5/R2 é revisão, não nova alpha.

## Estado da revisão

- O SHA-256 externo do ZIP confere.
- Os arquivos do pacote passam em `sha256sum -c evidencias/SHA256SUMS_R5_R2.txt`.
- Comparação de conteúdo R5/R1 → R5/R2: 25 arquivos modificados e cinco adicionados; nenhum arquivo removido.
- `pytest --collect-only -q`: 1.581 testes coletados em 1,87 s.
- A execução integral nesta bancada não terminou em cinco minutos; foi interrompida pelo limite da sessão. Isso é execução incompleta, não uma declaração de falha de todos os testes.
- O teste `tests/atomic_suite/test_v0140_cegis_ir_reparo_projeto.py::TestV0140CegisIrReparoProjeto::test_04_limpeza_temporarios_e_guarda_tipos_poliglota` passou isoladamente em 10,54 s.
- A validação visual da GUI com PyQt5/PyQt6 e display real ainda depende de um ambiente gráfico de destino.

## Revisão técnica: pontos a instrumentar

### 1. Nano OS Shell

`nanocore/shell.py` inicia um `QTimer` de 1.000 ms que chama `_atualizar_painel()`. O método chama `EstadoShellOS.status_os()`, que chama `resumo_sistema_os()` sem cache. A coleta agrega perfil do host/GPU/runners, resumo de curas, Livro de Fatos, pareamento de logs, Forja, CAS, hibernados e conversas. É mais trabalho do que os três indicadores exibidos no painel exigem.

A busca do Shell liga `QLineEdit.textChanged` diretamente a `_recarregar_apps()`. O caminho `listar_apps()` chama novamente `descobrir_aplicativos()`, que pode reler a biblioteca e varrer diretórios `.desktop` a cada tecla.

**Hipótese testável:** separar telemetria rápida e contagem de processos (ciclo curto) de diagnóstico abrangente (TTL/ação explícita); manter o catálogo de aplicativos em cache e filtrar em memória.

### 2. Síntese e reparação

A bateria `atomic_suite` inclui validação poliglota real por compilador C, Node.js e Bash. Há testes que iniciam subprocessos múltiplos. A função `reparar_projeto()` executa a suíte de testes em cada rodada de reparação, com até cinco rodadas por padrão. Medir tempo e subprocessos por teste é necessário para não confundir custo de CI com custo da GUI.

### 3. Livro de Fatos

O benchmark R5/R1 já aponta custo crescente na gravação de snapshots completos. Manter essa trilha como benchmark de persistência, com cenários de 10, 25, 50 e 100 eventos, incluindo rollback e recuperação após reinicialização.

### 4. Estante de jogos

O refresh pode recompor perfis PE, planos, tamanhos de prefixo e ícones. Instrumentar número de análises PE, hashes, varreduras `rglob`, cache hits/misses e tempo total por jogo. Não declarar cache como melhoria sem medir invalidação quando executável/prefixo mudar.

## Como executar o workflow

O workflow `.github/workflows/nanomol-r5-r2-testfire.yml` é manual e exige:

1. `archive_url`: URL HTTPS do asset R5/R2 publicado em GitHub Releases, com o nome exato do ZIP.
2. `archive_sha256`: valor fixo conhecido do pacote R5/R2.
3. `suite`: `smoke`, `performance` ou `full`.
4. `qt_backend`: `none`, `pyqt5` ou `pyqt6`.

O workflow baixa o pacote, valida o hash externo e o manifesto interno, executa compilação estática, lançadores e status headless, coleta os testes e executa a bateria escolhida. Produz JUnit, log, tempos, inventário e informações do runner como artefato.

**Bloqueio atual de execução remota:** o pacote R5/R2 ainda não está publicado como asset acessível pelo runner GitHub. O workflow está preparado para consumir esse asset, mas não se deve substituir a URL por R5/R1: isso testaria outra revisão.

## Critério de aceite

- Hash externo e manifesto interno aprovados.
- Inventário de testes armazenado.
- Suíte integral termina ou os testes são distribuídos em grupos rastreáveis; nenhum teste pode ficar sem resultado.
- `ResourceWarning` tratado como erro.
- Evidências JUnit, duração por teste, tempo total e pico de memória armazenadas.
- Perfis `none`, PyQt5 e PyQt6 identificados separadamente.
- Comparações de desempenho feitas no mesmo runner/configuração e sem confundir benchmark sintético com desempenho da máquina Linux de destino.
