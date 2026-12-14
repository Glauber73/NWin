# Documentação do NanoMol

Esta área reúne as informações necessárias para entender como o NanoMol está sendo construído, acompanhar seu desenvolvimento e consultar os detalhes técnicos quando necessário.

Não é preciso ler tudo para começar. A página principal apresenta o projeto; aqui ficam os documentos de apoio.

## Por onde começar

1. [Estado atual](ESTADO-ATUAL.md) — situação da base, resultados recentes e pendências reais.
2. [Plano R5](planos/PLANO_R5_CONSOLIDACAO.md) — próxima etapa de correção, integração, validação nativa e desempenho.
3. [Correção SQLite R5](auditorias/NanoMol/ALPHA28_R5_SQLITE_CICLO_VIDA.md) — causa do vazamento, correção de persistência e 71 testes focados.
4. [Análise do Livro de Fatos](auditorias/NanoMol/ALPHA28_R5_LIVRO_DE_FATOS.md) — estado real da integração e contrato proposto.

5. [Plano de testes da alpha28](auditorias/NanoMol/PLANO_MESTRE_TESTES_ALPHA28.md) — como a base é validada.
6. [Auditoria R4](auditorias/NanoMol/ALPHA28_R4.md) — alterações, resultados e limitações da revisão.
7. [Manifesto de integridade](auditorias/NanoMol/NanoMol_alpha28_auditoria_fundacao_R4_SHA256SUMS.md) — identificação dos arquivos por hash.

## Nova auditoria: arquitetura molecular e pesquisa

- [Auditoria arquitetural e cognitiva da alpha28](auditorias/NanoMol/ALPHA28_AUDITORIA_ARQUITETURA_MOLECULAR_E_COGNITIVA.md) — inventário dos sistemas atômicos/moleculares, aprendizagem, Livro de Fatos, cristais, limites das analogias físico-químicas e arquitetura integrada proposta.
- [Plano de desenvolvimento e pesquisa da arquitetura molecular](planos/PLANO_DESENVOLVIMENTO_E_PESQUISA_ARQUITETURA_MOLECULAR.md) — frentes de correção, integração, ciclo cognitivo, pesquisa científica, experimentos, fases e critérios de avanço.

## Revisão R5/R1 e protótipos 0.7.x

- [Candidata alpha28 R5/R1](auditorias/NanoMol/ALPHA28_R5_R1.md) — entregas, testes, desempenho, SHA-256 e limitações da candidata.
- [Catálogo dos protótipos 0.7.x](auditorias/NanoMol/PROTOTIPOS_07X_CATALOGO.md) — identificação separada de alpha2 e alpha3, com hashes e escopo de validação.
- [Snapshot técnico R5/R1](snapshots/NanoMol-alpha28-R5-R1/README.md) — manifesto do pacote candidato e identidade do artefato.

## Organização dos arquivos

| Pasta | Conteúdo |
|---|---|
| `auditorias/` | Relatórios de análise e validação, organizados por projeto e versão. |
| `decisoes/` | Decisões técnicas e justificativas. |
| `experimentos/` | Testes controlados, hipóteses e medições. |
| `planos/` | Planos de desenvolvimento e critérios de avanço. |
| `registros/` | Histórico de atividades, ocorrências e marcos. |
| `modelos/` | Modelos para relatórios e registros. |
| `snapshots/` | Cópias identificadas de componentes preservados. |

## Como ler os resultados

Os registros distinguem claramente:

- **PASS:** verificação concluída com sucesso.
- **FAIL:** verificação executada e reprovada.
- **SKIP:** teste não executado por uma condição registrada.
- **BLOCKED:** não foi possível prosseguir por um bloqueio.
- **NOT RUN:** ainda não foi executado.

Um teste ignorado não é considerado aprovado. Uma simulação também não substitui a validação no ambiente real.

## Etapas de validação

O desenvolvimento usa três ambientes complementares:

1. **Análise do código:** revisão, inspeção estática, integridade dos arquivos e preparação de testes.
2. **Testes automatizados:** execução de testes e compilações em ambiente controlado.
3. **Computador de uso real:** verificação de interface gráfica, drivers, GPU, runtimes e comportamento dependente do hardware.

Cada etapa responde a perguntas diferentes. Os resultados devem indicar onde e como foram obtidos.

## Princípios de desenvolvimento

- Preservar as versões originais e seu histórico.
- Fazer alterações pequenas e verificáveis.
- Separar diagnóstico, proposta e aplicação de mudanças.
- Registrar a origem e a confiança das informações.
- Não tratar hipótese como fato comprovado.
- Não executar alterações relevantes sem autorização.

Volte à [apresentação do NanoMol](../README.md).
