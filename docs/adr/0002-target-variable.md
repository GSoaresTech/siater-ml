# ADR 0002: Definição do alvo e tratamento da classificação ausente

- **Status:** Proposto
- **Data:** 2026-11-01
- **Issue:** #3
- **Responsáveis:** @HeitorEmanuel

## Contexto

A análise da base nacional de 2025 contém 72.529 registros. A coluna `classificacao_acidente` tem um valor ausente (o texto `NA` é interpretado como nulo pelo pandas). O registro de `id` 652519 informa `mortos = 1`. Nos 72.528 registros com classificação preenchida, `mortos > 0` coincide com a classificação `Com Vítimas Fatais`.

Esta decisão atende aos itens 5 e 8 da diretriz da disciplina, conforme o escopo da Issue #3, que exige a análise de dados ausentes antes da modelagem.

## Opções consideradas

1. **Excluir a linha sem classificação:** usa apenas classificações preenchidas, mas descarta um desfecho conhecido.
2. **Derivar o alvo de `mortos` e manter a linha:** aproveita o registro sem imputar a classificação textual; depende da qualidade da contagem de mortos.

## Decisão

Propõe-se a segunda opção: `alvo_fatal` vale 1 quando `mortos > 0` e 0 quando `mortos = 0`. A linha sem classificação é mantida como fatal, pois registra uma morte. Valores de `mortos` ausentes ou negativos impedem a criação do alvo e devem ser investigados.

## Consequências

A base disponível para a futura divisão treino/teste tem 72.529 registros: 5.210 fatais e 67.319 não fatais. A proporção de fatais é aproximadamente 7,18%, indicando desbalanceamento. `mortos`, `classificacao_acidente` e as demais colunas de desfecho não devem ser usadas como preditoras, para evitar vazamento. A classificação ausente não é imputada; o tratamento das demais variáveis será decidido no pré-processamento, ajustado apenas no treino.

**Issues afetadas:** #8 (colunas excluídas por vazamento) e #18 (balanceamento de classes).
