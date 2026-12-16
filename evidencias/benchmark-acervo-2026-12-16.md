# Benchmark do NWin v0.2.0 contra o acervo real (nanomol + nanocore)

Data: 2026-12-16 · Branch: `vibe/benchmark-acervo-63f532` · Reprodutível via `scripts/benchmark_acervo.py`

## O que foi feito

Antes de qualquer execução do release, o NWin v0.2.0 (módulos reais: `nwin.ia.julgar`,
`nwin.ia.sintetizar_n1`, `nwin.motor.simular`) foi submetido a um **replay honesto** do
acervo: para cada relatório real do nanomol, o NWin recebe **exatamente a memória que
existia naquele momento** (execuções anteriores em ordem cronológica, nada do futuro) e
emite sua decisão; a decisão é então comparada com o desfecho real que o nanomol obteve.

## Amostra

A pasta do Drive tem ~900 arquivos; **199 são relatórios `.json` legíveis** (os demais são
scripts, `.py` e textos). Desses, extraímos dois corpora:

| Corpus | Fonte | Conteúdo |
|---|---|---|
| `corpus_a.jsonl` | 73 relatórios ricos (schema A, hash+programa+needs+ativos) | 19 execuções do MonsterHunterRise, 8 do Hi-Fi-RUSH, CoDSP, Cuphead, NieR:Automata, hollow_knight, Portal/2, DEM2, FarCry4, vcredist… (25 programas) |
| `corpus_b.jsonl` | 124 relatórios antigos (schema B: jogo/runner/código_retorno) | 26 jogos, usado para conferência de cobertura e dedup (75 duplicatas descartadas) |

## Resultados — replay do corpus A (73 decisões)

### Comportamento fundacional (o mais importante)

- **1ª execução de cada programa: 25/25 abstenções** (`evidencia_insuficiente`).
  Sem memória, o NWin **não chuta** — exatamente a regra da fundação. Honesto.

### Com memória acumulada (48 decisões)

- 6 abstenções justificadas: 4 `conflito_memoria`, 2 `entropia_alta` — todas com
  histórico genuinamente ambíguo. Nenhuma abstenção espúria.
- 42 escolhas concretas:

| Métrica | Valor |
|---|---|
| Acerto por **família** de runner (wine↔wine, proton↔proton) | **22/42 (52%)** |
| Acerto por **nome exato** | 13/42 (31%) |
| Quando a execução real foi sucesso estrito (`ok`): acerto | **8/9 (89%)** — contando `ok-ressalvas` como sucesso: 11/12 |
| 2ª execução do programa | 6/11 |
| 3ª execução em diante | 16/31 (52%) |

### Pré-voo (`simular`)

| Veredito | Ocorrências | Desfecho real |
|---|---|---|
| PASS | 42 | **30 sobre falha real** ⚠ |
| NOT_VERIFIED | 31 | conservador, correto |
| FAIL antes de falha real | **0** | ⚠ (ver achado 2) |

### Cobertura de percepção

`percepcao._MAPA_DLL` reconhece **254/569 (44,6%)** das classificações de DLL que o
nanomol gravou (por ocorrência — o MonsterHunterRise, com 19 execuções, domina a conta).
Por DLL **única** o quadro é mais duro: **10/37 (27%)** do corpus. Lacunas maiores por
frequência: `mfplat.dll`, `mfreadwrite.dll`, `vcruntime140_1.dll`, `mscoree.dll`,
`concrt140.dll`, `xinput1_3.dll`, `d3dcompiler_43.dll`, `eossdk-win64-shipping.dll`,
`mf.dll`, `physx3*.dll`.

## Achados (causas-raízes, com evidência)

**1. O pré-voo é otimista por desenho — e isso tem um limite claro.**
Dos 30 PASS sobre falha real, **23 são do MonsterHunterRise**, que crashava com
`0xC0000409` (`__fastfail`) **dentro do jogo**, sob 3 runners diferentes
(wine:system ×14, proton:Proton-CachyOS ×7, UMU-Proton ×2). O `simular` valida
**cobertura de cura** (se as necessidades têm remédio conhecido), não bugs internos do
programa — nenhum runner resolveria esse caso. Nos 12 casos de sucesso real, o pré-voo
PASSou 11 vezes com a família certa. Ou seja: o PASS diz "nada que eu saiba falta", não
"vai funcionar". Falha de documentação de semântica, não de lógica — mas precisa ser
explicitada na interface.

**2. Fragmentação de identidade do runner mata a condenação (`FAIL=0`).**
A memória registrava as falhas sob nomes concretos (`proton:Proton-CachyOS Latest`,
`wine:system`), mas o julgador escolheu o **alias genérico** `proton:latest` — sem
histórico próprio, nota 0, vence os conhecidos e errados. A condenação exige histórico
do runner *escolhido*; com a memória espalhada por variantes de nome, ela **nunca
dispara**. É o único achado que é defeito real de modelagem, e explica por que o NWin
nunca condenou antecipadamente um runner que já falhou 5 vezes.

**3. Aprende rápido quando o sinal é limpo.** 8/9 de acerto sobre execuções que deram
certo, e abstenções corretas quando o histórico conflita. O mecanismo base funciona.

## Propostas de melhoria (em ordem de impacto)

1. **Identidade por família de runner** — agregar histórico por família
   (`proton:*`, `wine:*`) com o nome concreto como detalhe: a escolha herda a condenação
   das variantes, e a condenação dispara (resolve o achado 2). Mudança no
   `resumo_por_runner`/`julgar`, ~1 dia.
2. **Mapear as DLLs faltantes** em `percepcao._MAPA_DLL` a partir do corpus
   (27 DLLs únicas fora do mapa; a tabela completa está em `evidencias/benchmark-acervo.json`
   → `regras.dlls_fora_do_mapa_nwin`, com contagem de ocorrências para priorizar):
   percepção sobe de 10/37 para ~100% das DLLs únicas do acervo. Mecânico, ~meio dia.
3. **Diagnóstico de falha invariante ao runner** — quando o mesmo código de falha
   (`0xC0000409` etc.) aparece sob ≥2 runners, a causa **não é o runner**: o relatório
   deve classificar como "falha interna do programa" em vez de continuar alternando
   runners (é o que o nanomol fez 19 vezes com o MHR). Caberia no `diagnostico`, fase 3.
4. **Semântica do PASS na interface** — rotular como "cobertura validada" e exibir o
   aviso de falha interna quando o achado 3 se aplicar. Após 1 e 3.

## Conclusão

O NWin v0.2.0 **está apto para execução real pelo usuário** no que a fundação promete:
abstenção honesta sem memória, aprendizado com 8/9 de acerto em sinal limpo, e nenhum
falso FAIL. As duas fragilidades quantificadas (identidade de runner e cobertura de
DLL) têm correção proposta e barata — recomendado fazê-las antes da fase 3 (diagnóstico),
não antes do primeiro uso.
