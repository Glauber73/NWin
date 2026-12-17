# NWin v0.3.0 — IA, motor e interface sobre evidência do acervo

## O que é
A fundação da v0.1/v0.2 (análise estática → Dicionário → Tríade → síntese N1 → simulação
pré-voo → relatório → aprendizado), agora com a **IA destilada dos relatórios reais do acervo**,
o **motor de execução real (opt-in)** e a **interface nanoGUI+nanoUI corrigida e ampliada**.

## Novidades

### IA (Tríade) — derivada de 466 relatórios reais
- `nwin/ia/regras.py`: **46 regras de percepção** geradas por evidência do acervo
  (`scripts/gerar_regras.py`) — cobertura de DLLs conhecidas: **100%** no corpus.
- Famílias de runner `proton:*`/`wine:*`: a IA só decide a **família**, nunca a versão —
  versão exata é escolha do usuário.
- Condenação de runner por **falha sistêmica** (padrão de falha que se repete independente
  do programa) e diagnóstico de **falha interna do programa** (crash invariante de runner) —
  **91% de precisão** no replay cronológico dos relatórios.
- Replay honesto do acervo: 51/51 abstenções na 1ª execução de cada programa (sem memória,
  nenhuma invenção); 184/313 acertos por família com memória acumulada.

### Motor — execução real, sempre opt-in
- Capacidade `motor.ativa` nasce **desligada**: sem ela, nada lança Wine/Proton.
- Classificação de desfecho (0/1/2) e assinatura de erro no **vocabulário canônico do acervo**;
  o ciclo de aprendizado fecha sobre execuções verdadeiras.

### Interface — nanoGUI corrigida + funções da nanoUI
- Omnibox na biblioteca, combo de runners detectados no sistema, biblioteca em tabela com ▶ Abrir.
- Botão **"⚡ Analisar & Executar"** assíncrono (QThread — a tela não congela) e checkbox
  "execução real" na aba IA.
- Agente com comandos novos: `motor on|off` e `executar <arquivo> [limite_s]`.

## Verificação
- **58 testes OK** (`python3 -m unittest discover -s nwin/tests`), incluindo motor e interface,
  rodados também a partir da cópia extraída desta zip com Qt offscreen.
- SHA-256 conferido no CI antes de publicar (`SHA256SUMS.txt`).

## Honestidade (inalterada)
- Abstenção honesta da Tríade quando a evidência não basta (`evidencia_insuficiente`,
  `entropia_alta`, `conflito_memoria`, `falha_sistemica`, `falha_interna_programa`).
- A execução real continua **opt-in**: `motor.ativa` desligada por padrão; o checkbox e o
  comando `executar` exigem que você a ligue na sessão.
