# NWin v0.2.0-fase2 — Interface Qt nativa

## O que é
A mesma fundação da v0.1.0 (M0: análise estática → Dicionário → Tríade → síntese N1 → simulação pré-voo → relatório → aprendizado), agora com a **interface reescrita em PyQt6 nativo**, destilada da Nova Interface (nanoUI) do acervo — **sem QtWebEngine, sem navegador, sem servidor HTTP local**.

## Novidades
- **GUI Qt (`nwin/interface/qt_app.py`)**: sidebar com LED de estado, 5 abas da fundação
  (Log de Execução · IA · CLI/Agente · Biblioteca · Relatórios), 6 temas do acervo
  (Estrelar, Noite, Escuro, Verde, Pastel, Claro), QSS nativo, fontes resolvidas via
  `QFontDatabase` (a lição do hotfix da v0.1.0 — nunca tupla de fallback), atalhos Ctrl+1..5,
  chat do Agente embutido, rodapé com a base ativa.
- **CLI corrigido**: `./iniciar-nwin.sh` sem subcomando imprime a ajuda e sai 0
  (antes: `the following arguments are required: cmd`).
- **Fallback honesto**: sem PyQt6, `iniciar-nwin-gui.sh` usa a GUI Tkinter da v0.1.0 automaticamente.
- Dependência nova, opcional: `pip install PyQt6`. Todo o resto continua 100% stdlib.

## Verificação
- 26 testes OK (`python3 -m unittest discover -s nwin/tests`), incluindo smoke da GUI Qt offscreen.
- SHA-256 conferido no CI antes de publicar.

## Honestidade (inalterada)
- `execution_performed: false` na análise; abstenção honesta da Tríade quando a evidência não basta.
- `motor.ativa` permanece desligada — nada executa Wine/Proton ainda (Horizonte H2).
