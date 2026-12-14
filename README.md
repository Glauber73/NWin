<!--
NWin is the public research workspace. The active product baseline and its
validation status are described in laboratorio/ESTADO-ATUAL.md.
-->
<h1 align="center">NWin</h1>

<p align="center">
  <strong>Laboratório de pesquisa, engenharia e desenvolvimento experimental</strong>
</p>

<p align="center">
  NanoCore · NanoMol · MicroBox / NanoW · NanoOS / miniOS
</p>

> **Identidade visual:** o laboratório mantém a marca original do projeto — o N roxo envolvido pelo escudo. Não criar uma identidade alternativa para o NanoCore/NanoMol. O ícone oficial deve ser reutilizado a partir do arquivo original do projeto, sem redesenho ou substituição.

---

## Sobre este repositório

**NWin é o espaço público de organização e desenvolvimento dos projetos do laboratório.** Aqui ficam a documentação técnica, auditorias, decisões, experimentos, evidências de teste, snapshots selecionados e referências de versões.

O nome **NWin** identifica o repositório no GitHub; não é o nome do produto principal.

A linha de trabalho em foco é **NanoCore / NanoMol**. A etapa atual concentra-se na estabilização da fundação **alpha28**, na integração controlada dos componentes Python e Rust e na validação dos contratos entre módulos.

Este repositório é um laboratório de engenharia, não uma promessa de compatibilidade ou uma distribuição instalável. Os artefatos catalogados na biblioteca nem sempre estão anexados ao GitHub; a ficha de cada item informa o que foi apenas identificado, inspecionado ou efetivamente testado.

## O que estamos desenvolvendo

O objetivo é construir uma plataforma modular, verificável e eficiente. As decisões de arquitetura devem preservar a continuidade entre os módulos, permitir evolução incremental e produzir evidências que possam ser reproduzidas.

### Frentes de desenvolvimento

| Frente | Foco |
|---|---|
| **Correção** | Confiabilidade da execução, sandbox, transporte SSE/HTTP, extração TAR, persistência e rastreabilidade. |
| **Ampliação** | Integração entre indução empírica, Tríade, Livro de Fatos, cristais e ciclo de diagnóstico/reparação. |
| **Desempenho** | Medição e redução de CPU, memória, latência, I/O e custo de comunicação entre componentes. |

As frentes são coordenadas: ampliar capacidades não deve introduzir regressões nem aumentar o custo computacional sem benefício demonstrado.

## Estado atual

A referência de trabalho é **NanoMol alpha28 — revisão de auditoria R4**, preservando a versão original e seu histórico.

A auditoria registrada em 13/12/2026 documenta 1.508 casos descobertos: 1.479 aprovados, 29 ignorados explicitamente e nenhuma falha, erro ou timeout naquela execução. Isso não equivale à homologação completa: Rust nativo, GUI em ambiente gráfico, integração cognitiva ponta a ponta, sandbox em condições de destino e desempenho global ainda têm validações pendentes.

A etapa 4E permanece suspensa até que os gates técnicos sejam cumpridos.

➡️ **[Consultar o estado técnico e as próximas etapas](laboratorio/ESTADO-ATUAL.md)**

## Navegação

| Área | Conteúdo |
|---|---|
| [Laboratório](laboratorio/README.md) | Visão geral, método de trabalho e índice das áreas. |
| [Estado atual](laboratorio/ESTADO-ATUAL.md) | Recapitulação da alpha28, resultados registrados, bloqueios e próximos passos. |
| [Auditorias](laboratorio/auditorias/README.md) | Relatórios técnicos e evidências por versão. |
| [Decisões](laboratorio/decisoes/README.md) | Decisões arquiteturais e seus motivos. |
| [Experimentos](laboratorio/experimentos/README.md) | Hipóteses, procedimentos e medições controladas. |
| [Registros](laboratorio/registros/README.md) | Diário técnico e histórico de eventos. |
| [Modelos](laboratorio/modelos/) | Modelos para auditorias e fichas de artefatos. |
| [Biblioteca](biblioteca/INDICE.md) | Catálogo de projetos, pacotes, protótipos e referências. |
| [Rastreabilidade](VERSOES.md) | Marcos e alterações deste repositório. |
| [Núcleo Rust](rust_core/INTEGRATION_VALIDATION.md) | Contrato e plano de validação da integração Rust/Python. |

## Como trabalhamos

- A branch `main` é preservada como linha pública estável do laboratório.
- Mudanças são preparadas em branches específicas e revisadas antes de integração.
- A versão original, os patches e as revisões derivadas são identificados separadamente.
- Resultados informam ambiente, versão, procedimento, evidência e limitações.
- **PASS**, **FAIL**, **SKIP**, **BLOCKED** e **NOT RUN** não são tratados como equivalentes.
- Nenhuma correção que altere o sistema é aplicada automaticamente sem autorização.
- Benchmarks só são comparados quando versão, ambiente, carga e método estão registrados.

## Visibilidade, publicação e reutilização

Este repositório está configurado como **público**. Qualquer pessoa pode visualizar suas páginas e arquivos, navegar pelo histórico e clonar ou baixar o conteúdo. Isso não concede permissão de escrita: alterações de terceiros dependem das permissões do GitHub e de revisão.

O README é exibido automaticamente na página do repositório. **GitHub Pages é opcional** e serve para publicar um site separado; não é necessário para apresentar o laboratório no GitHub.

Ainda não há uma licença de reutilização definida neste repositório. Até que isso seja deliberado, não presuma autorização para redistribuir ou incorporar código e artefatos. Dados privados, credenciais, logs sensíveis e arquivos sem autorização de publicação não devem ser enviados para cá.

---

<p align="center">
  <sub>Pesquisa com evidência. Engenharia incremental. Evolução mensurável.</sub>
</p>
