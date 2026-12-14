# NanoMol 0.6.0-alpha28 — revisão R5/R1

**Data:** 14/12/2026  
**Identidade do produto:** `0.6.0-alpha28` (preservada)  
**Revisão:** `R5/R1`  
**Estágio:** candidata experimental de pré-lançamento; não é alpha29 nem versão estável.

## Objetivo

Integrar incrementalmente o feedback empírico, o Livro de Fatos e os cristais causais, preservando a alpha28/R4 e evitando uma nova reescrita.

## Entregas desta revisão

1. Contrato versionado `EventoEmpirico v1`: identidade determinística, fonte e chave de independência separadas, proveniência e desfechos `success`, `failure`, `partial` e `unknown`.
2. Persistência do Livro de Fatos na conexão e no banco SQLite já pertencentes ao `CristalizadorMolecular`, com migração versionada e rollback.
3. Serviço de aplicação de feedback conectado aos caminhos selecionados da GUI clássica, Nova UI, CLI e contorno.
4. Vereditos humanos registrados como eventos próprios, sem convertê-los automaticamente em prova de sucesso de uma reparação específica.
5. Projeção reconstruível de cristais causais. Uma solução só é transferível com duas fontes independentes e sem evidência refutadora.
6. JSON histórico mantido como compatibilidade de leitura; falha de SQLite não ativa silenciosamente o prior legado.
7. Correção da condição de corrida SSE: cliente inscrito antes do envio dos cabeçalhos.
8. Consulta SQL indexada para localizar falhas anteriores da mesma reparação.
9. Revisão cruzada de identidade, concorrência, rollback, caminhos Windows e metadados de versão.

## Validação

181 executados: 180 aprovados, 1 ignorado, 0 falhas, 0 ResourceWarning; compileall aprovado. A suíte integral de 1.508 casos permanece pendente.

O teste ignorado depende de PDFs de referência ausentes no ambiente. A mesma seleção de quatro lotes foi repetida após extrair o ZIP candidato limpo. Ambiente: Linux x86_64, Python 3.13.5 e SQLite 3.46.1.

A suíte completa de 1.508 casos catalogada no inventário R4 não foi concluída nesta rodada. Os resultados não são uma homologação integral.

## Desempenho medido

No benchmark sintético do caminho de inserção de eventos, a mediana caiu 27,3% com 25 eventos e 33,2% com 50 eventos após a consulta SQL indexada. Com 10 eventos houve variação de +4,2% (mais lento). O snapshot completo do Livro ainda é o custo crescente dominante. Não se declara ganho global do NanoMol.

## Limitações remanescentes

- Pulso orbital ainda sem chamada comprovada no runtime principal.
- `curas_aprendidas.json` e `energia_pesos.json` continuam como modelos separados.
- Não há vínculo universal de todo artefato de cristalizador a fatos/eventos.
- A chave de independência por host é uma política conservadora, não prova universal de independência experimental.
- A nota livre do veredito humano é texto do operador e não tem sanitização automática de caminhos nesta revisão.
- Nenhuma execução real de jogo Wine/Proton, validação de GPU ou homologação de GUI em computador de destino foi realizada.
- CI Rust/C-ABI foi validado no PR #4; o Rust core não foi alterado na R1 e esse CI não foi reexecutado nesta rodada.

## Integridade do pacote

- Arquivo: `NanoMol-0.6.0-alpha28-R5-R1-candidate.zip`
- Tamanho: 1777936 bytes
- SHA-256: `3aeb66e89212f7cee7aec7a512d3f9f7ab337a390ec180b9aaf942ebb2270ff0`
- 614 entradas ZIP; teste de integridade do arquivo aprovado.
- O pacote exclui cache Python, bytecode, diretórios de dados de runtime e bancos SQLite locais.

A página GitHub Releases ainda não contém esse anexo. Este documento registra uma candidata preparada localmente; a criação da Release e o upload binário precisam ser concluídos separadamente.

## Referências

- [Auditoria de arquitetura molecular](ALPHA28_AUDITORIA_ARQUITETURA_MOLECULAR_E_COGNITIVA.md)
- [R5 — Livro de Fatos](ALPHA28_R5_LIVRO_DE_FATOS.md)
- [R5 — ciclo de vida SQLite](ALPHA28_R5_SQLITE_CICLO_VIDA.md)
- [Plano de consolidação R5](../../planos/PLANO_R5_CONSOLIDACAO.md)
