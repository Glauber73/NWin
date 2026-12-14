# Preparação técnica — inventário inicial da alpha28 R4

**Data:** 13/12/2026  
**Pacote analisado:** `NanoMol_alpha28_auditoria_fundacao_R4.zip`  
**Versão declarada:** `0.6.0-alpha28`  
**Ambiente desta inspeção:** Linux x86_64, Python 3.13.5  
**Escopo:** inventário, integridade e análise sintática sem executar a suíte.

## 1. Integridade do pacote

SHA-256 observado para o ZIP R4:

```
c597966d709cc9de930ea9f823a2d2ee5b0dfd932e84a69a6fa7a379cd8f6c00
```

O valor coincide com o manifesto `NanoMol_alpha28_auditoria_fundacao_R4_SHA256SUMS.txt`.

Versão declarada no arquivo `VERSION`: `0.6.0-alpha28`.

## 2. Inventário de código

- Arquivos Python encontrados: **339**.
- Arquivos Python analisados com `ast.parse`: **339**.
- Erros de sintaxe encontrados: **0**.
- Arquivos relacionados a testes identificados pela busca de nomes/pastas: **204** na contagem de inventário por caminho.
- Crate Rust: `rust_core`.
- Fontes Rust encontradas: `caderno.rs`, `energia.rs`, `lib.rs`, `main.rs`, `neuronio.rs`.
- Testes Rust de contrato: `rust_core/tests/abi_contract.rs`.
- Configuração Python encontrada: `requirements.txt`.
- Configuração Rust: `rust_core/Cargo.toml`.

A contagem de arquivos de teste por padrão de caminho não deve ser confundida com o número de casos de teste executáveis. A suíte documentada no R4 registra 1.508 casos em 201 módulos.

## 3. Limites do ambiente de análise

- Python 3.13.5 está disponível.
- `cargo` não foi encontrado.
- `rustc` não foi encontrado.
- Portanto, não foi possível compilar ou executar os testes Rust neste ambiente.
- A análise sintática Python não executa módulos, não importa dependências e não prova o comportamento em runtime.

## 4. Resultado desta inspeção

| Verificação | Resultado | Significado |
|---|---|---|
| SHA-256 do ZIP R4 | PASS | pacote coincide com o manifesto |
| Versão declarada | PASS | 0.6.0-alpha28 |
| Parse sintático Python | PASS | 339/339 arquivos sem erro sintático |
| Testes Python | NOT RUN | não executados nesta inspeção |
| Compilação Rust | BLOCKED | toolchain ausente neste ambiente |
| ABI Rust/Python nativa | NOT RUN | depende de biblioteca compilada |

**Conclusão:** a preparação está consistente para avançar ao snapshot de validação e à execução no GitHub Actions. Não declarar a suíte funcional aprovada com base apenas na análise sintática.

## 5. Próximo passo

Criar no NWin um snapshot isolado da fonte R4, acompanhado de manifesto SHA-256 por arquivo e identificação do ZIP de origem. Só então habilitar workflows. O snapshot deve preservar o código original; correções futuras serão feitas em commits separados e cobertas por regressões.
