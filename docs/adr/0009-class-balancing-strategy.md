# ADR 0009: Estratégia de balanceamento de classes

- **Status:** Proposto
- **Data:** 2026-11-29
- **Issue:** #18
- **Responsáveis:** @GSoaresTech

## Contexto

O item 8 da diretriz pede que cada procedimento de pré-processamento seja justificado, e o item 11 inclui o balanceamento das classes entre as etapas da metodologia que a interface apresenta. A base tem 5.210 fatais em 72.529 acidentes, 7,18% ([ADR 0002](0002-target-variable.md)), e o treino da `dividir_treino_teste()` tem 4.168 fatais em 58.023. Em cada rodada da validação cruzada (`CV`, [ADR 0008](0008-optimization-metric.md)), o modelo treina com cerca de 46.418 acidentes, 3.334 deles fatais, e é avaliado em cerca de 11.605, com 834 fatais.

Há dois caminhos para o modelo dar mais atenção aos fatais:

- **ponderar o erro de cada classe** (`class_weight="balanced"`), sem mudar as linhas;
- **reamostrar o treino**, criando fatais sintéticos (*SMOTE*) ou descartando não fatais (*undersampling*).

A reamostragem aprende com os dados e, pela regra 3 do CONTRIBUTING, fica dentro do `Pipeline`. O `Pipeline` do `imbalanced-learn` aplica o reamostrador só no `fit`, e a validação de cada *fold* mantém a proporção real de fatais. `criar_pipeline(modelo, amostrador)` já monta esse `Pipeline` ([ADR 0006](0006-preprocessing-strategies.md)).

Dois resultados anteriores pesam na decisão. O *Grid Search* da #15 testou `class_weight` em `None` e `"balanced"` e escolheu `None` com `C = 0,1` (AUPRC de 0,3168, contra 0,3085 da melhor combinação com pesos). E o ADR 0006 previu que o SMOTE, rodando depois do *one-hot encoding*, interpolaria as colunas 0/1.

A comparação está em `notebooks/04d_balanceamento.ipynb`. As quatro estratégias usam a mesma `LogisticRegression` da #15 (`C = 0,1`, `max_iter = 1000`), os mesmos 5 *folds* e a AUPRC como critério (ADR 0008). Precisão e sensibilidade no limiar 0,5 ajudam a explicar o efeito de cada estratégia, mas não decidem, porque o limiar é escolhido na #19.

## Opções Consideradas

| Estratégia | AUPRC | Precisão a 0,5 | Sensibilidade a 0,5 | Probabilidade média fora do *fold* |
|---|---|---|---|---|
| Sem balanceamento | **0,3168 ± 0,0099** | 0,5192 ± 0,0287 | 0,0854 ± 0,0062 | 0,0720 |
| `class_weight="balanced"` | 0,3069 ± 0,0101 | 0,1971 ± 0,0038 | 0,6946 ± 0,0155 | 0,3544 |
| `RandomUnderSampler` | 0,3027 ± 0,0110 | 0,1912 ± 0,0028 | 0,7063 ± 0,0141 | 0,3731 |
| `SMOTE` | 0,3106 ± 0,0097 | 0,2071 ± 0,0019 | 0,6639 ± 0,0160 | 0,3256 |

Média e desvio-padrão entre os 5 *folds*, com `C = 0,1`. A proporção real de fatais no treino é 0,0718. Os dois reamostradores usam `sampling_strategy="auto"`, que iguala as classes.

1. **Sem balanceamento.** O modelo treina com a proporção real. Teve a maior AUPRC e ficou acima das outras três estratégias nos 5 *folds*. A probabilidade média fora do *fold*, 0,0720, acompanha a proporção real. No limiar 0,5, porém, pega só 8,5% dos fatais, e por isso depende do limiar da #19.
2. **`class_weight="balanced"`.** Multiplica o erro de cada fatal por 6,96 e o de cada não fatal por 0,54, o que iguala o peso total das classes sem mudar as linhas. A AUPRC ficou abaixo de "sem balanceamento" nos 5 *folds*, de 0,0083 a 0,0117. As probabilidades sobem, com média de 0,3544.
3. **`RandomUnderSampler`.** Mantém os 3.334 fatais do treino de cada *fold* e sorteia 3.334 dos 43.084 não fatais, descartando 92,3%. Foi a mais rápida e a de menor AUPRC, abaixo de "sem balanceamento" nos 5 *folds*, de 0,0125 a 0,0159. Com `RANDOM_STATE`, o resultado é reprodutível; entre 10 sementes, a AUPRC média variou de 0,2990 a 0,3063 (desvio de 0,0018, contra 0,0110 entre *folds*).
4. **`SMOTE`.** Cria 39.750 fatais sintéticos por *fold*, cerca de 12 para cada fatal real, interpolando entre um fatal e um de seus 5 vizinhos fatais. Superou o `class_weight` em 4 dos 5 *folds* e com as 10 sementes testadas, mas ficou abaixo de "sem balanceamento" nos 5 *folds*, de 0,0032 a 0,0089. Roda depois do *one-hot encoding*: 99,8% dos sintéticos do primeiro *fold* têm valor fracionário em alguma coluna 0/1, 55,2% têm dois `tipo_acidente` ativos ao mesmo tempo, e 5.838 são parte retos e parte em curva.
5. **`SMOTENC` antes da codificação.** Em vez de interpolar as categóricas, usa a categoria mais frequente entre os vizinhos, e com isso não cria acidentes impossíveis. Mas o `imbalanced-learn` 0.14.2 exige um *one-hot* com uma coluna por categoria e recusa o agrupamento `min_frequency=70` do ADR 0006 com `ValueError`. No primeiro *fold*, a distância entre acidentes seria calculada sobre as 2.540 categorias das 9 categóricas, inclusive municípios e UOPs com poucos registros, e o `SMOTENC` monta uma matriz densa de cerca de 39.750 × 5 × 2.540 valores. A codificação também teria de vir depois da reamostragem, fora de `criar_pipeline()`, que é compartilhado da #15 à #19, e o corte de 70 registros passaria a contar fatais sintéticos. A equipe descartou a opção.

