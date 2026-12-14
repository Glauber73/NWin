# NanoMol alpha28 — revisão R5: ciclo de vida SQLite e persistência de radicais

**Base:** alpha28/R4 preservada  
**Revisão:** R5 candidata  
**Data:** 14/12/2026  
**Classificação:** correção incremental em validação; não é release estável.

## Achado principal

A inspeção com `tracemalloc` identificou um vazamento e uma perda silenciosa de aprendizado em `nanocore/atomo_codigo.py`: o caminho de síntese por especificação criava `CristalizadorMolecular(":memory:")`, registrava o radical e descartava imediatamente o objeto. A conexão ficava aberta até a coleta e o banco em memória era perdido; portanto o radical não podia ser reutilizado em uma chamada posterior.

Também havia índices FTS5 criados automaticamente pelo Mini-Gemini sem encerramento explícito. Os objetos que recebiam índices/cristalizadores de fora precisavam continuar respeitando a propriedade do chamador.

## Correção preparada na candidata R5

1. `sintetizar_solucao()` recebe um cristalizador persistente opcional. Só registra o radical quando um proprietário válido foi fornecido; não cria banco descartável.
2. `processar_programacao()` encaminha o cristalizador recebido.
3. O Mini-Gemini encaminha a dependência sem assumir sua propriedade.
4. `NanoCoreBridgeLogic` fornece seu cristalizador persistente apenas para intenções de programação. O `close()` do bridge permanece responsável por fechar a conexão.
5. A resposta da síntese registra se o radical foi efetivamente cristalizado.
6. O índice FTS5 criado automaticamente pela função conversacional é fechado em `finally`; índices fornecidos pelo chamador continuam pertencendo ao chamador.
7. O cache técnico RAG do Mini-Gemini ganhou rotina explícita de fechamento, chamada no encerramento do processo e disponível para limpeza de testes.
8. Fixtures fecham seus próprios cristalizadores e RAGs de forma determinística.

## Testes executados no ZIP candidato

O arquivo candidato foi extraído novamente e testado em Linux x86_64 com Python 3.13.5. Os comandos foram executados com `-W error::ResourceWarning`.

| Grupo | Resultado |
|---|---:|
| Ciclo de radicais v0.2, RAG/estrutura v0.4, síntese/bridge v0.5 e conversa F4 | **23 aprovados** |
| Transporte HTTP/SSE, runners, SQLite concorrente, indução alpha28, síntese autocorretiva, CLI e lacunas v0.7.1/v0.7.2 | **48 aprovados** |
| Total | **71 aprovados; zero falhas; zero ResourceWarnings** |

O teste de programação via bridge confirma que um radical AST aprovado é persistido no cristalizador pertencente ao bridge. Os testes de conversa confirmam que a função não fecha um índice FTS5 pertencente ao chamador.

## Identidade do pacote candidato

- Arquivo: `NanoMol_alpha28_auditoria_fundacao_R5_candidate.zip`
- SHA-256: `57765c70aea58bc92db44e11c81cfeaaf93b702b83ee5eff0cb2e6bd2e68b2b4`
- Base de origem: pacote R4 preservado.
- Arquivos de código/testes alterados: 7.
- O pacote contém o relatório e o manifesto SHA-256 dos arquivos modificados.

## Limites

- A suíte completa de 1.508 casos não foi executada integralmente nesta revisão.
- O Livro de Fatos ainda não está ligado ao runtime principal; esta correção não afirma que o ciclo cognitivo completo esteja concluído.
- Chamadas diretas ao Mini-Gemini sem um cristalizador fornecido podem gerar e validar código, mas não persistem radicais. Isso evita criar um banco efêmero sem proprietário.
- Não houve alteração do sistema operacional, instalação de dependências ou execução de reparações no sistema do usuário.
- A versão interna permanece `0.6.0-alpha.28`; R5 é uma revisão incremental, não uma nova versão pública.

## Próximos passos

1. Executar a suíte completa em lotes com evidências.
2. Mapear o caminho empírico até Tríade, Livro de Fatos, cristais e reparação.
3. Definir contratos de evento/proveniência antes de ligar os componentes.
4. Só então medir o custo do fluxo integrado.
