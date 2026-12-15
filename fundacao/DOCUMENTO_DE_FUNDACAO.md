# Documento de Fundação — [NOME A DEFINIR]

**Estado:** Fundação v0.1 (proposta para aprovação do fundador)
**Linhagem:** estuda o ecossistema MicroBox → Microbox10 → nanocore → nanomol; herda **lições e conceitos**, nenhum arquivo.
**Princípio da fundação:** nada deste documento é remontagem. Cada conceito abaixo existe porque a trajetória inteira dos protótipos o exige — e está registrado de onde veio a lição.

---

## 1. Visão

> Um sistema que analisa um programa de qualquer OS e **sintetiza** uma base de execução para Linux — e que aprende com cada análise, tornando cada execução seguinte mais rápida, mais correta e mais completa.

O produto permanente é a **base de conhecimento** (o Dicionário de Necessidades). O código é o instrumento: substituível, regenerável, descartável. Os protótipos provaram isso empiricamente: os launchers morreram um a um; os 631 relatórios verificados continuam valendo mais que todo o código já escrito.

### O que este projeto NÃO é
- **Não é um emulador** e não reimplementa Wine/Proton/DXVK — orquestra e, no alto da escada, sintetiza peças.
- **Não é um launcher** que decide qual runner usar. É uma fábrica de bases de execução.
- **Não é uma quimera** de protótipos anteriores. É um organismo novo, nascido do estudo deles.
- **Não é só Windows.** Windows (formato PE) é o primeiro frontend; ELF e Mach-O entram depois como frontends novos, sem tocar no núcleo.

---

## 2. Modelo conceitual

```
PROGRAMA (PE, ELF, Mach-O…)
    │
    ▼
┌─────────────────────────────────┐
│   DICIONÁRIO DE NECESSIDADES    │  ← núcleo de dados; formato neutro de OS
│   (o que o programa exige)      │
└─────────────────────────────────┘
    │
    ▼
┌─────────────────────────────────┐
│   SÍNTESE DA BASE EXECUTÁVEL    │  ← escada de níveis: decl. → shims → tradução
└─────────────────────────────────┘
    │
    ▼
 EXECUÇÃO VERIFICADA → EVIDÊNCIA → APRENDIZADO
        (fecha o loop; refina o Dicionário e a síntese futura)
```

### 2.1 O Dicionário de Necessidades (centro do projeto)
Cada programa analisado recebe uma entrada viva: o conjunto de necessidades que o programa impõe ao ambiente, cada uma com **estado de evidência**. Necessidades não são "imports de DLL" — são declarações neutras de OS (ex.: `requer: api.graphics.d3d11`, `requer: runtime.msvc.2015`, `requer: fs.writableUserData`, `prefers: gpu.vulkan`).

### 2.2 A escada de síntese (controle de escopo por design)
| Nível | O que sintetiza | Status no projeto |
|---|---|---|
| **N1 — Declarativo** | Config, overrides, variáveis de ambiente, verbos (winetricks), escolha de runner | Marco inicial |
| **N2 — Shims gerados** | Glue code para necessidades não cobertas por substrato existente | Horizonte |
| **N3 — Tradução** | Recompilação/levantamento de código para necessidades estruturais | Trilha de pesquisa separada |

Cada nível só é tentado quando o anterior está esgotado **e comprovado**. O sistema cresce por baixo, um nível de cada vez, sempre com execução funcionando.

---

## 3. A Tríade como órgão de aprendizado

O conceito da Tríade (percepção → memória/julgamento → decisão) é preservado como **órgão do organismo novo**, destilado ao que funcionou — comprovado pelas métricas honestas do acervo (Julgador 86,94% nos decididos; abstenção como virtude; falso-OK medido e combatido):

### 3.1 Percepção
Extrai os sinais que alimentam o Dicionário: formato, arquitetura, imports, engine, empacotamento, entropia — e depois, os sinais vivos de execução (logs, crashes, desfechos). Separa sinal de ruído com uma lista explícita de `NOISE_HINTS` (a prática que manteve o dataset limpo).

