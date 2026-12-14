# Catálogo dos protótipos NanoMol 0.7.x

**Data da inspeção:** 14/12/2026  
**Relação com alpha28/R5/R1:** linha separada; os protótipos não foram incorporados à candidata.

| Arquivo | Versão interna | Membros ZIP | Tamanho | SHA-256 | Validação nesta rodada |
|---|---|---:|---:|---|---|
| `nanomol-v0.7.0-alpha2-clean.zip` | `0.7.0-alpha2` | 403 | 1.558.609 bytes | `6bc1c1d4a2298336746f743ff6dabc58a409d964f7d708f65f9d07e34ae5f119` | Inventário/hash; sem suíte funcional executada nesta rodada |
| `nanomol-v0.7.0-alpha3-clean.zip` | `0.7.0-alpha3` | 404 | 1.561.665 bytes | `52ff1c46b16377a6dc3032b6044ba28e01559f45e4e7ac3e141981ef922060a7` | Teste específico de generalização DXVK: 3/3 aprovados |

## Alpha2

O manifesto `VERSION` declara `0.7.0-alpha2`. O artefato foi inventariado e identificado por hash. Não foi executada uma suíte integral específica nesta etapa; não se declara homologação funcional.

## Alpha3

O manifesto `VERSION` declara `0.7.0-alpha3`. O conjunto `tests.test_v070_alpha3_dxvk_generalizacao` foi executado isoladamente com `-W error::ResourceWarning`: 3 aprovados, zero falhas. Isso não representa a suíte completa alpha3.

## Regra de separação

Alpha2/alpha3 têm identidade e recorte de desenvolvimento próprios. Permanecem protótipos separados até revisão comparativa. Não são patches da alpha28/R5, nem evidência de que o código R5/R1 tenha sido portado para a série 0.7.x.
