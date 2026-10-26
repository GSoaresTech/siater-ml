# ADR 0001: Registro de Decisões em ADRs

- **Status:** Aceito
- **Data:** 2026-10-26
- **Issue:** #1
- **Responsáveis:** @GSoaresTech

## Contexto

A diretriz da disciplina exige que a equipe justifique a seleção de variáveis (item 6), cada procedimento de pré-processamento (item 8) e cada decisão de validação cruzada, *Grid Search* e métrica (item 9). Com cinco pessoas trabalhando em paralelo, essas justificativas tendem a ficar espalhadas em células de notebook, comentários de PR e conversas, e se perdem até a documentação final e a apresentação.

## Opções Consideradas

1. **Justificativas só nos notebooks.** Fica perto do código, mas é difícil de achar e cada notebook escreve de um jeito.
2. **Um arquivo único de decisões.** Fácil de criar, mas vira um texto longo sem histórico claro de quando e por que cada decisão mudou.
3. **ADRs (*Architecture Decision Records*).** Um arquivo curto por decisão, com formato fixo e numeração sequencial, revisado no PR da Issue que originou a decisão.

## Decisão

Adotamos ADRs em `docs/adr/`, no formato de `0000-template.md`, porque o formato obriga a registrar as opções descartadas, que é justamente o que a diretriz pede para justificar.

## Consequências

- Cada decisão metodológica relevante passa a ter um ADR no PR da sua Issue.
- A seção de Metodologia da documentação (#26) e o fluxograma (#21) são escritos a partir dos ADRs aceitos.
- Mudar de ideia exige um novo ADR que substitui o anterior, o que preserva o histórico para explicar a evolução do projeto na apresentação.
