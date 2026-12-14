<h1 align="center">NanoMol</h1>

<p align="center">
  <strong>Uma plataforma modular para análise, compreensão e evolução de sistemas digitais.</strong>
</p>

## O que é o NanoMol?

O **NanoMol** é um projeto de software que reúne ferramentas de análise, raciocínio e aprendizado em uma arquitetura inspirada em sistemas atômicos e moleculares.

A ideia é dividir tarefas complexas em partes menores, permitir que essas partes troquem informações e combinar seus resultados para compreender problemas, propor soluções e registrar o que foi aprendido.

O projeto reúne duas linhas complementares: o **NanoCore**, responsável por analisar programas, ambiente e execução; e os componentes **atômicos e moleculares**, que trabalham com estruturas, relações, conhecimento, diagnóstico e síntese. A alpha28 é a base em que essa integração está sendo desenvolvida.

## Para que serve?

O NanoMol está sendo desenvolvido para pessoas que trabalham com software, sistemas Linux, pesquisa e experimentação computacional. Seu objetivo é ajudar a:

- **Analisar programas:** identificar componentes, dependências, estrutura e requisitos.
- **Compreender problemas:** relacionar informações e evidências para investigar possíveis causas.
- **Planejar soluções:** organizar ações e apresentar propostas antes de qualquer alteração.
- **Aprender com resultados:** registrar experiências, avaliar desfechos e reutilizar conhecimento.
- **Integrar ferramentas:** conectar módulos Python e Rust em uma estrutura única.
- **Evoluir com segurança:** testar mudanças, comparar resultados e preservar o histórico.

O foco atual inclui a análise e a execução assistida de programas Windows em Linux, além da evolução dos mecanismos de modelagem, diagnóstico e aprendizado. O projeto ainda está em desenvolvimento; nem todas as funções estão prontas ou validadas em um computador de uso real.

## Como o projeto funciona?

Em termos simples, o fluxo pretendido é:

1. **Observar:** receber um programa, dados ou uma tarefa.
2. **Analisar:** identificar sua estrutura, necessidades e contexto.
3. **Relacionar:** cruzar informações entre os módulos.
4. **Propor:** apresentar um diagnóstico ou uma solução possível.
5. **Avaliar:** verificar o resultado e registrar o que aconteceu.
6. **Aprender:** usar evidências anteriores para melhorar análises futuras.

As decisões importantes devem ser rastreáveis. O sistema não deve confundir uma hipótese com um fato nem aplicar mudanças relevantes sem autorização.

## Baixar e acompanhar atualizações

As versões publicadas do NanoMol devem ficar reunidas em um único lugar, com identificação, notas de atualização e arquivos para download.

- **[Abrir downloads e versões](DOWNLOADS.md)** — explica como encontrar o pacote certo.
- **[Ver todas as publicações no GitHub](https://github.com/Glauber73/NWin/releases)** — página central de versões e arquivos anexos.
- **[Consultar o histórico de versões](VERSOES.md)** — registro organizado das publicações e seu estado.

Cada atualização distribuível terá sua própria publicação, com número ou identificador de versão, resumo do que mudou e os arquivos correspondentes. Versões experimentais também poderão ser publicadas e baixadas; serão identificadas como pré-lançamentos, sem serem confundidas com versões estáveis.

## Como o projeto está organizado?

A estrutura foi separada para que cada parte tenha uma função clara:

| Área | O que você encontra |
|---|---|
| **Código** | Núcleo do NanoMol, ferramentas, interface e módulos de apoio. |
| **Documentação** | Explicações, orientações de uso e descrição das funções. |
| **Testes** | Verificações para encontrar erros e evitar regressões. |
| **Decisões e experimentos** | Motivos das escolhas técnicas e resultados de experiências. |
| **Histórico** | Registro das mudanças e das versões do projeto. |
| **Integração nativa** | Componentes Rust e comunicação com Python. |

A documentação técnica detalhada fica separada da apresentação geral. Assim, quem chega agora pode entender a proposta sem precisar conhecer siglas, nomes internos ou etapas anteriores.

## Versões e lançador

Todas as publicações distribuíveis terão uma entrada própria no histórico de versões. Isso inclui versões experimentais, candidatas e estáveis, sempre com seu estado indicado.

O **lançador**, porém, terá um critério mais restrito: somente versões estáveis numeradas no formato **MAJOR.MINOR.PATCH** — por exemplo, `1.0.0` — poderão aparecer como opções normais de uso. Alpha, beta, RC, snapshots e revisões de auditoria podem ser encontrados no histórico e na página de publicações, mas não serão promovidos automaticamente a opções do lançador.

Consulte [Versões](VERSOES.md) para conhecer a regra completa.

## Candidata de desenvolvimento atual

A revisão experimental **0.6.0-alpha28 R5/R1** foi preparada como candidata de pré-lançamento. Ela integra feedback empírico, persistência do Livro de Fatos e cristais causais, com 180 testes selecionados aprovados e um ignorado. A suíte integral e a validação em computador de destino permanecem pendentes. Consulte o [registro R5/R1](laboratorio/auditorias/NanoMol/ALPHA28_R5_R1.md) e o [histórico de versões](VERSOES.md).

## Estado do desenvolvimento

A base atual de desenvolvimento é a **alpha28**, preservada com suas revisões de auditoria. Ela ainda não é uma versão estável para lançamento.

O trabalho está concentrado em três objetivos:

- **Confiabilidade:** corrigir pontos frágeis e fortalecer os testes.
- **Capacidades:** conectar análise, aprendizado, diagnóstico e reparação.
- **Eficiência:** medir e reduzir o custo de processamento e comunicação entre módulos.

Para quem deseja acompanhar os detalhes, consulte o [estado técnico atual](laboratorio/ESTADO-ATUAL.md) e o [índice da documentação](laboratorio/README.md).

---

<p align="center">
  <sub>NanoMol — compreender, conectar, testar e evoluir.</sub>
</p>
