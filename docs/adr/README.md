# Registro de Decisões (ADR)

Cada arquivo desta pasta registra uma decisão metodológica ou de arquitetura do projeto: o contexto, as opções avaliadas, a escolha e as consequências. O processo está em [CONTRIBUTING.md](../../CONTRIBUTING.md#8-decisões-adr) e o modelo em [0000-template.md](0000-template.md).

## Índice

| ADR | Decisão | Status | Issue |
|---|---|---|---|
| [0001](0001-record-decisions-as-adrs.md) | Registro de decisões em ADRs | Aceito | #1 |
| [0002](0002-target-variable.md) | Definição do alvo e classificação ausente | Proposto | #3 |
| [0003](0003-pernambuco-scope.md) | Critério geográfico do estudo de caso de Pernambuco | Proposto | #7 |
| [0004](0004-column-leakage-and-availability.md) | Colunas excluídas por vazamento e por indisponibilidade no chamado, incluindo `causa_acidente` | Proposto | #8 |
| [0005](0005-statistical-feature-selection.md) | Critério estatístico de seleção de variáveis | Proposto | #9 |
| [0006](0006-preprocessing-strategies.md) | Estratégias de imputação, codificação, escala e *outliers* | Proposto | #13 |
| [0007](0007-hour-as-temporal-feature.md) | `hora` como única *feature* temporal do modelo | Proposto | #13 |
| [0008](0008-optimization-metric.md) | AUPRC no *Grid Search*, 5 *folds* estratificados e maior F2 como critério do limiar | Proposto | #14 |
| [0009](0009-class-balancing-strategy.md) | Modelo sem balanceamento de classes: nem `class_weight` nem reamostragem | Proposto | #18 |
| [0009](0009-avaliacao-final-limiar-exportacao.md) | Avaliação final com limiar de menor custo (número repetido por PRs paralelos) | Substituído pelo 0010 | #19 |
| [0010](0010-final-model-and-decision-threshold.md) | Regressão Logística como modelo final, limiar pelo maior F2 e exportação em dicionário com `joblib` | Proposto | #19 |

## Decisões previstas

Decisões que as Issues abertas devem registrar. Cada uma ganha número quando o ADR for criado.

| Decisão | Issue |
|---|---|
| Tratamento dos valores raros de `tracado_via` | #12 |