### 3.2 Memória e Julgamento
- **Caderno**: toda evidência cronológica, com peso logarítmico (`1 + ln(n)`) e decaimento temporal; desfecho em 3 estados (`0 não funcionou / 1 parcial / 2 funcionou`).
- **Julgador**: pondera memória + percepção para recomendar; tem **zona de abstenção honesta** — quando a evidência conflita ou é insuficiente, abstém-se e pede experimento, nunca inventa.
- **Confiança mensurável**: distribuição das hipóteses via Boltzmann com entropia normalizada `H(P) ∈ [0,1]`; `H(P)` alto = incerteza declarada, não confiança fingida.

### 3.3 Decisão e Síntese
A DSL de átomos (a ideia mais avançada do acervo, aqui no seu papel correto) **é** a linguagem da base declarativa N1: cada receita é um pacote de átomos (`override`, `env`, `verbo`, `runner`, `winver`…) com energia/confiança associada. Na síntese, os átomos param de ser "receitas de contorno" e passam a ser **o conteúdo gerado** da base de execução.

### 3.4 O que a Tríade ganha de novo neste organismo
1. **Experimento controlado**: a condição que faltou no acervo (57% do dataset era "não funcionou" sem causa isolada). Execuções de aprendizado rodam em sandbox com variáveis isoladas — cada falha vira causa, não ruído.
2. **Aprendizado que melhora a síntese**: no acervo, o loop aprendia "qual runner tentar de novo". Aqui, o loop refina o **Dicionário** — a mesma evidência serve para todas as execuções futuras e para todos os níveis da escada.
3. **Barreira antimentira orgânica**: nenhum átomo entra no Dicionário sem estado de evidência; a síntese nunca emite um nível que não provou.

---

## 4. Regras estruturais (inegociáveis)

1. **O núcleo não executa e não conhece OS.** Manipula dicionários e coordena a síntese. Parsers, runners e substratos são módulos periféricos substituíveis.
2. **Necessidade nova = molécula nova, nunca um `if` no núcleo.** (Lição do monólito: v6→v102→execute.py com 1.766 linhas — cada geração reconstruiu o monólito; aqui isso é proibido por lei.)
3. **Nada entra na base sem evidência verificada.** Todo número é de execução real, com comando e dataset explícitos. (Protocolo de Pesquisa, Regra de Ouro.)
4. **Todo nível de síntese é opcional e independente.** Sem Rust, sem LLM, sem GPU, o sistema funciona — e degrada com honestidade, não com erro.
5. **A base de conhecimento é permanente; o código é descartável.** Versões do código são liberadas imutáveis (acervo); a base só cresce com auditoria.
6. **Estados de evidência obrigatórios:** `OBSERVADO`, `INFERIDO`, `CONFIRMADO_EM_TESTE`, `DESCONHECIDO`. `DESCONHECIDO` é um valor honrado, não uma falha.
7. **Analisar antes de executar.** A análise estática jamais inicia o alvo; execução é fase separada, autorizada e verificada.
8. **IA nunca é autoridade final.** Julga, abstém-se, sugere — a decisão estrutural é do sistema de evidência, e a execução, do usuário.

---

## 5. Dicionário de Necessidades — formato v0

```json
{
  "schema": "necessidades/v0",
  "programa": {
    "sha256": "<hash do binário principal>",
    "formato": "pe|elf|macho",
    "arquitetura": "x86|x86_64|arm64",
    "frontend": "windows"
  },
  "necessidades": [
    {
      "id": "api.graphics.d3d11",
      "estado": "OBSERVADO",
      "evidencia": ["import: d3d11.dll"],
      "confianca": 0.9
    },
    {
      "id": "runtime.msvc.2015-2022",
      "estado": "INFERIDO",
      "evidencia": ["import: VCRUNTIME140.dll"],
      "confianca": 0.7
    }
  ],
  "sintese": {
    "nivel": 1,
    "atomos": [
      { "op": "verbo", "valor": "vcrun2022", "estado": "CONFIRMADO_EM_TESTE" },
      { "op": "override", "alvo": "d3d11", "valor": "n,b", "estado": "CONFIRMADO_EM_TESTE" }
    ],
    "runner": { "escolha": "proton:latest", "estado": "CONFIRMADO_EM_TESTE", "abstencao": null }
  },
  "historico": [
    { "data": "<iso8601>", "desfecho": 2, "ambiente": "<host resumido>",
      "evidencia": "<caminho do relatório>", "peso": 1.69 }
  ]
}
```

