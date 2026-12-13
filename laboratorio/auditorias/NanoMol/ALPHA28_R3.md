# NanoMol alpha28 — Auditoria da fundação R3

**Data:** 13/12/2026
**Base:** pacote R2 da auditoria da fundação alpha28
**Decisão:** manter 4E suspensa; não promover o backend experimental a padrão.

## 1. Resumo executivo

A R3 fecha uma lacuna de execução: o efetor `executar_python_isolado` deixava de usar o sandbox comum e chamava `subprocess.run()` diretamente. Agora ele utiliza o worker de `sandbox_os` também no modo padrão. O modo Linux estrito é selecionado explicitamente e falha fechado, sem retorno silencioso ao caminho legado.

O backend estrito foi executado de ponta a ponta neste ambiente Linux x86_64. A raiz do `chroot` é montada somente leitura, `/usr` do host é exposto somente leitura e `/tmp` é o único ponto de escrita, em `tmpfs` limitado. O worker verifica filesystem, limites, seccomp e nega operações de rede e criação de processos antes de aceitar o handshake.

A camada Rust nativa permanece não validada: este ambiente não contém `rustc` nem `cargo`. Os testes de ABI com biblioteca C são somente testes de marshaling/assinaturas, e não comprovam código Rust.

## 2. Alterações da R3

### 2.1 Encaminhamento do efetor para o worker

- `atomic_mol_core/linux_efetores.py::_exec_python_isolado` usa `executar_codigo_em_sandbox`.
- O modo padrão (`processo`) aplica validação AST de script, builtins/imports restritos, RLIMITs, limites de payload/saída e prazos separados de inicialização e execução. Continua **sem isolamento do sistema operacional**.
- O modo estrito é opt-in por `NANOCORE_SANDBOX_BACKEND=linux_estrito`.
- Um valor de backend desconhecido é rejeitado.
- Se a preparação ou verificação do backend estrito falhar, o efetor devolve erro e não executa o script por um caminho alternativo.

### 2.2 Backend Linux estrito experimental

Implementado em `atomic_mol_core/sandbox_linux.py`, usando `unshare`, `chroot`, `libseccomp` e o worker Python:

- namespaces de usuário, montagem, PID, rede, IPC e UTS;
- propagação de montagens tornada privada;
- raiz do `chroot` remontada em somente leitura;
- `/usr` do host montado em somente leitura;
- `/tmp` montado como `tmpfs` temporário, limitado e com `nosuid,nodev,noexec`;
- `/etc`, `/home` e `/var` do host não são expostos;
- `/proc` e `/dev` não são montados; o worker confirma que `/proc/self` e `/dev/null` não estão visíveis;
- capacidades removidas, `no_new_privs` ativado e `PR_SET_DUMPABLE=0`;
- cinco limites RLIMIT obrigatórios no backend estrito: CPU, memória virtual, tamanho máximo de arquivo, core dump e descritores abertos;
- seccomp bloqueia syscalls selecionadas de rede, criação de processos, execução de novos binários, montagem, alteração de namespaces e operações de alto risco;
- testes diretos confirmam `EPERM` para `socket` e `fork`.

O worker só confirma o handshake depois de verificar:
- raiz `/` e `/usr` como somente leitura;
- `/tmp` gravável e não marcado como somente leitura;
- flags `nosuid`, `nodev` e `noexec` no `tmpfs`;
- capacidade do `tmpfs` dentro do tamanho solicitado (com tolerância de bloco);
- ausência de caminhos/dispositivos selecionados do host;
- seccomp ativo e cinco RLIMITs aplicados.

A montagem de `/proc` foi deliberadamente omitida: o kernel deste ambiente recusou-a com `VFS: Mount too revealing`. A raiz usa diretórios vazios para `/proc` e `/dev`.

### 2.3 Camada Rust

- Mantidos os testes nativos em `rust_core/tests/abi_contract.rs` e o comparador Python em `tests/test_ponte_rust_native_compiled.py`.
- `scripts/validar_rust_nativo.sh` faz validação offline: requer toolchain já instalado, executa `cargo test --offline`, build release e teste da `.so`.
- No ambiente atual, `command -v cargo` e `command -v rustc` não retornaram executáveis. O script terminou com código 2 e a mensagem de que o toolchain é necessário; não tentou instalar nem baixar nada.
- Uma tentativa de alcançar `static.rust-lang.org` falhou por resolução DNS. Não houve compilação Rust.
- O stub C compilado com GCC e `-Wall -Wextra -Werror` verifica apenas o contrato `ctypes`/C-ABI. Não é evidência de compilação ou correção do Rust.

