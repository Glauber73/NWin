# Auditoria da fundação NanoMol alpha28 — revisão R2

**Data:** 13/12/2026  
**Base incremental:** `NanoMol_alpha28_auditoria_fundacao_R1.zip`  
**Escopo:** limites do sandbox, validação de estrutura eletrônica, ponte Python/Rust, revisão estática do núcleo Rust e simulações Linux de isolamento.

## 1. Decisão e limites

A alpha28 foi preservada. A revisão R2 é incremental e não altera a arquitetura central, não ativa integração com a Tríade e não inicia a etapa 4E.

**Não foi possível validar a implementação Rust nativa:** este ambiente não contém `rustc` nem `cargo`. O que foi testado é a camada Python, o contrato `ctypes` usando uma biblioteca C de teste e a viabilidade do isolamento Linux por provas de conceito externas ao produto. Esses resultados não devem ser descritos como compilação Rust ou sandbox de produção.

## 2. Sandbox Python

### Mudanças na revisão

- Mantidos os orçamentos distintos de inicialização (`timeout_inicio_s`) e execução (`timeout_s`).
- Mantida a aplicação de limites `RLIMIT` dentro do worker.
- Adicionados limites configuráveis de payload e saída: `max_bytes_payload` e `max_bytes_saida`, ambos com padrão de 1 MiB.
- A fonte é limitada antes da análise AST; o payload JSON completo também é limitado antes de iniciar o processo.
- A leitura da saída passou a usar blocos, com limite explícito por linha.
- Saída excessiva encerra o worker e retorna `bloqueado_por="saida_excedida"`.
- O worker usa JSON estrito (`allow_nan=False`) para não emitir `NaN` ou infinito como se fossem JSON válidos.
- Os testes cobrem payload excessivo, saída excessiva e retorno não finito.

### Limite de segurança que permanece

A implementação de produção continua sendo subprocesso Python com AST, builtins/imports restritos e `RLIMIT`. `ResultadoSandbox.isolado_os` permanece `False`. Não há, no caminho efetivo do NanoMol, integração de namespaces, `chroot`, seccomp, identidade de usuário separada ou política de rede no kernel. **Não usar este sandbox como fronteira de segurança para código hostil ou de terceiros.**

### Prova de conceito Linux, fora do produto

Foram testados separadamente, neste ambiente:

- namespaces de usuário, montagem e rede;
- raiz temporária `chroot` com `/usr` montado somente para leitura;
- `/tmp` privado em `tmpfs`;
- ausência de `/etc/passwd` do host dentro da raiz restrita;
- `/usr` não gravável e `/tmp` gravável;
- remoção de capacidades e `no_new_privs` via `setpriv`;
- biblioteca C de prova de conceito com `libseccomp`, negando `socket` com `EPERM`.

Esses ensaios demonstram viabilidade técnica no ambiente atual, mas **não constituem integração nem auditoria de um sandbox de produção**. A conectividade de rede não foi validada com uma bateria completa de tentativas de saída; por isso não afirmo que uma política de rede completa esteja comprovada.

## 3. Validador de estrutura eletrônica

Além dos testes já existentes de Pauli, Hund, orbitais duplicados e `m_l` ausente:

- `m_l` malformado (inclusive valor não hashable) agora gera erro de validação em vez de provocar exceção interna;
- a validação compara a ocupação com as configurações fundamentais geradas pelo próprio escopo do módulo: Aufbau e exceções explícitas de Cr/Cu;
- uma ocupação eletronicamente possível, mas correspondente a estado excitado, é rejeitada porque a API declara representar configuração fundamental aproximada.

Esse critério é deliberadamente limitado ao MVP: átomos neutros, Z=1..36, Aufbau e as exceções implementadas. Não é validador geral de estados excitados, íons, espectros ou configurações de todos os elementos.

## 4. Ponte Python/Rust

A ponte Python agora representa capacidades por símbolo exportado e escolhe o backend por operação:

