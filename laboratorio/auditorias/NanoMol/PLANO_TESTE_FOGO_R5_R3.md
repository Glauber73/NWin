# Plano de teste de fogo — NanoMol 0.6.0-alpha28 R5/R3

## Objetivo
Executar no GitHub Actions uma validação reprodutível do pacote R5/R3, sem substituir os arquivos do projeto principal. O workflow reconstitui a R5/R3 a partir do ZIP imutável R5/R1 incluído em `release-staging/`, aplica o patch versionado e valida o manifesto SHA-256 da revisão resultante.

## Cobertura
- Reconstrução do pacote e verificação do hash da base e do manifesto R5/R3.
- `compileall`, sintaxe dos scripts shell e JavaScript inline.
- inicialização headless do Nano Shell e validação do JSON de status.
- inventário completo dos testes.
- bateria smoke ou suíte completa com `ResourceWarning` tratado como erro e timeout individual.
- artefatos de evidência: toolchain, dados do runner, log pytest, JUnit, inventário e tempo/RSS.

## Alterações funcionais R5/R3
1. Seleção múltipla por checkbox na Estante, nos modos Cards e Tabela.
2. Selecionar todos os itens elegíveis e usar a ação de exclusão em lote associada ao botão Apagar.
3. Itens em execução não podem ser marcados ou removidos em lote; validação e persistência ficam sob o mesmo lock.
4. Exclusão em lote altera apenas o catálogo/atalhos NanoCore. Não apaga executáveis, prefixos Wine, saves, backups, relatórios ou logs.
5. Seleção não força redesenho integral da Estante a cada clique.
6. Cache do catálogo de aplicativos, filtragem em memória e debounce da pesquisa do Shell.
7. Cache temporário do diagnóstico agregado do Shell; indicadores de processos continuam atualizados.

## Resultado local reproduzido
- Bateria focada: 114 aprovados, 4 ignorados.
- Coleta total: 1.587 testes.
- `compileall`, sintaxe Bash e `node --check`: aprovados.
- Suíte completa local: não concluída dentro do limite de execução do ambiente. Não classificada como aprovada ou como falha total.
- Qt gráfico real e jogos/Wine/Proton em hardware físico: ainda não validados.

## Ensaio de campo
O pacote inclui `tools/teste_campo_r5_r3.sh`. No computador de campo, executar:
```bash
./tools/teste_campo_r5_r3.sh --suite smoke --qt none
```
Para tentar toda a suíte, usar `--suite full`. Para exercitar uma instalação Qt disponível, usar `--qt pyqt5` ou `--qt pyqt6`. O script não instala dependências nem altera a instalação real; os dados e resultados ficam isolados.

## Critérios de leitura
- A execução smoke do GitHub deve terminar verde e os artefatos precisam ser inspecionados.
- A suíte full não é considerada aprovada se for cancelada ou atingir timeout.
- Os testes de campo são necessários para validar ambiente gráfico, comportamento de seleção com biblioteca grande e integração com os executáveis reais.
- A R5/R3 mantém a identidade do produto `0.6.0-alpha28`; R5/R3 é identificador da revisão, não nova versão alpha.
