# Laboratório NWin

O laboratório é o espaço de trabalho técnico do repositório: organiza desenvolvimento, auditorias, experimentos, evidências e decisões sem confundir protótipos históricos com a base ativa.

> **Linha em foco:** NanoCore / NanoMol — fundação alpha28, revisão R4.  
> **Regra de continuidade:** preservar a referência original e evoluir em branches de trabalho, com testes e rastreabilidade.

## Comece por aqui

1. [Estado atual e recapitulação técnica](ESTADO-ATUAL.md) — onde paramos, o que foi comprovado e o que permanece bloqueado.
2. [Plano mestre de testes alpha28](auditorias/NanoMol/PLANO_MESTRE_TESTES_ALPHA28.md) — estratégia de validação em três ambientes.
3. [Auditoria da fundação R4](auditorias/NanoMol/ALPHA28_R4.md) — mudanças, resultados e limites da revisão.
4. [Manifesto de hashes R4](auditorias/NanoMol/NanoMol_alpha28_auditoria_fundacao_R4_SHA256SUMS.md) — proveniência e integridade.

## Frentes de desenvolvimento

| Frente | Escopo atual |
|---|---|
| **Correção** | Sandbox, contratos de isolamento, SSE/HTTP, TAR, persistência, validação de entradas e rastreabilidade. |
| **Ampliação** | Integração da indução empírica com Tríade, Livro de Fatos, cristais, diagnóstico e reparação. |
| **Desempenho** | Baselines de CPU, memória, latência, I/O, serialização e comunicação entre módulos. |

As três frentes devem evoluir de forma coordenada. Uma ampliação só é aceita quando suas evidências não escondem regressões; uma otimização só é aceita quando mantém a equivalência funcional exigida.

## Organização

- [`auditorias/`](auditorias/README.md) — análise técnica por projeto e versão.
- [`decisoes/`](decisoes/README.md) — decisões arquiteturais no formato ADR.
- [`experimentos/`](experimentos/README.md) — experimentos controlados e medições.
- [`registros/`](registros/README.md) — diário cronológico, incidentes e marcos.
- [`modelos/`](modelos/) — modelos para relatórios e fichas.
- [`snapshots/`](snapshots/) — componentes preservados com proveniência; não representam, isoladamente, um pacote executável.

## Método de validação

Usamos três ambientes, cada um com um limite claro:

1. **Análise assistida:** inspeção estática, revisão de código, hashes, desenho de testes e leitura de evidências.
2. **GitHub Actions:** execução reproduzível de testes, builds, contratos de ABI, integração e benchmarks controlados.
3. **Computador de uso real:** GUI, drivers, GPU, runtimes, Wine/Proton, comportamento e desempenho dependentes do hardware.

Um resultado de um ambiente não substitui o seguinte. Teste ignorado não conta como aprovado e uma simulação não é evidência de compatibilidade real.

## Regras de segurança e integridade

- Não executar binários de terceiros no CI.
- Usar fixtures controladas e diretórios temporários para testes de extração, sandbox e reparação.
- Preservar a alpha28 original e registrar hashes das bases e patches.
- Separar diagnóstico, proposta e aplicação de uma correção.
- Registrar condições e limitações de cada resultado.
- Não incluir segredos, dados pessoais ou arquivos cuja publicação não esteja autorizada.

## Contexto histórico

Protótipos e versões antigas permanecem na biblioteca como referências históricas. Eles podem fornecer ideias ou explicar decisões anteriores, mas **não definem automaticamente a arquitetura ou o estado da linha atual**. A base ativa e seus contratos precisam ser conferidos na documentação alpha28.

---

Volte ao [índice principal do NWin](../README.md).