- bibliotecas sem símbolos reconhecidos são rejeitadas;
- bibliotecas parciais não são tratadas como completas;
- cada operação usa Rust somente quando seu símbolo existe; caso contrário, usa o fallback Python;
- `capacidades()` e `motor_nome(operacao)` expõem o backend efetivo.

Foi compilada uma biblioteca **C de teste** e exercitada via `ctypes`. O teste agora compila com `-Wall -Wextra -Werror`. Isso valida assinaturas, tipos, argumentos e marshaling do lado Python; **não valida o código Rust**.

## 5. Revisão estática de `rust_core`

Sem compilador disponível, a revisão foi estática. Foram observados pontos que precisam de uma etapa nativa própria:

1. Não há testes unitários Rust (`#[cfg(test)]`) no código inspecionado.
2. A ABI não exporta um identificador explícito de versão/compatibilidade.
3. As funções SGD da ABI retornam `void`, sem código de estado para distinguir entrada inválida de execução concluída.
4. As funções que recebem dimensões calculam comprimentos como `n * d` ou `k * d` sem `checked_mul`; os comprimentos e a validade dos ponteiros são responsabilidade do chamador e não podem ser deduzidos a partir do ponteiro bruto.
5. A avaliação Born retorna `0.5` em alguns casos de ponteiro nulo ou dimensão zero, confundindo entrada inválida com valor neutro.
6. Não há uma fronteira explícita que converta falhas internas/panics em erro estruturado da ABI.
7. `energia.rs` é referenciado por `main.rs`, mas não é exportado por `lib.rs` como módulo da biblioteca compartilhada.

Esses são achados de inspeção, não falhas de compilação observadas. A prioridade é acrescentar testes Rust e um contrato ABI versionado quando houver toolchain disponível; não alterar funções FFI sem poder compilá-las e testá-las.

## 6. Testes executados nesta revisão

### Grupos focados aprovados

| Grupo | Testes | Resultado |
|---|---:|---|
| Fusão (`test_v087_fusao`) | 17 | 17 aprovados |
| Sandbox + ponte eletrônica + capacidades Rust + stub C-ABI | 27 | 27 aprovados |
| Estrutura eletrônica | 16 | 16 aprovados |
| Prefixos + ponte cúbica | 19 | 19 aprovados |
| **Total em grupos separados** | **79** | **79 aprovados** |

`compileall` passou para `atomic_mol_core`, `nanocore` e `tests`. O teste C-ABI passou com warnings tratados como erros.

### Testes inconclusivos

- A tentativa de executar os 79 testes focados em um único processo excedeu o limite do ambiente, embora os quatro grupos tenham passado quando executados separadamente.
- Uma tentativa adicional de combinar testes legados de composição, E8 e reparação multi-arquivo também excedeu o limite de execução. Os resultados desta tentativa não são classificados como aprovação nem como falha funcional confirmada.
- A suíte integral continua sem conclusão confiável. Existem 200 arquivos de teste no diretório `tests`; não se afirma que todos foram executados ou aprovados.
- Não foi possível compilar nem executar os testes nativos Rust porque `rustc` e `cargo` não estão disponíveis.

## 7. Próximas ações antes de 4E

1. Implementar o backend Linux estrito somente após especificar política de filesystem, processos, rede, syscalls, usuário e recursos; falhar fechado quando o isolamento solicitado não estiver disponível.
2. Testar o backend de ponta a ponta em subprocessos descartáveis, incluindo tentativas de leitura/escrita fora da raiz, rede, criação de processos, arquivos grandes, timeout, encerramento e limpeza.
3. Disponibilizar um toolchain Rust e criar testes nativos para as quatro funções C-ABI, incluindo entradas inválidas e paridade numérica com o fallback Python.
4. Versionar explicitamente a ABI e adotar retorno de status/erro para operações que hoje retornam `void` ou usam sentinelas ambíguas.
5. Executar a suíte completa em lotes e processos isolados, identificando quais combinações de testes geram o timeout acumulado.

**Estado final:** R2 melhora limites e contratos verificáveis, mas não fecha a auditoria da fundação. A 4D permanece preservada e a 4E continua suspensa.