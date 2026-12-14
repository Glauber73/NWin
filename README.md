<h1 align="center">NanoMol</h1>

<p align="center">
  <strong>Uma plataforma modular para análise, compreensão e evolução de sistemas digitais.</strong>
</p>

<p align="center">
  <img src="nanocore/data/icone_ui.png" alt="Símbolo original do projeto NanoMol" width="112">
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

O lançador será reservado às versões numeradas e estáveis, identificadas somente no formato **MAJOR.MINOR.PATCH** — por exemplo, `1.0.0`.

Versões de desenvolvimento, identificadores como alpha/beta/RC e revisões de auditoria são importantes para o histórico técnico, mas **não serão apresentadas como opções de lançamento**. Uma versão só entra no lançador depois de cumprir os critérios de validação definidos para uma versão estável.

Consulte [Versões](VERSOES.md) para acompanhar os lançamentos numerados.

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
