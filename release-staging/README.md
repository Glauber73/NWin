# Preparação das pré-releases NanoMol

Esta branch é um staging temporário. Ela não altera a branch `main`.

## Arquivos esperados

Coloque os seguintes arquivos dentro de `release-staging/`:

- `NanoMol-0.6.0-alpha28-R5-R1-candidate.zip`
- `NanoMol-0.6.0-alpha28-R5-R1-candidate.zip.sha256`
- `nanomol-v0.7.0-alpha2-clean.zip`
- `nanomol-v0.7.0-alpha2-clean.zip.sha256`
- `nanomol-v0.7.0-alpha3-clean.zip`
- `nanomol-v0.7.0-alpha3-clean.zip.sha256`
- `SHA256SUMS.txt`
- `RELEASE_NANOMOL_0.6.0-alpha28_R5_R1.md`
- `RELEASE_NANOMOL_0.7.0-alpha2.md`
- `RELEASE_NANOMOL_0.7.0-alpha3.md`

Os arquivos precisam corresponder ao kit de publicação validado. O workflow verifica os SHA-256, os tamanhos esperados e a integridade ZIP antes de criar qualquer Release.

## Execução

Depois que o workflow `.github/workflows/publicar-nanomol-prereleases.yml` estiver na `main`, execute **Publicar pré-releases NanoMol** em GitHub Actions e informe como `source_ref`:

`release-staging/nanomol-2026-12-14`

A publicação cria/atualiza três Releases marcadas como *Pre-release*. A branch de staging pode ser removida depois de confirmar os seis assets nas três Releases.
