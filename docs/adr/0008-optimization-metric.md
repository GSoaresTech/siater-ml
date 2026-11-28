# ADR 0008: Métrica de otimização, validação cruzada e critério do limiar

- **Status:** Proposto
- **Data:** 2026-11-28
- **Issue:** #14
- **Responsáveis:** @GSoaresTech

## Contexto

O item 9 da diretriz pede a definição da validação cruzada, o *Grid Search* dos hiperparâmetros e a métrica de avaliação adequada ao problema, com cada escolha justificada. O item 10 lista, entre as métricas possíveis, AUROC, F1, sensibilidade, especificidade, precisão e acurácia. Quatro Issues trabalham em paralelo (#15 a #18) e importam a métrica e a validação cruzada de `src/config.py` (CONTRIBUTING, seção 7, regra 5), então a escolha vale para todos os modelos.

**Proporção das classes.** A base tem 72.529 acidentes e 5.210 fatais, 7,18% ([ADR 0002](0002-target-variable.md)). O treino da `dividir_treino_teste()` tem 58.023 acidentes e 4.168 fatais, na mesma proporção. O *baseline* que sempre responde "não fatal" acerta 92,82% e não identifica nenhum fatal; a acurácia não serve.

**Custo dos erros.** A seção 2 do README estima:

- **falso positivo** (ambulância avançada enviada sem necessidade): de R$ 650 a R$ 1.150 por saída, além de deixar a região descoberta por até três horas (seção 1);
- **falso negativo** (vítima grave sem suporte avançado): o custo social médio de um acidente com óbito passa de R$ 660.000, contra cerca de R$ 120.000 num acidente com vítima ferida.

Esses valores ainda não foram conferidos na fonte (#27), e o segundo é o custo do acidente, não a parte dele que o suporte avançado evitaria. Por isso este ADR usa só a ordem de grandeza: basta que o suporte avançado evite cerca de 0,21% da diferença de R$ 540.000 (R$ 1.150 ÷ R$ 540.000) para o falso negativo custar mais que o falso positivo mais caro. A conclusão, uma métrica centrada na classe fatal, não depende de uma razão de custos exata. O falso positivo também tem custo, a região descoberta, então uma métrica que ignore a precisão não serve.

**Duas decisões diferentes.** O *Grid Search* compara configurações de hiperparâmetros por uma nota. O limiar de decisão transforma a probabilidade em "fatal" ou "não fatal" e só é escolhido na #19. Se as probabilidades fossem exatas, o limiar de menor custo esperado seria C_FP / (C_FP + C_FN): cerca de 0,09 se o falso negativo custasse 10 vezes mais e cerca de 0,01 se custasse 100 vezes mais. Qualquer razão plausível fica longe de 0,5, o limiar que sensibilidade, precisão, F1 e F2 usam dentro do `GridSearchCV`.

**Número de *folds*.** No treino, com `StratifiedKFold` e `RANDOM_STATE`, 5 *folds* deixam 833 ou 834 fatais em cada *fold* de validação (11.604 ou 11.605 acidentes). Com 10 *folds*, ficam 416 ou 417 fatais (5.802 ou 5.803 acidentes), e cada combinação da grade treina o dobro de vezes. O KNN (#16), que usa busca por força bruta na matriz esparsa de 784 colunas ([ADR 0006](0006-preprocessing-strategies.md)), e o *Random Forest* (#17) são os mais lentos.

## Opções Consideradas

**Métrica do *Grid Search***

| Métrica | O que premia | Depende do limiar? | Com 7,18% de fatais | Modelo sem informação |
|---|---|---|---|---|
| Acurácia | Acertos em geral | Sim | Dominada pelos não fatais | 92,82% |
| Sensibilidade (*recall*) | Fatais identificados | Sim | Prever tudo como fatal dá 100% | 0 (sempre "não fatal") ou 1 (sempre "fatal") |
| F2 (*F-beta* com beta 2) | Sensibilidade e precisão, com mais peso na sensibilidade | Sim | Avalia só o ponto de 0,5 | 0 |
| AUROC (`roc_auc`) | Fatais ordenados acima dos não fatais | Não | Os não fatais inflam a especificidade | 0,5 |
| AUPRC (`average_precision`) | Fatais no topo da ordenação, com a precisão de cada nível de sensibilidade | Não | Cada alarme falso reduz a nota | 0,0718, a proporção de fatais |

O *baseline* (`DummyClassifier(strategy="most_frequent")`) avaliado no `CV` deste ADR teve AUPRC de 0,0718 a 0,0719 por *fold*, AUROC de 0,5 e sensibilidade 0.

1. **Sensibilidade.** Mede diretamente o erro mais caro, mas é degenerada: o modelo que responde sempre "fatal" tem 100% e manda ambulância avançada a todos os acidentes. No *Grid Search*, usa o limiar 0,5.
2. **F2.** F_beta = (1 + beta²) · P · S / (beta² · P + S), em que P é a precisão e S a sensibilidade. Com beta = 2, dá mais peso à sensibilidade sem ignorar a precisão. No *Grid Search*, porém, é calculado no limiar 0,5, que a #19 vai trocar. As grades da #15 à #17 incluem `class_weight`; com o F2 a 0,5, `"balanced"` tenderia a vencer porque empurra as probabilidades para cima e mais fatais passam de 0,5, mesmo sem ordenar melhor os acidentes. O scikit-learn não tem *scorer* `"f2"`; ele sai de `make_scorer(fbeta_score, beta=2)`.
3. **AUROC.** Não depende do limiar e é a mais conhecida, mas mede os alarmes falsos pela taxa de falsos positivos, cujo denominador são os 10.771 não fatais de um *fold* de validação. Pegar 80% dos 834 fatais (667) com 10% de falsos positivos parece um ponto bom na curva ROC, com especificidade de 90%, mas são 1.077 alarmes falsos para 667 acertos, uma precisão de 38%. Cortar esses alarmes pela metade, para 539, muda a taxa de falsos positivos em 5 pontos e leva a precisão a 55%. A AUPRC enxerga essa melhora; a AUROC quase não a registra.
4. **AUPRC.** Não depende do limiar e resume a precisão em cada nível de sensibilidade, sem usar os verdadeiros negativos. Parte da proporção de fatais (0,0718), o que mostra quanto o modelo acrescenta a um sorteio. Contras: é menos conhecida que a AUROC, o piso muda com a proporção de fatais (0,1002 em Pernambuco, [ADR 0003](0003-pernambuco-scope.md)) e ela não verifica se uma probabilidade de 0,3 corresponde a 30% de fatais. O scikit-learn a calcula pela soma em degraus (`average_precision`), não pela regra do trapézio, que é otimista.

**Critério do limiar (#19)**

1. **Manter 0,5.** Não tem justificativa no problema. Sem balanceamento, com 7,18% de fatais, poucos acidentes tendem a passar de 0,5.
2. **Maior F2.** Prioriza a sensibilidade sem degenerar, porque a precisão entra na fórmula. Não exige uma razão de custos exata nem probabilidades exatas: o F2 máximo depende só da ordem das notas. O peso beta = 2 é uma convenção, não um valor derivado dos custos do README.
3. **Sensibilidade mínima** (por exemplo, 80%) com a maior precisão. É fácil de explicar ao médico regulador, mas o mínimo seria uma decisão clínica sem fonte no projeto.
4. **Menor custo esperado.** Liga o limiar diretamente aos custos, mas depende da razão exata, que espera a #27, e de probabilidades exatas, que `class_weight` e a reamostragem (#18) distorcem.

**Número de *folds***

1. **5 *folds*.** Cerca de 834 fatais por *fold* de validação, o bastante para a AUPRC de cada *fold* não depender de poucos casos. Cada combinação da grade treina 5 vezes, com 80% do treino.
2. **10 *folds*.** Cada treino usa 90% do treino, mas a validação fica com cerca de 417 fatais, e o *Grid Search* leva o dobro do tempo.

## Decisão

- **Métrica do *Grid Search*: AUPRC**, com `METRICA_OTIMIZACAO = "average_precision"`. Mede a ordenação dos fatais sem depender do limiar e cai a cada alarme falso, o que corresponde a um problema em que o falso negativo custa mais e o falso positivo não é gratuito.
- **Validação cruzada:** `CV = StratifiedKFold(n_splits=NUMERO_FOLDS, shuffle=True, random_state=RANDOM_STATE)`, com `NUMERO_FOLDS = 5`. A estratificação mantém 7,18% de fatais em cada *fold*.
- **Métricas reportadas:** `METRICAS_AVALIACAO` reúne sensibilidade, precisão, F1, F2, AUROC e AUPRC para `cross_validate`. As quatro primeiras usam o limiar 0,5 e só relatam; não escolhem hiperparâmetros.
- **Critério do limiar:** a #19 escolhe o limiar que maximiza o F2 nas previsões fora do *fold* (*out-of-fold*) do treino, obtidas com `cross_val_predict(..., cv=CV, method="predict_proba")`, nunca no teste. O valor escolhido fica no ADR da #19.

Tudo fica em `src/config.py`.

## Consequências

- A #15, a #16 e a #17 usam `GridSearchCV(..., scoring=METRICA_OTIMIZACAO, cv=CV)` e reportam `cross_validate(..., scoring=METRICAS_AVALIACAO, cv=CV)`. Quem passar `METRICAS_AVALIACAO` ao próprio `GridSearchCV` precisa de `refit="auprc"` para a escolha continuar sendo pela AUPRC.
- Como `CV` tem `random_state` fixo, toda chamada gera as mesmas partições do treino. Os quatro notebooks comparam os modelos nos mesmos *folds*, e a diferença entre eles não vem do sorteio.
- Um modelo só é útil se a AUPRC ficar bem acima de 0,0718, o valor do *baseline* da #15. No *baseline*, precisão, F1 e F2 valem 0, e o scikit-learn emite `UndefinedMetricWarning` porque não há nenhuma previsão "fatal".
- A #18 compara as estratégias de balanceamento pela AUPRC, isto é, pela ordenação. A sensibilidade e a precisão no limiar 0,5 também mudam com `class_weight` e com a reamostragem, porque as probabilidades se deslocam; esse efeito é tratado na escolha do limiar da #19.
- O piso da AUPRC depende da proporção de fatais: em Pernambuco (#20), com 10,02%, um modelo sem informação teria 0,1002. A comparação entre PE e o nacional deve considerar a distância até cada piso, não só o valor bruto.
- A AUPRC não verifica se as probabilidades correspondem às frequências reais de fatais. Se a interface (#25) mostrar a probabilidade como número, essa limitação precisa aparecer na documentação.
- Os custos do README entram só como ordem de grandeza. A decisão não muda se a #27 corrigir os valores, desde que o falso negativo continue mais caro que o falso positivo. Com os custos conferidos, a #19 pode mostrar o custo esperado do limiar escolhido para algumas razões entre os dois erros.
- `src/config.py` passa a importar o scikit-learn (`StratifiedKFold`, `make_scorer` e `fbeta_score`). A interface já precisa da biblioteca para carregar o modelo exportado.
- A validação cruzada provisória do notebook 03b usa os mesmos 5 *folds* e `average_precision`; trocar as definições locais pelo import de `src/config.py` não muda o resultado.
- **Issues afetadas:** #15, #16, #17, #18, #19, #20 e #25.
