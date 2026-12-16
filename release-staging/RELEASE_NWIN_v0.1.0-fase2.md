# NWin v0.1.0-fase2

Primeiro lançamento do projeto novo: fundação + marco M0 + Fase 2 (simulação pré-voo).

## Como usar (descompacte e rode)
```bash
./iniciar-nwin-gui.sh                  # interface gráfica pura (Tkinter, sem navegador)
./iniciar-nwin.sh analisar jogo.exe    # análise estática (nunca executa o alvo)
./iniciar-nwin.sh julgar  jogo.exe     # síntese N1 com confiança H(P) e pré-voo
./iniciar-nwin.sh ciclo   jogo.exe 2 proton:latest   # relatório obrigatório + aprendizado
./iniciar-nwin.sh estado  jogo.exe     # estado do Dicionário
```
Requisitos: Python 3.10+ e a stdlib — **nada para instalar** (GUI: pacote `python3-tk`).

## O que executa de verdade
- Análise estática PE própria (MZ/PE32+/PE32, imports) com degradação honesta em binário malformado
- Dicionário de Necessidades com estados de evidência obrigatórios
- Tríade completa: percepção → caderno (peso logarítmico + decaimento) → julgador com **abstenção honesta** (`evidencia_insuficiente`, `conflito_memoria`, `entropia_alta`) e confiança **H(P)** → DSL de átomos
- **Simulação pré-voo** no Motor: `PASS / FAIL / NOT_VERIFIED`, condenação de runner pela memória, necessidades sem cura listadas
- Relatório obrigatório (`relatorio/v1`) append-only + aprendizado que melhora a síntese seguinte
- Interface Tkinter (abas Log · IA · CLI/Agente · Biblioteca · Relatórios) e CLI sobre os mesmos serviços

## O que permanece desativado (por design)
- **Execução real de jogos**: capacidade `motor.ativa` desligada — o Motor planeja, simula e verifica, mas não lança Wine/Proton nesta versão (Horizonte H2 da fundação).

## Verificação
- `python3 -m unittest discover -s nwin/tests` → 24 testes OK (executado no CI antes de publicar)
- Commit `5b5a840` · 0 dependências fora da stdlib · SHA-256 conferido no CI

## Correção (republicação)
- **Interface**: o Tkinter não aceita tupla de fallback como família de fonte (`expected integer but got "Helvetica"` no Python 3.14/Linux). As famílias agora são resolvidas em tempo de execução via `tkinter.font.families()` — cada `font=` recebe exatamente uma família. Afetava todas as abas da GUI.
- **Impacto**: apenas `nwin/interface/tk_app.py` mudou. Nenhum teste, contrato ou comportamento do núcleo foi alterado.