**Sensibilidade a `C`.** As estratégias mudam o tamanho do treino, e na `LogisticRegression` do scikit-learn o erro é somado sobre as linhas, enquanto a penalidade é fixa: com o *undersampling*, o mesmo `C` regulariza cerca de 7 vezes mais, e com o SMOTE, cerca de 1,9 vez menos. Na grade de `C` da #15 (0,001 a 10), o melhor de cada estratégia foi:

| Estratégia | Melhor `C` | AUPRC | *Folds* abaixo de "sem balanceamento" no melhor `C` |
|---|---|---|---|
| Sem balanceamento | 0,1 | 0,3168 | — |
| `SMOTE` | 0,01 | 0,3145 | 3 de 5 |
| `class_weight="balanced"` | 0,03 | 0,3085 | 5 de 5 |
| `RandomUnderSampler` | 0,1 | 0,3027 | 5 de 5 |

A ordem não muda. No próprio melhor `C`, porém, o SMOTE fica a 0,0022 de "sem balanceamento", dentro da variação entre *folds*: pela AUPRC, os dois praticamente empatam.

## Decisão

**Sem balanceamento:** o modelo final usa `criar_pipeline(modelo)` sem amostrador e com `class_weight=None`. Foi a estratégia de maior AUPRC com o `C` da #15 e com o melhor `C` de cada uma, e ficou acima de `class_weight` e do *undersampling* em todos os *folds*. Contra o SMOTE no melhor `C`, que fica a 0,0022, os critérios de desempate favorecem não balancear: as probabilidades ficam na escala real (média de 0,0720, contra 0,3256), o treino não inclui acidentes impossíveis e leva cerca de metade do tempo.

O desbalanceamento continua tratado em três pontos que não mudam o treino: a AUPRC como critério e a estratificação dos *folds* (ADR 0008), e o limiar escolhido pelo maior F2 na #19.

## Consequências

- **#19:** o limiar é escolhido sobre as previsões fora do *fold* do modelo sem balanceamento. No limiar 0,5, esse modelo pega só 8,5% dos fatais, então o limiar escolhido deve ficar bem abaixo de 0,5, como o ADR 0008 previu. Um limiar calculado para um modelo balanceado não serviria para este, e vice-versa.
- **#25:** a probabilidade média do modelo sem balanceamento, 0,0720, acompanha os 7,18% de fatais. Com peso de classe ou reamostragem, a média ficaria entre 0,33 e 0,37, de 4,5 a 5,2 vezes a frequência real, e a interface não poderia apresentar o número como chance de vítima fatal. A média certa é necessária, mas não basta: a AUPRC não verifica se cada faixa de probabilidade corresponde à frequência real (ADR 0008). Se a interface mostrar a probabilidade como número, essa limitação precisa aparecer na documentação.
- **#15:** nada muda. O *Grid Search* já tinha escolhido `class_weight=None`.
- **#16:** a árvore de decisão escolheu `class_weight="balanced"` na própria grade, pela AUPRC. Esta comparação usou só a Regressão Logística e não invalida aquela escolha.
- **#17:** o *Random Forest* escolheu `class_weight=None`; nada muda.
- Como o SMOTE superou o `class_weight` na Regressão Logística, a condição da #18 para avisar @julioalves01967302 (#15), @JoaoVitorLuna (#16) e @IranClenes (#17) foi atingida; o aviso acompanha o PR desta Issue.
- `criar_pipeline()` mantém o parâmetro `amostrador`, que o modelo final não usa.
- Quem usar o SMOTE depois do *one-hot encoding* no projeto precisa registrar que os sintéticos têm valores fracionários nas colunas 0/1. O `SMOTENC` exige mudar a ordem do `Pipeline` e abrir mão do agrupamento de categorias raras.
- Só a proporção 1:1 foi testada nos reamostradores (`sampling_strategy="auto"`); proporções intermediárias não foram avaliadas.
- **Issues afetadas:** #15, #16, #17, #19 e #25.
