# Auditoria da fundação — NanoMol alpha28

Data: 2026-12-13  
Ambiente: Linux, Python 3.13.5.  
Escopo: comparação alpha28 base / etapa 4C / etapa 4D revisada; sandbox Python; estrutura eletrônica; ponte 4D; fallback Rust/Python.

## Parecer executivo

A ponte 4D está isolada das partes legadas e passou nos testes focados. Entretanto, a fundação de execução do NanoMol tem um defeito reproduzível no sandbox: a política padrão (2 s, 128 MiB) não consegue iniciar de forma confiável nem uma função Python trivial neste ambiente. A bateria própria do sandbox terminou com 8 falhas/erros em 8 testes; uma simulação temporária, sem alterar o pacote entregue, com limites de memória/tempo compatíveis com o custo de inicialização passou os 8 testes.

Os dois timeouts anteriormente observados nos testes composicionais/E8 foram reproduzidos também na alpha28 base. Portanto, são anteriores à 4D e não foram introduzidos pela ponte eletrônica.

A suíte integral permanece não aprovada. Não foi possível testar a biblioteca Rust nativa: `cargo`/`rustc` não estão instalados no ambiente e não há biblioteca `.so` compilada no pacote; a ponte executou em fallback Python.

## 1. Integridade e escopo da 4D

- O patch revisado da 4D foi aplicado em `--dry-run` sobre uma cópia da 4C sem conflito.
- A comparação de fontes entre 4C e 4D mostra apenas as alterações esperadas: exportação em `atomic_mol_core/__init__.py`, novo adaptador, testes, changelog e documentação/relatório.
- `sandbox_os.py`, `compreensao.py`, `atomo.py` e `linux_efetores.py` são idênticos entre alpha28 base, 4C e 4D nos arquivos comparados; o SHA-256 de `sandbox_os.py` é `6e0c9c594a9a0016d51580c0e375876aa6e1c3cbdb3f593cb84afe87058cfa01` nas três versões.
- A ponte 4D não converte `EletronQuantico` em `Eletron` legado nem chama Tríade, Livro de Fatos ou cristais.

## 2. Testes focados da estrutura e da ponte

Executados novamente em 4D:

| Grupo | Resultado |
|---|---:|
| `test_ponte_estrutura_eletronica.py` | 7 aprovados |
| `test_estrutura_eletronica.py` | 10 aprovados |
| `test_atomic_mol_core.py` | 16 aprovados |
| `test_prefix_manager_regression.py` | 15 aprovados |
| **Total** | **48 aprovados** |

Também passaram `compileall` nos módulos/testes da estrutura eletrônica e a integridade da aplicação incremental da 4D.

Varredura independente: 36 perfis (Z=1..36) e 192 consultas Slater. Foram verificados total de elétrons, `Zeff = Z - sigma` e soma das contribuições de blindagem. Todos os invariantes passaram.

## 3. Sandbox: defeito reproduzível

A política padrão em `atomic_mol_core/sandbox_os.py` é:

- `timeout_s = 2.0`;
- `cpu_segundos = 2`;
- `memoria_mb = 128`;
- `max_bytes_arquivo = 0`.

Teste mínimo: executar `def f(x): return x + 1`.

| CPU | Memória | Timeout | Resultado observado |
|---:|---:|---:|---|
| 2 s | 128 MiB | 2 s | timeout |
| 5 s | 128 MiB | 8 s | processo encerrado com código -9 |
| 5 s | 256 MiB | 8 s | falha `pthread_create`, recurso indisponível |
| 5 s | 384 MiB | 5 s | sucesso, retorno 42 |
| 2 s | 384 MiB | 5 s | sucesso, retorno 42 |
| 5 s | 512 MiB | 5 s | sucesso, retorno 42 |
| 5 s | 512 MiB | 2 s | timeout |

Isso aponta para dois limites independentes neste ambiente: 128 MiB é insuficiente para iniciar o worker Python 3.13 de forma confiável; 2 s de timeout é menor que o custo de inicialização observado (aprox. 1,5–2,3 s mesmo com memória suficiente).

A bateria original `test_nanomol_v060_sandbox_os.py` foi executada sem modificar o pacote: 8 testes foram executados, com 8 falhas e 1 erro (incluindo subcasos), principalmente porque operações normais e verificações de bloqueio expiraram antes de chegar ao resultado esperado.

