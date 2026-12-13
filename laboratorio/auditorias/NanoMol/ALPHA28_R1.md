# Auditoria da fundação NanoMol alpha28 — revisão R1

Data: 13/12/2026  
Base: `NanoMol_alpha28_etapa4D_revisada.zip`  
Escopo: sandbox, validador eletrônico, ponte Rust/Python e regressões relacionadas.

## Decisão

A alpha28 foi preservada. Esta revisão é incremental: não houve reescrita, mudança de arquitetura central nem integração da estrutura eletrônica com a Tríade. A etapa 4E continua suspensa.

## 1. Sandbox

### Alterações
- Separados `timeout_inicio_s` (inicialização do worker) e `timeout_s` (execução após o handshake).
- Removido `preexec_fn` do processo pai. Os limites `RLIMIT` são aplicados dentro do worker, evitando executar Python arbitrário em `preexec_fn` de um processo hospedeiro potencialmente multithread.
- Aplicação e reporte dos limites disponíveis: CPU, memória virtual, tamanho máximo de arquivo, core dump e descritores de arquivo.
- Validação dos parâmetros de política e serialização dos argumentos JSON.
- Preservada a ordem dos parâmetros posicionais antigos de `PoliticaSandbox`; `timeout_inicio_s` foi acrescentado ao final.
- `ResultadoSandbox.isolado_os` agora é `False`; `isolamento` descreve o mecanismo real.

### Limite de segurança explícito

Subprocesso + AST + builtins/imports restritos + RLIMIT **não é isolamento do sistema operacional**. Não há namespaces, seccomp, contêiner, usuário separado ou bloqueio de rede pelo kernel. O código não deve ser tratado como seguro para executar código hostil ou de terceiros. Uma camada externa, como bubblewrap com perfil restritivo, continua pendente e exige auditoria própria.

### Política padrão nesta revisão
- execução após handshake: 2 s;
- inicialização do worker: 5 s;
- CPU: 10 s;
- memória virtual: 512 MiB;
- tamanho máximo de arquivo: 0 bytes;
- descritores: 64.

Esses valores são parâmetros operacionais para os testes deste ambiente, não garantias universais nem limites adequados a todo hardware. O consumidor pode ajustá-los por `PoliticaSandbox`.

## 2. Validador de estrutura eletrônica

Agora rejeita:
- subníveis duplicados;
- orbitais duplicados ou valores `m_l` ausentes;
- objetos e tipos incompatíveis;
- estados quânticos repetidos;
- violação de Pauli e spins iguais em orbital duplamente ocupado;
- distribuição incompatível com Hund para a configuração fundamental aproximada;
- configuração inválida usada como entrada de Slater.

A checagem de Hund corresponde ao modelo de estado fundamental aproximado do MVP. Não deve ser aplicada como regra de rejeição de estados excitados. O escopo permanece Z=1..36, átomos neutros, exceções explícitas Cr/Cu e Slater estimativo.

## 3. Ponte Rust/Python

A ponte valida antes de chamar C-ABI ou fallback:
- matrizes retangulares e dimensões consistentes;
- tamanho de `y` e `sample_weights`;
- valores numéricos finitos;
- alvos entre 0 e 1;
- pesos não negativos;
- taxa, regularização, sigma e parâmetros temporais.

As funções Rust C-ABI que retornam `void` agora têm `restype=None` configurado em `ctypes`.

### Limite de validação nativa

Não havia `cargo` nem `rustc` neste ambiente. Portanto, não foi possível compilar nem executar a implementação Rust real. Foi feita uma simulação C-ABI com uma biblioteca C de teste (stub), verificando marshaling, tipos, retorno e rejeição de matriz irregular. As cinco verificações passaram, mas isso **não valida** a lógica Rust nem substitui `cargo test`.

## 4. Resultados de testes

### Bateria focada final

`python -m compileall -q atomic_mol_core nanocore tests` — aprovado.

`python -m unittest tests.test_v087_fusao tests.test_nanomol_v060_sandbox_os tests.test_estrutura_eletronica tests.test_ponte_estrutura_eletronica -v` — **49 testes aprovados**.

### Regressões legadas executadas individualmente
- `test_5_desafios_classicos_e_bug_silencioso` — aprovado.
- `test_e8_rle_e_numerais_romanos` — aprovado.
- `test_03_reparo_multi_arquivo_orientado_a_testes` — aprovado.
- `test_02_ir_poliglota_lowering_e_sintese_python_c_js_bash` — aprovado.

Os dois primeiros, que anteriormente haviam sido reportados como timeout, passaram juntos em execução individual (26,36 s). Os dois testes IR/reparo também passaram isoladamente.

### Suíte integral

`python -m unittest discover -s tests -v` foi tentado, mas a execução excedeu a janela de 240 s do ambiente. O comando não concluiu a suíte. Não houve falhas reportadas antes da interrupção; isso não autoriza declarar a suíte completa aprovada.

## 5. Estado final

| Área | Estado |
|---|---|
| Sandbox: execução controlada | Testes focados aprovados |
| Sandbox: isolamento forte do SO | Não implementado; explicitamente declarado |
| Validador eletrônico | Reforçado; testes focados aprovados |
| Ponte Rust/Python: fallback | Testada |
| Marshaling C-ABI | Simulado com stub C |
| Implementação Rust real | Não compilada nem executada neste ambiente |
| Suíte integral | Inconclusiva por limite de execução |
| Etapa 4E | Suspensa |

## Próximos critérios antes da 4E
1. Compilar o Rust em ambiente com toolchain e executar testes nativos/paridade Python-Rust.
2. Definir e auditar sandbox de SO real antes de executar código não confiável.
3. Completar a suíte integral em ambiente com janela suficiente e registrar todos os testes ignorados/falhos.
4. Só então reavaliar a integração de dados científicos com consumidores da Tríade.