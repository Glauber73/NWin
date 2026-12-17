# NWin v0.3.0 — Iniciar aqui

Requisitos: Python 3.10+. A GUI usa **PyQt6 nativo** (`pip install PyQt6`) — sem navegador,
sem QtWebEngine, sem HTTP local. Sem PyQt6, a GUI cai automaticamente para Tkinter (`python3-tk`).

## Executar

    ./iniciar-nwin-gui.sh                 # GUI Qt (omnibox, biblioteca, agente; 6 temas)
    ./iniciar-nwin.sh                     # CLI: mostra a ajuda
    ./iniciar-nwin.sh analisar jogo.exe   # CLI: análise estática
    ./iniciar-nwin.sh julgar  jogo.exe    # CLI: síntese N1 com confiança H(P)
    ./iniciar-nwin.sh ciclo   jogo.exe --desfecho 2 --runner proton:latest
    ./iniciar-nwin.sh estado  jogo.exe    # estado do Dicionário

Tudo que o projeto cria fica em `$PROJETO_HOME` (padrão: `~/NWin`): `base/`, `relatorios/`, `aprendizado/`.

## O que executa de verdade nesta versão
- Análise estática PE (nunca executa o alvo), Dicionário de Necessidades, Tríade completa
  (percepção com 46 regras derivadas do acervo, caderno, julgador com abstenção honesta e `H(P)`),
  simulação pré-voo (PASS/FAIL/NOT_VERIFIED), relatório obrigatório e aprendizado que melhora
  a síntese seguinte. GUI Qt, GUI Tk e CLI sobre os mesmos serviços.

## Novo nesta versão (0.3.0)
- **IA destilada do acervo**: famílias de runner `proton:*`/`wine:*` (só se decide a família,
  nunca a versão), condenação de runner por falha sistêmica e diagnóstico de falha interna do
  programa — 91% de precisão no replay de 466 relatórios reais.
- **Motor de execução real (opt-in)**: classificação de desfecho e assinatura no vocabulário do
  acervo; o ciclo de aprendizado fecha sobre execuções verdadeiras.
- **Interface nanoGUI + nanoUI**: omnibox na biblioteca, combo de runners detectados,
  botão "⚡ Analisar & Executar" assíncrono (QThread, sem congelar a tela), checkbox
  "execução real", biblioteca em tabela com ▶ Abrir.
- **Agente com novos comandos** (chat da GUI ou CLI): `motor on|off` liga/desliga a execução
  real da sessão; `executar <arquivo> [limite_s]` roda de verdade — e responde com o veredito.

## O que permanece por design (honestidade)
- A execução real é **sempre opt-in**: `motor.ativa` nasce desligada; nada lança Wine/Proton
  sem você pedir. Sem a capacidade ativa, `executar` é recusado com aviso claro.
- Abstenção honesta: na 1ª execução de um programa desconhecido, o julgador se abstém
  (`evidencia_insuficiente`) em vez de inventar uma base.

Documentação completa: `DOCUMENTO_DE_FUNDACAO.md` e `nwin/README.md`.
