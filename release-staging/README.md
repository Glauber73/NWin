# Preparação das pré-releases NanoMol

Esta branch é um staging temporário. Ela não altera a branch `main`.

## Arquivos esperados

Os três pacotes, seus checksums individuais, o manifesto SHA-256 e as três notas de publicação ficam nesta pasta. O workflow valida os arquivos antes de criar qualquer Release.

## Publicação automática

Após a atualização de arquivos em `release-staging/**` nesta branch, o workflow **Publicar pré-releases NanoMol** é iniciado automaticamente. Ele:

1. valida os três ZIPs e os checksums SHA-256;
2. confere os tamanhos esperados e a integridade dos arquivos;
3. cria ou atualiza as três Releases como *Pre-release*.

A execução manual continua disponível em GitHub Actions, com `source_ref` definido como `release-staging/nanomol-2026-12-14`.

Mantenha esta branch até confirmar os seis assets nas três Releases. Workflow corrigido e mantido também nesta branch para garantir que o evento de publicação esteja disponível no staging.
