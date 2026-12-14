# Versões e publicações do NanoMol

Esta página organiza as atualizações distribuíveis do NanoMol. Cada publicação deve ter uma página própria no GitHub Releases, com identificação de versão, notas de atualização e arquivos para download.

**[Abrir a página de downloads e publicações](DOWNLOADS.md)** · **[Ver publicações no GitHub](https://github.com/Glauber73/NWin/releases)**

## Como as versões são publicadas

Uma atualização que será disponibilizada para uso deve ser publicada como uma Release, em vez de ficar escondida em commits, pastas ou anexos dispersos.

Cada publicação deve apresentar:

- identificação única da versão e data;
- indicação visível do estágio: experimental/pré-lançamento ou estável;
- resumo do que mudou e problemas conhecidos;
- pacote(s) para download e instruções de uso;
- hash SHA-256 dos arquivos, para conferência de integridade;
- referência ao código-fonte correspondente.

Versões experimentais também podem ser publicadas e baixadas. No GitHub, devem ser marcadas como **pré-lançamento** quando ainda não forem estáveis. Isso dá visibilidade às atualizações sem sugerir que já passaram por toda a validação.

## O que pode aparecer no lançador

O lançador não deve listar automaticamente tudo o que está disponível para download.

Somente versões estáveis com numeração no formato `MAJOR.MINOR.PATCH` — por exemplo, `1.0.0` — podem ser apresentadas como opções normais do lançador, depois de cumprir os critérios de validação e publicação.

Alpha, beta, RC, snapshots e revisões de auditoria permanecem acessíveis no histórico e na página de publicações, identificadas como experimentais ou técnicas. Não são promovidas a versões estáveis nem incluídas automaticamente no lançador.

## Publicações registradas

| Versão / identificação | Data | Estágio | Download / notas |
|---|---|---|---|
| `0.6.0-alpha28` — revisão `R5/R1` | 14/12/2026 | **Candidata experimental preparada; Release ainda não publicada** | Pacote de 1.777.936 bytes, SHA-256 `3aeb66e89212f7cee7aec7a512d3f9f7ab337a390ec180b9aaf942ebb2270ff0`; 180 testes selecionados aprovados, 1 ignorado. Registro: [ALPHA28_R5_R1.md](laboratorio/auditorias/NanoMol/ALPHA28_R5_R1.md). O ZIP ainda não foi anexado à página Releases. |

A candidata R5/R1 está catalogada e validada nos testes indicados, mas ainda não está disponível como anexo público no GitHub Releases. O registro de um artefato não substitui a publicação nem a homologação.

## Critérios mínimos de publicação

Antes de publicar um pacote:

1. preservar o artefato original e identificar a origem;
2. verificar que o pacote corresponde ao código e à versão anunciados;
3. executar e registrar os testes aplicáveis;
4. gerar e registrar SHA-256;
5. escrever notas de atualização e limitações conhecidas;
6. anexar os arquivos à página da Release;
7. classificar corretamente a publicação como pré-lançamento ou estável.

Para consultar a situação técnica da base em desenvolvimento, veja o [estado atual](laboratorio/ESTADO-ATUAL.md).