Simulação isolada em cópia temporária (não aplicada ao pacote): memória padrão 384 MiB, timeout padrão 3,5 s e casos que explicitamente usavam 1 s ajustados para 5 s. Resultado: 8/8 testes aprovados. Isso demonstra que a lógica dos testes é exercitável quando a política não mata o worker durante sua inicialização; não constitui recomendação universal de limites para todas as máquinas.

### Comparação histórica

`test_5_desafios_classicos_e_bug_silencioso` reproduziu `Timeout excedido (2.0s)` na alpha28 base e na 4C. `test_e8_rle_e_numerais_romanos` reproduziu o mesmo timeout na alpha28 base e na 4D. O código `sandbox_os.py` tem hash idêntico nas três versões. Conclusão: os timeouts já existiam antes da 4D.

## 4. Segurança e honestidade do rótulo de isolamento

O worker usa subprocesso, modo Python `-I`, builtins/imports restritos, validação AST e limites `resource` (CPU, memória, tamanho de arquivo e core dump). Isso é contenção útil, mas não equivale a isolamento de sistema operacional por namespaces, seccomp, chroot/container ou bubblewrap.

O README do próprio projeto informa que bubblewrap ainda não está integrado. Mesmo assim, `ResultadoSandbox.isolado_os` assume `True` por padrão. Esse campo é forte demais e pode induzir consumidores a interpretar a execução como um sandbox de SO completo. Recomenda-se revisar o contrato/rotulagem antes de executar código não confiável; não se deve promover essa implementação como fronteira de segurança forte.

## 5. Validação estrutural científica

A limitação já registrada no relatório 4C foi confirmada por simulação de objetos manuais:

- um subnível 2p com três objetos orbitais, mas com `ml=0` duplicado e `ml=+1` ausente, foi aceito por `validar_configuracao()`;
- duas entradas duplicadas do mesmo subnível `(n,l)` também foram aceitas.

O gerador `criar_configuracao()` produz a estrutura esperada para o intervalo coberto, e a varredura de 36 elementos passou. Porém, o validador não é ainda um validador estrutural completo para configurações arbitrárias construídas externamente. `_subnivel_por_chave()` converte os subníveis em dicionário e pode ocultar duplicatas.

## 6. Rust nativo

- `cargo` e `rustc` não estão disponíveis neste ambiente.
- Não há `.so`/biblioteca nativa compilada no pacote revisado.
- `nanocore.ponte_rust.PONTE.ativo` retornou `False`; `motor_nome()` retornou `python_fallback`.

Os testes Python do neurônio (38) e Born Z (6) passaram. Isso valida os caminhos Python exercitados, não a ABI C/Rust nem a equivalência entre os dois motores.

## 7. O que não foi validado

- Suíte integral de 198 arquivos de teste: não concluída/aprovada.
- Execução real em Wine/Proton, GUI, drivers, hardware ou sistema operacional do usuário.
- Rust compilado, ABI C, desempenho nativo e equivalência numérica Rust/Python.
- Segurança forte contra código hostil no nível do sistema operacional.
- Comparação de todas as configurações eletrônicas com uma base de dados científica externa.

## 8. Plano de estabilização antes de 4E

1. Corrigir e documentar a política do sandbox com base em medições em ambientes-alvo; separar custo de inicialização do limite de execução da função, se necessário.
2. Corrigir o rótulo/contrato de isolamento: distinguir subprocesso com RLIMIT de sandbox OS real; exigir uma fronteira de SO apropriada para código não confiável.
3. Fortalecer `validar_configuracao()` contra orbitais `ml` duplicados/ausentes e subníveis `(n,l)` duplicados; decidir explicitamente se valida estados excitados ou apenas o modelo fundamental.
4. Preparar ambiente Rust reproduzível e executar testes da ABI; comparar resultados nativos com fallback Python.
5. Reexecutar os grupos focados e depois a suíte integral com relatório de falhas, tempos e ambiente.

## Conclusão

A ponte 4D é isolada e passou nos testes focados. O bloqueio principal para avançar não é a ponte eletrônica: é a confiabilidade e a descrição correta do sandbox, seguida da validação estrutural de configurações manuais e da ausência de evidência para o caminho Rust nativo. A etapa 4E deve continuar suspensa até essas pendências serem tratadas e verificadas.