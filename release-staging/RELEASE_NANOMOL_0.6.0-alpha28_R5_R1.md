# NanoMol 0.6.0-alpha28 — R5/R1 (pré-lançamento)

**Estado:** candidata experimental. Não é versão estável e não cria alpha29.  
**Identidade interna:** 0.6.0-alpha28.  
**Revisão:** R5/R1.  
**Data:** 14/12/2026.

## Destaques

- Contrato versionado de eventos empíricos e proveniência.
- Persistência do Livro de Fatos na conexão SQLite do Cristalizador Molecular.
- Feedback ligado aos caminhos selecionados da GUI clássica, Nova UI, CLI e contorno.
- Projeção reconstruível de cristais causais, com promoção condicionada a duas fontes independentes e ausência de refutação.
- Correção de condição de corrida SSE e otimização SQL indexada.

## Validação desta revisão

181 testes selecionados executados: **180 aprovados, 1 ignorado, zero falhas e zero ResourceWarnings**. O mesmo conjunto foi repetido a partir da extração do ZIP limpo; `compileall` também passou. O teste ignorado depende de PDF de referência ausente.

A suíte de 1.508 casos registrada historicamente na R4 não foi reexecutada integralmente sobre R5/R1. Portanto, a homologação integral desta revisão permanece pendente.

## Limitações conhecidas

- Pulso orbital ainda sem integração demonstrada no runtime principal.
- Modelos de curas e pesos energéticos continuam em armazenamento separado.
- Sem homologação gráfica em computador de destino, execução de jogos Wine/Proton ou teste de GPU nesta revisão.
- A independência de fontes usa uma política conservadora por grupo de origem; não prova independência experimental em todos os contextos.

## Integridade

- Arquivo: `NanoMol-0.6.0-alpha28-R5-R1-candidate.zip`
- Tamanho: 1777936 bytes
- SHA-256: `3aeb66e89212f7cee7aec7a512d3f9f7ab337a390ec180b9aaf942ebb2270ff0`

Use o arquivo `.sha256` anexado para conferir a integridade após o download.