## 3. Resultados de testes focados

Os grupos abaixo foram executados separadamente para limitar efeitos cumulativos e facilitar a reprodução.

| Grupo | Casos aprovados |
|---|---:|
| `tests.test_sandbox_linux_strito` | 13 |
| `tests.test_nanomol_v060_sandbox_os` | 14 |
| `atomic_suite.test_v050_linux_efetores` | 7 |
| `atomic_suite.test_v060_sintese_autocorretiva` | 7 |
| `atomic_suite.test_v0120_perturbacao_e_e8` | 2 |
| `atomic_suite.test_v0100_composicional_e_bugs_silenciosos` | 2 |
| Capacidades Rust + stub C-ABI | 6 |
| Estrutura eletrônica + ponte 4D | 23 |
| Prefixos + ponte cúbica + fusão | 36 |
| Correções A25 + reestruturação fase 2 | 11 |
| Fases 6/7 + memória honesta | 15 |
| NanoMol v0.6.0 consolidado/fundamentos/pulso | 30 |
| **Total de casos focados aprovados** | **166** |

Quatro testes de paridade com biblioteca Rust real foram ignorados porque a `.so` release não existe neste ambiente. Eles não entram na contagem de aprovados.

Adicionalmente:
- `compileall` foi executado nos pacotes Python `atomic_mol_core`, `nanocore` e `tests`;
- `sh -n scripts/validar_rust_nativo.sh` passou;
- o backend Linux estrito foi executado de ponta a ponta, incluindo script, timeout, modo fail-closed e testes do filesystem;
- o E8 passou nos dois testes do seu módulo isolado (2/2) e também com `NANOCORE_SANDBOX_BACKEND=linux_estrito`.

## 4. Suíte integral

A descoberta integral encontra **1.503 casos de teste**. A execução disponível foi limitada a aproximadamente 260 segundos e não terminou; o log mais recente parou durante a execução do caso E8.

O módulo E8 isolado passou (2/2), assim como os módulos v0.10, v0.11 e v0.12 quando executados em grupos menores. Portanto, a R3 não classifica E8 como defeito confirmado. A suíte integral permanece **inconclusiva**, e a conclusão correta exige CI/ambiente com janela de execução maior ou uma divisão formal da suíte em lotes.

## 5. Limitações e riscos remanescentes

1. **Seccomp é denylist, não allowlist:** a política usa `SCMP_ACT_ALLOW` como padrão e bloqueia syscalls selecionadas. Não deve ser descrita como confinamento completo.
2. **Kernel:** não há prova contra vulnerabilidades/escapes do kernel, bugs de `unshare`, `chroot`, seccomp ou drivers.
3. **Portabilidade:** execução ponta a ponta verificada somente neste Linux x86_64, com user namespaces e libseccomp habilitados. Sistemas sem requisitos falham fechado.
4. **Ausência de `/proc` e `/dev`:** alguns scripts poderão não funcionar nesse backend. Isso é preferível a expor interfaces do host silenciosamente.
5. **Rust:** a ponte nativa ainda precisa de compilação real, testes Rust e comparação com fallback Python em ambiente com toolchain.
6. **Suíte integral:** 1.503 testes descobertos; execução integral ainda não concluída.
7. **Runtime gráfico/jogos:** não foram executados Wine, Proton, Qt ou jogos reais nesta auditoria.

O modo padrão `processo` continua sendo apenas um subprocesso controlado com AST/builtins/limites, não isolamento de sistema operacional. O backend `linux_estrito` permanece experimental e opt-in.

## 6. Próximos critérios de liberação

Antes de autorizar a etapa 4E:

- compilar e executar a biblioteca Rust real e completar os quatro testes de paridade;
- executar a suíte integral em CI ou em lotes formais reprodutíveis, preservando todos os resultados;
- realizar revisão independente da política seccomp e do launcher Linux;
- testar em pelo menos uma distribuição Linux diferente e registrar recursos ausentes;
- manter a ativação estrita explícita até revisão de segurança externa.

**Decisão final da R3:** fundação de execução melhorada e backend Linux experimental validado neste ambiente; Rust nativo e suíte integral ainda pendentes. Alpha28 preservada. Etapa 4E continua suspensa.