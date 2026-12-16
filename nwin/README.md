# NWin — núcleo do projeto novo

> Analisar antes de sintetizar. Evidência antes de confiança. Abstenção antes de invenção.
> O Dicionário é o produto; o código é descartável. Ver `../fundacao/DOCUMENTO_DE_FUNDACAO.md`.

## Módulos (Seção 8 da fundação)

| Pasta | Módulo | Papel |
|---|---|---|
| `nucleo/` | NÚCLEO | Dicionário de Necessidades + coordenação do ciclo |
| `ia/` | IA (Tríade) | Percepção, Caderno, Julgador (abstenção honesta, `H(P)`), DSL de átomos |
| `ferramentas/` | FERRAMENTAS | Parser PE (stdlib pura) + vocabulário canônico de falhas e ruído |
| `armazenamento/` | ARMAZENAMENTO | Base em `$PROJETO_HOME`, escrita atômica, relatórios append-only |
| `motor/` | MOTOR | Plano de execução; execução real é capacidade separada, desativada por padrão |
| `capacidades/` | CAPACIDADES | Registro de extensões opcionais com degradação honesta |
| `interface/` | INTERFACE | CLI (`python -m nwin.interface.cli`) sobre os mesmos serviços |

## Uso

```bash
export PROJETO_HOME=~/NWin

python3 -m nwin.interface.cli analisar jogo.exe
python3 -m nwin.interface.cli julgar  jogo.exe
python3 -m nwin.interface.cli ciclo  jogo.exe --desfecho 2 --runner proton:latest --erros vram-ocupada
python3 -m nwin.interface.cli estado jogo.exe
```

## Testes

```bash
python3 -m unittest discover -s nwin/tests
```

## Estado (marco M0 + fase 2)

- ✅ Análise estática sem executar o alvo (`execution_performed: false`)
- ✅ Necessidades com estado de evidência e confiança obrigatórios
- ✅ Julgador com abstenção honesta (`evidencia_insuficiente`, `conflito_memoria`, `entropia_alta`)
- ✅ Loop fechado: análise → síntese → relatório obrigatório → aprendizado no Dicionário
- ✅ **Fase 2 — Simulação pré-voo** no Motor: veredito `PASS/FAIL/NOT_VERIFIED`, condenação de runner pela memória, necessidades sem cura listadas honestamente
- ✅ **Interface pura, sem navegador** (`nwin/interface/tk_app.py`): Tkinter da stdlib, tema escuro, abas Log · IA · CLI/Agente · Biblioteca · Relatórios; ~0 dependências e início instantâneo (a nanoUI antiga embutia um Chromium via QtWebEngine)
- ✅ **Agente** (`nwin/interface/agente.py`): intérprete único de comandos — a mesma fachada para terminal, aba Agente e futuras superfícies (lei "uma fachada, um catálogo")
- ✅ 24 testes verdes, zero dependências fora da stdlib
- ⬜ Motor com execução real (capacidade `motor.ativa`, desativada)
- ⬜ Observação contínua com vigia em tempo real

```bash
python3 -m nwin.interface.tk_app          # interface gráfica pura
python3 -m nwin.interface.cli analisar jogo.exe
```