Regras do formato:
- `estado` e `confianca` são **obrigatórios** em toda necessidade e em todo átomo.
- `abstencao` preenchido quando o Julgador não recomenda (com motivo: `conflito_memoria`, `evidencia_insuficiente`, `entropia_alta`).
- `historico` é acrescentado, nunca reescrito (o Caderno).
- Nenhum campo de opinião sem evidência apontada.

---

## 6. Marco inicial M0 — pequeno, executável, verificável

**Objetivo:** fechar o loop completo uma vez, no nível 1, de ponta a ponta.

1. Analisar um `.exe` alvo (PE) → gerar entrada no Dicionário com necessidades `OBSERVADO`/`INFERIDO`.
2. Sintetizar a base declarativa N1 (pacote de átomos + runner) com confiança `H(P)` explícita.
3. Executar em ambiente de teste com sandbox mínimo, variáveis isoladas e relatório estruturado.
4. Verificar o desfecho (3 estados) e **escrever de volta** no Dicionário (peso, decaimento, evidência).
5. Re-executar a síntese: a segunda recomendação **deve refletir o aprendizado da primeira** (ou a abstenção honesta, se conflito).

**Critérios de aceitação do M0:**
- [ ] A análise estática nunca executa o alvo (`execution_performed: false` no relatório de análise).
- [ ] Todo átomo sintetizado carrega `estado` de evidência.
- [ ] O loop 3→4→5 altera o Dicionário de forma auditável (diff visível, histórico acrescido).
- [ ] Zero dependência obrigatória além da biblioteca padrão para o núcleo.
- [ ] Suíte de testes do núcleo verde, incluindo: análise de PE malformado, necessidade sem evidência, abstenção do Julgador, decaimento de memória.

**O que o M0 NÃO promete:** jogos AAA funcionando, nível 2/3, outros OS, GUI. Promete o organismo vivo de ponta a ponta.

---

## 7. Horizontes (fora do escopo do M0, em ordem)

- **H1 — F1:** mais frontends de necessidades (engine, anti-cheat, áudio); mais programas verificados; base N1 madura.
- **H2 — N2:** shims gerados para necessidades não cobertas (glue code com teste de paridade ≤ 1e-12 quando numérico).
- **H3 — N3:** trilha de pesquisa de tradução/recompilação, isolada do tronco, só promovendo com o gate de ganho líquido acima do ruído e sem aumentar falso-OK.
- **H4 — Multi-OS:** frontends ELF e Mach-O reutilizando o mesmo Dicionário — a prova de que o núcleo é neutro.

---

## 8. Mapa de módulos

O projeto é um conjunto de **moléculas** organizadas em 7 módulos com contratos explícitos. Dependências só apontam para dentro do DAG (setas significam "importa/consome"); nenhuma volta, nenhum atalho entre módulos que pulam o núcleo.

```
                  ┌────────────────┐
                  │   INTERFACE    │  (CLI + GUI — mesma fachada)
                  └───────┬────────┘
                          ▼
                  ┌────────────────┐
                  │     NÚCLEO     │  (coordenação + Dicionário)
                  └──┬────┬────┬───┘
             ┌───────┘    │    └────────┐
             ▼            ▼             ▼
      ┌───────────┐ ┌──────────┐ ┌──────────────┐
      │    IA     │ │   MOTOR  │ │ FERRAMENTAS  │
      │ (Tríade)  │ │          │ │              │
      └─────┬─────┘ └────┬─────┘ └──────┬───────┘
            │            │              │
            └────────────┼──────────────┘
                         ▼
                  ┌────────────────┐      ┌──────────────┐
                  │ ARMAZENAMENTO  │◄─────│ CAPACIDADES  │
                  └────────────────┘      └──────────────┘
```

### 8.1 Os 7 módulos

