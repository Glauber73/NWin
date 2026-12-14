# Integridade e identificação de artefatos

Use esta pasta para manifestos de integridade dos pacotes, patches, relatórios e arquivos brutos arquivados.

## Formato recomendado

Um manifesto por execução ou pacote, contendo:

- nome exato do artefato;
- versão/revisão;
- caminho relativo no repositório;
- tamanho em bytes;
- SHA-256;
- origem (máquina, workflow ou pacote);
- data/hora de geração;
- ferramenta/comando utilizado.

Exemplo de geração local:

```bash
sha256sum arquivo.zip
```

Não reutilizar hashes de versões anteriores. Se um arquivo for substituído, gerar novo hash e manter o histórico do artefato anterior quando ele tiver valor de auditoria.
