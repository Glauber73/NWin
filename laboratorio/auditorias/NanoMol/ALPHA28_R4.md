# NanoMol alpha28 — Auditoria da fundação R4

**Data:** 13/12/2026  
**Base:** R3 aplicada sobre o pacote R2 da auditoria da fundação alpha28.  
**Classificação:** correção incremental; não é release homologada.  
**Decisão:** manter a alpha28 original preservada, manter 4E suspensa e manter o backend Linux estrito experimental/opt-in.

## Objetivo

A R4 corrige a compatibilidade e a segurança dos caminhos de extração TAR: fallback Python de arquivos `.tar.zst`, instalação de runners portáteis e limpeza de resíduos quando o `tar` do sistema falha após uma extração parcial. O transporte SSE/HTTP também foi revalidado.

## Proveniência

- SHA-256 da alpha28 original: `6e7de9f8a90de5012e73174f1104200af21f140194dbec99a494a7efd48a6410`.
- SHA-256 do patch R3 aplicado sobre R2: `2f59f9bd2cb24e36f3d0698502023f5ab652a40596ad6d211d97145b5ba592f6`.
- A aplicação da R3 sobre R2 e a aplicação da R4 sobre uma cópia independente da R3 foram verificadas sem conflitos.
- As alterações foram feitas numa cópia temporária. O pacote original e os arquivos R1/R2/R3 arquivados não foram alterados.
- Não houve alteração de `VERSION` ou `__version__`; R4 é revisão de correção, não uma versão do produto.

## Alterações

### `nanocore/deps_downloader.py`

- Mantido o caminho rápido do `tar` do sistema com opções explícitas para não preservar proprietário/permissões do arquivo nem sobrescrever metadados de diretórios.
- Fallback de streaming usa `tarfile.data_filter` quando disponível.
- Em Python sem `data_filter`, aceita somente diretórios e arquivos regulares; rejeita symlinks, hardlinks, dispositivos, FIFOs e tipos especiais.
- Valida caminhos canônicos dentro da raiz de extração.
- Se o `tar` do sistema deixar conteúdo parcial e falhar, limpa somente o diretório temporário de extração antes de repetir pelo fallback Python. Symlinks são removidos sem seguir seus destinos.

### `nanocore/host.py`

- Mantido `filter="data"` no Python que oferece o filtro.
- Em versões antigas, o fallback manual aceita apenas arquivos regulares e diretórios, valida o caminho e rejeita links/tipos especiais.
- Permissões importadas são limitadas a `0o755`, preservando o bit executável necessário para `bin/wine64`.

### Testes

Foram adicionados testes de path traversal, links simbólicos, fallback sem `data_filter`, preservação do executável, caminho rápido do TAR e limpeza da extração parcial. Também foram reexecutados os testes SSE/HTTP, incluindo lone surrogates em Unicode, replay de `Last-Event-ID` e coalescing/ordenação.

## Validação

Ambiente: Linux x86_64, Python 3.13.5.

- Última execução completa do roteiro focado R3: **173 executados, 169 aprovados, 4 ignorados** (testes de paridade dependentes da biblioteca Rust release ausente). Essa execução ocorreu antes do último endurecimento localizado da limpeza de extração parcial.
- Bateria final dos módulos afetados, já com esse endurecimento: **25/25 aprovados** (11 downloader, 9 SSE/HTTP, 5 runners portáteis).
- `compileall` passou nos módulos e testes alterados.
- A verificação de aplicação do patch R4 sobre uma cópia independente da R3 não apresentou conflitos.

Uma tentativa adicional de repetir todo o roteiro R3 após o último ajuste ultrapassou o limite de 300 segundos durante o grupo de síntese autocorretiva; foi encerrada sem conclusão e não é contada como aprovação ou falha.

## Limitações

1. Rust nativo não validado: `cargo`/`rustc` não estavam disponíveis e não havia biblioteca `.so` release. O stub C-ABI não comprova código Rust.
2. Suíte integral descoberta com 1.503 casos, ainda não concluída.
3. Backend Linux estrito continua experimental e opt-in; a política seccomp é denylist com permissão padrão, não allowlist. A execução foi verificada apenas neste Linux x86_64.
4. Sem homologação Wine/Proton, GUI, jogos reais ou outra distribuição Linux nesta rodada.
5. Sem benchmark global de CPU, RAM, I/O ou latência.
6. Integração cognitiva ponta a ponta entre indução empírica, Tríade, Livro de Fatos, cristais e reparação ainda não comprovada.

## Parecer

A correção R4 está aprovada **no escopo focado de TAR/SSE/runners**. Isso não declara a NanoMol alpha28 integralmente estável ou homologada. Rust nativo, suíte integral, revisão independente do isolamento, runtime real, integração cognitiva e benchmarks globais permanecem pendentes. A etapa 4E continua suspensa.
