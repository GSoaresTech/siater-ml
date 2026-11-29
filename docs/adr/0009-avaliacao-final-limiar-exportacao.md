# ADR 0009: Avaliação final, limiar de decisão e exportação

- **Status:** Substituído por [ADR 0010](0010-final-model-and-decision-threshold.md)
- **Data:** 2026-11-29
- **Issue:** #19
- **Responsáveis:** @GSoaresTech

## Contexto

As Issues #14 a #19 definem o fluxo de modelagem do projeto. O ADR 0008 mantém AUPRC como métrica do Grid Search, `CV` estratificada com 5 folds e AUPRC como métrica independente do limiar. Este registro decide como avaliar os modelos na base reservada e como transformar a probabilidade em classe.

O treino tem 58.023 linhas e 4.168 fatais. O teste tem aproximadamente 14.506 linhas e cerca de 1.042 fatais. Os resultados existentes são: baseline 0,0718335816 de AUPRC CV, Regressão Logística 0,3167592686, Árvore 0,2897756544, KNN 0,2690995332 e Random Forest 0,3221018234. Estes números são da validação cruzada dos artefatos existentes, não do teste.

## Regra de escolha do modelo final

Só a métrica de CV decide o modelo. Primeiro vence a maior média de AUPRC. Entre modelos com média dentro de um desvio-padrão do melhor, vale a ordem de menor complexidade: Regressão Logística, Árvore de Decisão, Random Forest e KNN. Empates determinísticos usam essa ordem e depois o nome.

Com a tabela atual, Random Forest e Regressão Logística estão próximos: o Random Forest tem média maior, mas a diferença deve ser confrontada com seu desvio. O tamanho do arquivo e a latência são consequência da exportação e não mudam a escolha feita pela Issue #19. **Preencher com a saída do notebook 05a:** modelo escolhido, média, desvio e tamanho do arquivo.

## Critério do limiar

O limiar é o custo empírico mínimo nas previsões fora da dobra do treino. A grade vem das próprias probabilidades; não se assume calibração. Em empate, vence o maior limiar. O teste não participa da escolha.

O cenário conservador usa o falso positivo no limite superior da faixa do README, R$ 1.150 por saída, e o falso negativo no custo médio de vítima ferida, R$ 120.000. A faixa do falso positivo vai de R$ 650 a R$ 1.150. O custo citado para óbito é R$ 660.000. Estes valores são estimativas sem fonte conferida (Issue #27), portanto não são tratados como custos aferidos.

A análise de sensibilidade usa razões custo_fn/custo_fp iguais a 10, 30, 100, 300 e 1000. Ela registra limiar, fração sinalizada, sensibilidade, especificidade, precisão e custo.

**Preencher com a saída do notebook 05a:** limiar escolhido, custo conservador, fração sinalizada, sensibilidade, especificidade e precisão no limiar escolhido.

## Alternativas rejeitadas

1. Limiar fixo em 0,5: convenção não derivada dos custos e pouco apropriada às probabilidades desequilibradas.
2. Maximizar F1 ou F2: não usa diretamente os custos de FP e FN e depende do limiar observado.
3. Limiar teórico C_FP/(C_FP+C_FN): exigiria probabilidades calibradas e uma razão de custos já confirmada.
4. Escolher modelo ou limiar no teste: violaria a disciplina metodológica da Issue #19.

## Consequências

A Issue #20 pode reportar os modelos no teste nacional reservado e no recorte de Pernambuco sem alterar o limiar. A Issue #25 aplica probabilidade, limiar e classe pelo Pipeline exportado. A interface depende do pacote `src`, especialmente `src.pipeline`, no caminho do Python.

Se a Issue #27 corrigir os custos, reexecutar apenas a seção do limiar no notebook e atualizar este ADR não exige novo ajuste dos hiperparâmetros ou nova avaliação do modelo no teste.

## Limitações

- Custos sem fonte conferida.
- Otimismo leve porque hiperparâmetros e limiar usam a mesma CV em etapas sucessivas.
- Tamanho finito do teste, cerca de 14.506 linhas.
- Avaliação sem reamostragem da Issue #18.
- Probabilidades não necessariamente calibradas.
- Comparação com o recorte de Pernambuco requer cuidado com o piso da AUPRC.

## Pontos em aberto

- Confirmação da equipe sobre o status deste ADR.
- Confirmação dos custos pela Issue #27.
- Preencher modelo final, limiar, métricas e tamanho do artefato com a saída do notebook 05a.
- Reinício completo do notebook 04c pelo autor da Issue #17, por sua célula não ter sido executada do início.
