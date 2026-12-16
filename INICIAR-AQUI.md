# NWin v0.2.0-fase2 — Iniciar aqui

Requisitos: Python 3.10+. A GUI nova usa **PyQt6 nativo** (`pip install PyQt6`) — sem navegador,
sem QtWebEngine, sem HTTP local. Sem PyQt6, a GUI cai automaticamente para Tkinter (`python3-tk`).

## Executar

    ./iniciar-nwin-gui.sh                 # GUI Qt (abas Log · IA · Agente · Biblioteca · Relatórios; 6 temas)
    ./iniciar-nwin.sh                     # CLI: mostra a ajuda
    ./iniciar-nwin.sh analisar jogo.exe   # CLI: análise estática
    ./iniciar-nwin.sh julgar  jogo.exe    # CLI: síntese N1 com confiança H(P)
    ./iniciar-nwin.sh ciclo   jogo.exe 2 proton:latest   # fecha o ciclo: relatório + aprendizado
    ./iniciar-nwin.sh estado  jogo.exe    # estado do Dicionário

Tudo que o projeto cria fica em `$PROJETO_HOME` (padrão: `~/NWin`): `base/`, `relatorios/`, `aprendizado/`.

## O que executa de verdade nesta versão
- Análise estática PE (nunca executa o alvo), Dicionário de Necessidades, Tríade completa
  (percepção, caderno, julgador com abstenção honesta e H(P)), simulação pré-voo (PASS/FAIL/NOT_VERIFIED),
  relatório obrigatório e aprendizado que melhora a síntese seguinte. GUI Qt, GUI Tk e CLI sobre os mesmos serviços.

## Novo nesta versão (0.2.0)
- **Interface Qt nativa** destilada da Nova Interface do acervo: sidebar com LED de estado, temas
  Estrelar/Noite/Escuro/Verde/Pastel/Claro, atalhos Ctrl+1..5, chat do Agente embutido.
- CLI sem subcomando mostra a ajuda (não falha mais).

## O que permanece desativado (por design, honestidade)
- Execução real de jogos/programas: a capacidade `motor.ativa` está desligada — o Motor planeja,
  simula e verifica, mas não lança Wine/Proton ainda. O caminho é o Horizonte H2 da fundação.

Documentação completa: `DOCUMENTO_DE_FUNDACAO.md` e `nwin/README.md`.
