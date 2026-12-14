# NanoMol R5 — análise do Livro de Fatos e integração cognitiva

**Data:** 14/12/2026  
**Base examinada:** pacote candidato alpha28/R5, derivado da alpha28/R4  
**Classificação:** análise arquitetural e evidência de testes; sem promoção de versão.

## 1. O que o código realmente oferece

### Livro de Fatos

`atomic_mol_core/livro.py` define um modelo em memória com:
- identidade determinística de fatos por tipo e payload;
- corroboração por fontes independentes;
- refutação;
- dono e múltiplos holders;
- relações SHARE, TRANSFER e INTERACT;
- sinais transitórios com decaimento por tick;
- snapshot e restauração transacional.

O modelo tem regras de domínio úteis e testes próprios. Entretanto, não possui persistência em disco nem recuperação após reinício. `snapshot()` e `restaurar()` são cópias em memória, não armazenamento durável.

### Pulso e molécula

`Molecula` possui um escalonador de eventos e um orbital compartilhado. O método `pulsar_eventos(livro)` recebe um `LivroDeFatos` externo. A molécula não cria nem mantém o Livro como dependência própria.

### Integração no runtime

A busca estática por `LivroDeFatos()` em `nanocore/` e `atomic_mol_core/` não encontrou instanciação no runtime de produção; as instanciações encontradas estão nos testes. `PulsoOrbital` consome o Livro, mas isso não prova que o fluxo principal de execução o alimente.

Há dois caminhos de cristais que também não devem ser confundidos:
- `registrar_resultado_cristal()` atualiza `cristais_universais.json` no fluxo empírico do GUI bridge;
- `CristalizadorMolecular` mantém cristais e radicais em SQLite.

Não há evidência de que o registro JSON atual seja automaticamente convertido em fato no Livro ou em cristal SQLite com a mesma identidade e proveniência.

## 2. Testes do contrato isolado

No pacote R5 extraído, executei com `-W error::ResourceWarning`:

```sh
PYTHONPATH=.:tests python -W error::ResourceWarning -m unittest -v \
  tests.test_nanomol_v060_fundamentos \
  tests.test_nanomol_v060_pulso_orbital \
  tests.test_nanomol_v060_consolidado \
  tests.test_a25_correcoes
```

**Resultado: 39 testes aprovados, zero falhas e zero ResourceWarnings.**

Isso demonstra o comportamento isolado de identidade, fontes, refutação, relações, rollback, sinais e pulso. Não demonstra persistência nem integração com o runtime.

Somados aos dois grupos R5 anteriores (23 + 48), temos **110 testes focados aprovados** em três execuções independentes com warnings de recurso tratados como erro. A suíte completa de 1.508 casos continua pendente.

## 3. Contrato recomendado para a integração

Antes de conectar módulos, definir um evento empírico versionado com:

| Campo | Finalidade |
|---|---|
| `event_id` | Idempotência; o mesmo resultado não pode ser contado duas vezes. |
| `session_id` / `correlation_id` | Relacionar análise, proposta, execução e feedback. |
| `target_fingerprint` | Identificar programa/artefato por hash, não apenas pelo nome. |
| `source_id` | Distinguir fontes independentes de repetições da mesma fonte. |
| `event_type` | Observação, hipótese, proposta, ação confirmada, resultado ou refutação. |
| `outcome` | `success`, `failure`, `partial` ou `unknown`. |
| `evidence_refs` | Logs, diagnóstico, testes e hashes que sustentam a observação. |
| `hypothesis_id` / `repair_id` | Rastrear a hipótese e a solução candidata. |
| `runtime_context` | Wine/Proton, versão, ambiente e parâmetros relevantes. |
| `sequence` | Ordem determinística para replay, além da data informativa. |

### Regras de promoção

- Uma execução gera observação; não transforma hipótese em fato automaticamente.
- Duas observações repetidas da mesma fonte não são duas corroborações.
- Resultado parcial permanece inconclusivo.
- Refutação deve apontar evidência e fonte; não apagar o histórico.
- Cristalização exige vínculo a fatos/evidências, não apenas um rótulo de sucesso.
- Aplicação de reparação continua exigindo autorização; a coleta de feedback não autoriza alterações futuras automaticamente.

## 4. Persistência e arquitetura proposta

1. Manter `LivroDeFatos` como modelo de domínio determinístico.
2. Criar um adaptador/repositório de persistência, sem espalhar SQL pelos módulos.
3. Registrar eventos de forma append-only, com chaves únicas para idempotência.
4. Reconstruir fatos e estado de pulso por replay ou snapshot versionado.
5. Ligar cada cristal a `fact_id`, `event_id` e `repair_id` que justificam sua criação.
6. Definir uma única fonte de verdade para fatos e resultados; o JSON universal pode permanecer como exportação compatível durante a migração, mas não como segundo registro concorrente.
7. Executar cenários em banco temporário e testar reinício, rollback, repetição e conflito.

Antes de escolher a localização final das tabelas, verificar o schema e a política de migração do `CristalizadorMolecular`. Não abrir outro banco sem decidir como a consistência entre fatos e cristais será garantida.

## 5. Riscos de domínio a cobrir

- `_canon()` aceita objetos não JSON por meio de `repr`; objetos com representação instável podem produzir IDs não reproduzíveis. Definir payload JSON canônico ou rejeitar tipos não suportados.
- O payload de `Fato` pode conter estruturas mutáveis mesmo com dataclass congelada. Copiar/congelar payload na entrada e na saída.
- Eventos e fontes precisam de identidade estável e deduplicação.
- Replay após rollback precisa preservar a época e o cursor do escalonador.
- O estado derivado dos cristais não pode contradizer refutações posteriores.

## 6. Critério de aceite ponta a ponta

Um teste em diretório temporário deverá executar:

1. registrar um resultado real simulado como evento com evidência e fingerprint;
2. criar fato observado com fonte identificável;
3. corroborar com fonte independente ou refutar com resultado negativo;
4. promover apenas quando a regra de evidência permitir;
5. cristalizar solução ligada aos fatos e eventos que a sustentam;
6. reiniciar o repositório e reconstruir a mesma identidade/estado;
7. propor reparação, exigir confirmação explícita e registrar resultado;
8. demonstrar que feedback parcial não vira sucesso e que repetição do mesmo evento é idempotente.

Até esse teste existir, a integração do Livro de Fatos com o runtime permanece **não concluída**.