| Módulo | Responsabilidade única | Não faz | Depende de |
|---|---|---|---|
| **NÚCLEO** | Mantém o Dicionário de Necessidades; coordena análise → síntese → verificação; aplica as regras estruturais | Executar, analisar binários, conhecer OS | Armazenamento |
| **IA (Tríade)** | Percepção, Caderno, Julgador, abstenção, `H(P)`; alimenta e aprende do Dicionário | Executar, tocar no sistema | Núcleo, Armazenamento |
| **MOTOR** | Execução controlada: sandbox, runners, verificação de desfecho, encerramento e limpeza | Decidir *o que* executar (decide só *como*) | Núcleo, Armazenamento |
| **FERRAMENTAS** | Análise estática plugável: parsers de formato (PE, ELF, Mach-O), entropia, engine, assinaturas | Executar o alvo, escrever no Dicionário (só propõe) | Núcleo |
| **ARMAZENAMENTO** | Base de conhecimento, acervo imutável, relatórios, logs; atomicidade de escrita | Interpretar nada | — (é a raiz dos dados) |
| **CAPACIDADES** | Extensões opcionais com degradação honesta: aceleração Rust, LLM, OCR, telemetria avançada | Ser requisito de nada no núcleo | Contratos do módulo que estende |
| **INTERFACE** | CLI e GUI reutilizando os mesmos serviços (nunca um segundo núcleo); mensagens com causa + evidência + próximo passo | Conter lógica de negócio | Núcleo |

### 8.2 Contratos
- Todo módulo se comunica por **contratos de dados versionados** (o formato `necessidades/v0` é o primeiro).
- **Necessidade nova = molécula nova** dentro do módulo certo; o módulo cresce por arquivos novos com contrato próprio, nunca por `if` no coordenador.
- **CAPACIDADES é o único lugar onde nasce a ambição.** Se uma capacidade se tornar essencial, é promovida a módulo por decisão documentada — nunca infiltrada.

### 8.3 Tudo dentro da pasta local do projeto

O projeto é **autossuficiente**: tudo o que ele necessita e cria vive numa única raiz (`$PROJETO_HOME`, configurável, ex.: `~/meuprojeto`). Nada escapa para fora sem ser um `tmp/` descartável ou uma capacidade autorizada:

```
$PROJETO_HOME/
├── base/                  # O PRODUTO. Dicionário de Necessidades
│   ├── programas/         #   uma entrada por programa (JSON por sha256)
│   └── indice.sqlite      #   índice consultável (opcional, derivável)
├── acervo/                # releases de código imutáveis + hashes
├── relatorios/            # evidências por execução (imutáveis, acrescentáveis)
├── aprendizado/           # caderno consolidado, métricas do Julgador, curas promovidas
├── sandbox/               # raízes descartáveis de execução (limpas após cada rodada)
├── ferramentas/           # binários/ferramentas detectadas ou trazidas (com hash)
├── configuracao/          # preferências, contratos habilitados, capacidades ativas
├── logs/                  # logs operacionais rotativos
└── tmp/                   # descartável; pode ser apagado a qualquer momento
```

Regras da raiz:
1. `base/` é permanente e auditável; `tmp/` e `sandbox/` são sempre destruíveis sem perda.
2. `relatorios/` e `acervo/` só crescem — nunca reescrever.
3. A raiz inteira é portável: copiar a pasta = copiar todo o conhecimento do projeto.
4. Nenhuma escrita fora de `$PROJETO_HOME` sem ser via CAPACIDADES com autorização explícita (prefixos de jogo e runners do sistema são lidos, não possuídos).

---

## 9. Pipeline de execução

O ciclo de vida de um programa no sistema. Cada fase pertence a um módulo; o Núcleo coordena as transições.

```
ANÁLISE → SIMULAÇÃO → DIAGNÓSTICO → EXECUÇÃO ─┬─ falhou ──► repetir (novo plano, aprendizado aplicado)
   │            │           │            │      └─ funcionou ► OBSERVAÇÃO CONTÍNUA
   │            │           │            │                         │
   └────────────┴───────────┴────────────┴─────────────────────────┘
                                ▼
                  RELATÓRIO OBRIGATÓRIO (formulário versionado)
                                ▼
              ARMAZENAMENTO → APRENDIZADO → próxima execução melhor
```

| Fase | Módulo responsável | O que acontece |
|---|---|---|
| **1. ANÁLISE** | FERRAMENTAS + IA (Percepção) | Estática do binário → proposta de necessidades ao Dicionário. Nunca executa o alvo. |
| **2. SIMULAÇÃO** | MOTOR | Pré-voo em ambiente isolado: valida a síntese N1 contra o Dicionário antes de tocar no alvo (o "simular_planos_prevoo", agora fase formal). |
| **3. DIAGNÓSTICO** | IA (Julgador) | Julga evidências da simulação e do histórico: recomenda, ajusta átomos ou **abstém-se honestamente** (`H(P)` explícito). |
| **4. EXECUÇÃO** | MOTOR | Execução controlada e autorizada com sandbox mínimo. |
| **5. OBSERVAÇÃO** | IA (vigia) | Se funcionou: monitoramento contínuo com lista viva de erros detectados em tempo real. |
| **6. RELATÓRIO** | NÚCLEO → ARMAZENAMENTO | Formulário obrigatório gravado; erros listados alimentam a correção da próxima execução. |

