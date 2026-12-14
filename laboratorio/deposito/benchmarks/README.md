# Benchmarks

Esta pasta reúne medições de desempenho. Cada ensaio deve preservar o comando utilizado, ambiente, arquivos analisados, resultados brutos e limitações.

## Registro inicial — Hi-Fi RUSH

Origem: saída de terminal fornecida durante a validação de campo em 2026-12-14. O JSON de perfil foi salvo localmente em `/tmp/nanomol-perfil.json`; ele não foi anexado ao repositório nesta inclusão.

Resumo informado:

- Diretório analisado: `/run/media/glop/FC78C63578C5EE88/Hi-Fi RUSH`
- Python: 3.14.4
- Sistema: Linux x86_64, kernel 7.0.0-43-generic
- Executáveis encontrados/analisados: 2/2
- Volume total: 70.950.400 bytes (67,66 MiB)
- Tempo total: 0,8073 s
- Média: 0,40363 s por executável
- Mediana: 0,40363 s
- Maior tempo: 0,79523 s

| Executável | Tamanho | Tempo | Arquitetura | Entropia |
|---|---:|---:|---|---:|
| `Hibiki/Binaries/Win64/Hi-Fi-RUSH.exe` | 70.752.768 bytes | 0,795231 s | win64 | 7,5574 |
| `Hi-Fi-RUSH.exe` | 197.632 bytes | 0,012025 s | win64 | 6,5347 |

### Perfil informado pelo cProfile

| Função/operação | Tempo acumulado |
|---|---:|
| `pe.analyze` (2 chamadas) | 0,807 s |
| `protection` (2 chamadas) | 0,368 s |
| `_entropia` (2 chamadas) | 0,335 s |
| `_parse` (2 chamadas) | 0,270 s |
| `mmap.find` (1.284 chamadas) | 0,241 s |
| `_thunks` (50 chamadas) | 0,191 s |
| `engine_hints` (2 chamadas) | 0,076 s |

**Interpretação:** entropia e parsing são alvos mensuráveis de otimização. Os tempos internos são acumulados e podem se sobrepor; não devem ser somados como etapas independentes.

### Limitações

- É uma amostra de apenas dois executáveis de uma instalação de jogo.
- O perfil foi executado com hash desativado e sem extração de ícones.
- O resultado mede análise estática PE, não inicialização ou desempenho do jogo em Wine/Proton.
- Entropia elevada é um indício, não prova isolada de empacotamento, DRM ou proteção.
- O JSON original permanece no computador de origem e ainda não está arquivado neste repositório.

Este registro é uma transcrição estruturada dos resultados apresentados pelo usuário, não uma reprodução independente do benchmark.
