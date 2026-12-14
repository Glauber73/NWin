# Depósito de evidências — NanoMol

Este diretório preserva evidências de validação, testes de campo, auditorias e desempenho do NanoMol. Os arquivos brutos devem ser mantidos sem edição; correções de identificação devem ser registradas em índices ou notas, nunca disfarçadas como se fossem parte do registro original.

## Estrutura

- `test-results/`: saídas brutas de pytest, JUnit e ambiente.
- `relatorios_campo/`: relatórios de execução e validação em máquinas reais.
- `benchmarks/`: medições de desempenho e perfis de executáveis.
- `integridade/`: manifestos SHA-256 e metadados de proveniência.
- `auditorias_externas/`: auditorias e análises independentes.

## Convenção de nomes

Use `<versao>-<revisao>-<suite>-<AAAAMMDDTHHMMSSZ>/`, por exemplo:

`alpha28-r5-r4-smoke-20261214T170730Z/`

O nome deve identificar a versão/revisão efetivamente testada, não a revisão da pasta de origem nem a revisão anterior.

## Registro histórico: execução de 2026-12-14

O diretório `test-results/r5-r3-20261214T170730Z/` foi preservado com seu nome original para não reescrever a proveniência. Entretanto, o arquivo `environment.txt` registra como raiz executada:

`NanoMol-0.6.0-alpha28-R5-R4-GUI-Test-Isolation`

Portanto, o conteúdo corresponde à candidata **NanoMol 0.6.0-alpha28 R5/R4 — GUI Test Isolation**, apesar do nome R5/R3 do diretório.

Resultado registrado no JUnit: 119 testes, 0 falhas, 0 erros, 1 ignorado; 118 aprovados em 7,545 s. O teste ignorado foi a validação JavaScript dependente de Node, ausente naquele ambiente.

- [Ambiente](test-results/r5-r3-20261214T170730Z/environment.txt)
- [JUnit](test-results/r5-r3-20261214T170730Z/junit.xml)
- [Log pytest](test-results/r5-r3-20261214T170730Z/pytest.log)
- [Motivo do teste ignorado](test-results/r5-r3-20261214T170730Z/node-skip.txt)

## Regras de proveniência

Todo registro novo deve informar, quando aplicável:

1. Versão e revisão exatas do software.
2. Commit SHA ou SHA-256 do pacote testado.
3. Data/hora com fuso ou timestamp UTC.
4. Sistema operacional, kernel, arquitetura e versão do Python.
5. Comando exato e parâmetros.
6. Quantidade de testes aprovados, falhos e ignorados.
7. Dependências ausentes e validações não executadas.
8. Origem dos dados e se o ensaio é sintético ou de campo.

Não classificar teste ignorado como aprovado. Não tratar benchmark sintético como medição de máquina real. Não inferir compatibilidade de jogo apenas a partir da análise estática do executável.