**A lei do loop:** se falhou, a repetição não é a mesma execução de novo — é a execução **anterior + diagnóstico**. Cada tentativa deve ter plano diferente, justificado pelo relatório da anterior. Repetir idêntico é bug.

### 9.1 Formulário obrigatório do relatório (schema versionado)

```json
{
  "schema": "relatorio/v1",
  "programa": { "sha256": "…", "nome": "…", "frontend": "windows" },
  "fases": {
    "analise":     { "realizada": true,  "resumo": "…" },
    "simulacao":   { "realizada": true,  "resumo": "…" },
    "diagnostico": { "realizada": true,  "h_p": 0.70, "abstencao": null },
    "execucao":    { "realizada": true,  "sandbox": "…" }
  },
  "sintese_aplicada": { "nivel": 1, "atomos": ["…"], "runner": "…" },
  "desfecho": 2,
  "erros_detectados": [
    { "assinatura": "vram-ocupada", "ocorrencias": 3, "primeiro_ts": "…", "evidencia": "…" }
  ],
  "duracao_s": 41.2,
  "limpeza": { "processos_restantes": 0, "sandbox_removido": true },
  "aprendizado": { "dicionario_alterado": true, "curas_promovidas": [], "condenacoes": [] }
}
```

Regras: campos obrigatórios ausentes = relatório inválido (a execução não conta para o aprendizado); erros detectados sempre por assinatura canônica (o vocabulário do dataset: `vram-ocupada`, `crash-precoce`…), nunca texto cru; o relatório é imutável depois de gravado.

## 10. Interface

Web local (loopback, ex.: `127.0.0.1`), com Bridge auditada — padrão herdado do estudo da nanoUI (`nanocore/ui/nova_interface.html`, alpha41–44: auditoria de 211 IDs de DOM, 64 ações HTML, 65 ações Bridge, ok=True).

### 10.1 Abas

| Aba | Conteúdo |
|---|---|
| **Log de Execução** | Saída viva da execução em andamento (stdout/stderr filtrados por NOISE_HINTS). |
| **IA** (ao lado do Log) | Painel de transparência da Tríade: o que ela percebeu, hipóteses em disputa com `H(P)`, átomos escolhidos e por quê, abstenções com motivo, curas promovidas/condenadas. A IA nunca atua em silêncio. |
| **CLI / Agente** | Terminal-conversa (no estilo de uma sessão com um agente) onde o usuário usa a IA como agente com acesso ao catálogo de ferramentas do sistema. |
| **Biblioteca** | Programas analisados, estado do Dicionário por programa, histórico de execuções. |
| **Relatórios** | Formulários das execuções, consultáveis e filtráveis. |
| **Configuração** | Capacidades ativas, contratos habilitados, raiz `$PROJETO_HOME`. |

### 10.2 A lei "uma fachada, um catálogo" (lição da alpha45 do nanomol)

CLI, aba Agente, Bridge e botões da GUI operam **sobre o mesmo catálogo de ferramentas** (o conceito `DepositoFerramentas`: catálogo lazy, despacho único e em lote, proteção anti-traversal da base). Nenhuma superfície implementa sua própria cópia da lógica — o que a nanoUI fazia bem na GUI e o roadmap alpha45 planejava unificar, aqui é lei desde o dia 1:

- O agente da aba CLI usa as mesmas ferramentas da GUI, com as mesmas permissões e o mesmo registro de auditoria.
- Ferramenta nova = uma entrada no catálogo; todas as superfícies a ganham de uma vez.
- Ações destrutivas exigem aprovação humana em qualquer superfície.

---

*Assinatura da fundação: O DICIONÁRIO É O PRODUTO. ANALISAR ANTES DE SINTETIZAR. EVIDÊNCIA ANTES DE CONFIANÇA. ABSTENÇÃO ANTES DE INVENÇÃO. O NÚCLEO NÃO CONHECE OS. O CÓDIGO É DESCARTÁVEL; O CONHECIMENTO, PERMANENTE.*
