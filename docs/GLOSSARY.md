# Glossário

Termos de ciência de dados e aprendizado de máquina usados no SIATER-ML, em ordem alfabética. Cada verbete traz uma definição curta e um exemplo com a base de acidentes da Polícia Rodoviária Federal (PRF), `datatran2025.csv`, que tem 72.529 registros e 30 colunas. Termos em inglês aparecem em *itálico* na primeira vez, com a tradução.

Quem introduzir um termo técnico novo deve incluí-lo aqui no mesmo PR (ver [CONTRIBUTING.md](../CONTRIBUTING.md)).

**Como ler os exemplos:** os números da base foram calculados a partir do `datatran2025.csv`. A divisão 80/20 é proposta no [ADR 0005](adr/0005-statistical-feature-selection.md), e os 5 *folds* da validação cruzada, no [ADR 0008](adr/0008-optimization-metric.md).

---

## Acurácia

*Accuracy.* Proporção de previsões corretas entre todas as previsões feitas. Engana quando as classes são muito desiguais.

**Exemplo:** como 67.319 dos 72.529 acidentes não tiveram vítimas fatais, um modelo que responde sempre "não fatal" acerta 92,82% dos casos e, ainda assim, não identifica nenhum acidente fatal.

## Árvore de decisão

*Decision tree.* Modelo que classifica por uma sequência de perguntas sobre as *features*, cada uma dividindo os registros em dois grupos, até chegar a uma folha; a probabilidade prevista é a proporção de positivos na folha. Cada divisão é a que mais reduz a impureza dos grupos, medida pela impureza de Gini ou pela entropia.

**Exemplo:** na árvore de profundidade 3 do notebook 04b, a primeira pergunta é se o acidente foi uma colisão frontal: são 6,5% dos acidentes do treino, com 29,7% de fatais, contra 5,6% nos demais. Sem limite de profundidade e com folhas de um acidente, a árvore decora o treino: AUPRC de 1,0 na parte de treino e 0,11 na validação cruzada.

## AUPRC

*Area Under the Precision-Recall Curve*, área sob a curva de precisão e sensibilidade. Resume a precisão do modelo em cada nível de sensibilidade, sem depender do limiar, e parte da proporção de positivos num modelo sem informação; no scikit-learn, `average_precision`.

**Exemplo:** o *baseline* tem AUPRC de 0,0718 na validação cruzada do treino, igual à proporção de fatais. Em Pernambuco, com 10,02% de fatais, o piso seria 0,1002. É a métrica que escolhe os hiperparâmetros no Grid Search ([ADR 0008](adr/0008-optimization-metric.md)).

## AUROC

*Area Under the ROC Curve*, área sob a curva ROC (*Receiver Operating Characteristic*), que cruza a sensibilidade com a taxa de falsos positivos em todos os limiares. Equivale à chance de um acidente fatal sorteado receber nota maior que um não fatal sorteado; um modelo sem informação vale 0,5.

**Exemplo:** num *fold* de validação com 834 fatais e 10.771 não fatais, pegar 80% dos fatais com 10% de falsos positivos parece bom na curva ROC, mas são 1.077 alarmes falsos para 667 acertos. Os muitos não fatais deixam a taxa de falsos positivos pequena e fazem a AUROC parecer melhor do que o modelo é para a classe fatal.

## Baseline

Modelo de referência, muito simples, que serve de piso de comparação. Qualquer modelo mais elaborado precisa superá-lo para justificar sua complexidade.

**Exemplo:** o *baseline* que sempre prevê a classe mais frequente (`DummyClassifier(strategy="most_frequent")`) tem 92,82% de acurácia e sensibilidade zero para acidentes fatais. O modelo final deve ser melhor que isso nas métricas que importam para o problema.

## Bootstrap

*Bootstrap*, ou reamostragem com reposição: estima a incerteza de uma métrica recalculando-a em muitas amostras do mesmo tamanho, sorteadas com reposição da própria amostra. Os percentis 2,5% e 97,5% dos valores obtidos formam um intervalo de confiança de 95%.

**Exemplo:** no notebook 05b, os 558 acidentes de PE do teste são reamostrados 2.000 vezes, sempre com 59 fatais e 499 não fatais, e a AUROC de 0,7695 fica entre 0,7098 e 0,8246 em 95% das reamostragens. Para proporções como a sensibilidade, o notebook usa o intervalo de Wilson, que tem fórmula fechada e não depende de sorteio.

## Cardinalidade

Número de valores distintos de uma variável categórica. Cardinalidade alta torna a codificação cara e favorece o sobreajuste (*overfitting*).

**Exemplo:** `tipo_pista` tem 3 categorias (Simples, Dupla, Múltipla), enquanto `municipio` tem 1.844 e `causa_acidente` tem 69. Aplicar *one-hot encoding* em `municipio` criaria 1.844 colunas novas.

## Correlação bisserial por postos

Medida de efeito para comparar duas distribuições por seus postos, entre -1 e 1; valores próximos de zero indicam pouca diferença ordenada. No notebook 02b, seu valor absoluto complementa o teste de Mann–Whitney para `pessoas` e outras numéricas.

## Codificação cíclica

Representação de uma variável periódica por seno e cosseno, para preservar a proximidade entre o fim e o começo do ciclo.

**Exemplo:** ao representar a hora do acidente dessa forma, 23h fica próxima de 0h, assim como dezembro fica próximo de janeiro na representação do mês.

## Data leak

*Data leakage*, ou vazamento de dados. Uso, no treino, de informação que não estaria disponível no momento real da previsão ou que revela o resultado. Gera métricas bonitas no teste e um modelo inútil na prática.

**Exemplo:** `mortos`, `feridos_graves` e `classificacao_acidente` só são conhecidas depois do acidente e entregam a resposta. Por isso nunca entram como preditoras. Outro caso: calcular a média para imputação usando a base inteira, inclusive o conjunto de teste.

## Defasagem entre treino e uso

*Training-serving skew*. Diferença entre os dados com que o modelo é treinado e os que ele recebe no uso real. Quando as duas fontes divergem, o desempenho medido no teste deixa de representar o uso.

**Exemplo:** no treino, `veiculos` é a contagem final da PRF; no chamado, é o número que quem liga consegue ver. Como 80,92% dos acidentes têm até 2 veículos, o erro costuma ser pequeno, mas num engavetamento (1.233 na base) a estimativa pode ficar longe do valor apurado. A limitação está registrada no [ADR 0004](adr/0004-column-leakage-and-availability.md).

## Desbalanceamento de classes

Situação em que uma classe tem muito mais exemplos que a outra. O modelo tende a favorecer a classe majoritária e a ignorar a rara, que costuma ser a de maior interesse.

**Exemplo:** são 5.210 acidentes com vítimas fatais (7,18%) contra 67.319 sem fatalidade, cerca de 1 fatal para cada 13 não fatais. Técnicas como pesos de classe ou reamostragem (`imbalanced-learn`) tratam esse problema.

## Diagrama de caixa

*Boxplot.* Gráfico que resume mediana, quartis e valores afastados da distribuição.

**Exemplo:** no boxplot de `veiculos`, a caixa mostra a concentração em torno de 1 a 2 veículos e os pontos mais distantes destacam acidentes com quantidades maiores.

## Especificidade

*Specificity*, ou taxa de verdadeiros negativos. Proporção dos negativos reais que o modelo classifica como negativos, VN / (VN + FP), com VN os verdadeiros negativos e FP os falsos positivos.

**Exemplo:** o *baseline* que sempre responde "não fatal" tem especificidade de 100% e sensibilidade zero. Com 67.319 não fatais na base, uma especificidade de 90% ainda significa 6.732 envios desnecessários de ambulância avançada.

## Falso negativo

*False negative* (FN). Caso positivo que o modelo classifica como negativo.

**Exemplo:** um acidente com `mortos > 0` classificado como não fatal: a central envia a ambulância básica a uma vítima grave. Pela estimativa do README, é o erro mais caro do problema; os valores ainda serão conferidos na #27.

## Falso positivo

*False positive* (FP). Caso negativo que o modelo classifica como positivo.

**Exemplo:** um acidente sem mortos classificado como fatal: a ambulância avançada sai sem necessidade, a um custo estimado no README entre R$ 650 e R$ 1.150 por saída (a conferir na #27), e a região fica descoberta enquanto ela está ocupada.

## F-beta

*F-beta score*. Média harmônica ponderada da precisão (P) e da sensibilidade (S), F_beta = (1 + beta²) · P · S / (beta² · P + S), que depende do limiar de decisão. Com beta = 1 é o F1; com beta = 2, o F2, que dá mais peso à sensibilidade.

**Exemplo:** um modelo que pega 80% dos fatais com precisão de 20% tem F1 de 0,32 e F2 de 0,50 (valores ilustrativos). O F2 está em `METRICAS_AVALIACAO`, como `make_scorer(fbeta_score, beta=2)`, e o maior F2 escolhe o limiar na #19 ([ADR 0008](adr/0008-optimization-metric.md)).

## Feature

Variável preditora, ou atributo: cada coluna usada como entrada do modelo para prever a variável-alvo.

**Exemplo:** `fase_dia`, `tipo_acidente`, `br`, `km` e `veiculos` são *features* candidatas. A hora extraída de `horario` é uma *feature* derivada, criada a partir de uma coluna existente.

## Fold

Cada uma das partes em que os dados de treino são divididos na validação cruzada. Em cada rodada, um *fold* serve de validação e os demais servem de treino.

**Exemplo:** o treino da `dividir_treino_teste()` tem 58.023 acidentes, dos quais 4.168 são fatais. Com os 5 *folds* do `CV` de `src/config.py`, cada parte tem cerca de 11.605 acidentes e 834 fatais. Em cada rodada, 4 partes treinam o modelo e a parte restante o avalia.

## Grid Search

Busca em grade de hiperparâmetros: testa todas as combinações de valores definidos pela equipe e escolhe a de melhor desempenho na validação cruzada. No scikit-learn, `GridSearchCV`.

**Exemplo:** testar `max_depth` em [5, 10, 20] e `n_estimators` em [100, 200] gera 6 combinações (3 × 2). Com 5 *folds*, são 30 treinos sobre os cerca de 58 mil acidentes do treino. O Grid Search indica qual combinação melhor identifica os acidentes fatais, que são apenas 7,18% da base.

## Hiperparâmetro

Configuração do modelo escolhida **antes** do treino, ao contrário dos parâmetros, que o próprio treino aprende a partir dos dados.

**Exemplo:** em uma *Random Forest*, `n_estimators` (número de árvores) e `max_depth` (profundidade máxima) são hiperparâmetros: a equipe os define antes de treinar. Já quais divisões cada árvore faz em `fase_dia` ou `tipo_acidente` para separar os 5.210 acidentes fatais dos demais é aprendido no treino.

## Histograma

Gráfico que agrupa valores em intervalos e mostra quantos registros caem em cada intervalo.

**Exemplo:** o histograma de pessoas mostra a concentração de acidentes com poucas pessoas e a cauda de registros com valores maiores.

## Importância das variáveis

*Feature importance.* Medida de quanto cada *feature* contribuiu para as previsões de um modelo; no *Random Forest*, a importância por redução de impureza soma quanto cada coluna reduziu a impureza dos grupos em todas as divisões das árvores, e os valores somam 1. Mostra o que o modelo usou, não o que causa o desfecho, e tende a favorecer as colunas numéricas, que têm muitos valores possíveis.

**Exemplo:** no *Random Forest* da #17 (notebook 04c), as duas colunas mais importantes entre as 784 do pré-processador são `tipo_acidente` igual a "Colisão frontal" (0,131) e igual a "Atropelamento de Pedestre" (0,108); somadas, as categorias de `tipo_acidente` chegam a 0,298. A figura `docs/figures/04c_random_forest_importancias.png` mostra as 20 primeiras e aparece na página Resultados da interface.

## Imputação

Preenchimento de valores ausentes por uma regra, como a mediana da coluna ou uma constante. A regra é aprendida só no treino, dentro do *pipeline*, para não levar informação do teste ao modelo.

**Exemplo:** `uop` tem 30 nulos no treino e recebe a constante `"ausente"`, que preserva a informação de que o campo não foi informado. Se `pessoas` chegar vazia num chamado, recebe a mediana do treino, 2 pessoas. A decisão está no [ADR 0006](adr/0006-preprocessing-strategies.md).

## Informação mútua

Medida de dependência entre variáveis, expressa em nats no scikit-learn. No notebook 02b, ordena as candidatas pela informação compartilhada com `alvo_fatal`; alta cardinalidade pode inflar a estimativa.

## Intervalo de confiança

*Confidence interval.* Faixa de valores compatíveis com os dados para uma métrica, construída para conter o valor verdadeiro em 95% das amostras possíveis, no nível de 95%. Quanto menor a amostra, mais largo o intervalo; para proporções em amostras pequenas ou perto de 0% e 100%, usa-se o intervalo de Wilson.

**Exemplo:** o modelo final pegou 32 dos 59 fatais de PE do teste, uma sensibilidade de 54,2%, e o intervalo de Wilson de 95% vai de 41,7% a 66,3%; no teste nacional, com 1.042 fatais, vai de 61,8% a 67,6%. A diferença entre PE e o resto do país, de −11,2 pontos, tem intervalo de −24,1 a +1,3 pontos: como contém o zero, não se distingue do acaso (notebook 05b).

## Intervalo interquartil

*Interquartile Range* (IQR), ou intervalo interquartil: diferença entre o terceiro e o primeiro quartil, usada para sinalizar valores afastados. A regra comum marca abaixo de Q1 - 1,5 x IQR ou acima de Q3 + 1,5 x IQR.

**Exemplo:** para `veiculos`, Q1=1 e Q3=2, então IQR=1 e valores acima de 3,5 são candidatos estatísticos; isso não prova que sejam erros.

## KNN

*K-Nearest Neighbors*, k vizinhos mais próximos. Modelo que não aprende parâmetros: guarda o treino e, para cada registro novo, procura os k registros mais parecidos por uma distância nas *features* padronizadas, como a euclidiana ou a manhattan, e prevê a proporção de positivos entre eles. Todo o custo está na previsão.

**Exemplo:** no notebook 04b, o melhor KNN usa 801 vizinhos. Com 7,18% de fatais, são em média cerca de 58 vizinhos fatais, e quase nenhum acidente passa da probabilidade 0,5. Cada *fold* exige cerca de 539 milhões de distâncias (11.605 × 46.418), e o Grid Search levou 35 minutos, contra menos de 1 minuto da Regressão Logística.

## Limiar de decisão

*Threshold*. Probabilidade a partir da qual o modelo classifica um acidente como positivo (fatal). O padrão é 0,5, mas pode ser ajustado ao custo de cada tipo de erro.

**Exemplo:** como só 7,18% dos acidentes são fatais (cerca de 1 fatal para cada 13 não fatais), um limiar de 0,5 deixa passar muitos casos graves. Baixá-lo aumenta a sensibilidade, mas gera mais falsos positivos, isto é, mais envios desnecessários de ambulância avançada. O limiar deve ser escolhido só com dados de treino: na #19, é o que maximiza o F2 nas previsões fora do *fold* ([ADR 0008](adr/0008-optimization-metric.md)), 0,0883, que no teste pega 64,8% dos fatais e sinaliza 20,9% dos acidentes ([ADR 0010](adr/0010-final-model-and-decision-threshold.md)).

## Mann–Whitney U

Teste que compara distribuições de dois grupos independentes usando postos. No notebook 02b, compara, por exemplo, a distribuição de `veiculos` entre acidentes fatais e não fatais no treino.

## Matriz de confusão

*Confusion matrix*. Tabela 2 × 2 que cruza a classe real com a prevista: verdadeiros negativos (VN), falsos positivos (FP), falsos negativos (FN) e verdadeiros positivos (VP). Sensibilidade, especificidade, precisão e acurácia saem dela, e ela muda com o limiar de decisão.

**Exemplo:** no teste nacional, com o limiar de 0,0883, o modelo final tem VN = 11.102, FP = 2.362, FN = 367 e VP = 675: pega 64,8% dos 1.042 fatais e envia cerca de 3,5 ambulâncias avançadas sem necessidade para cada fatal identificado. No limiar 0,5, identificaria só 82 fatais (notebook 05a).

## One-hot encoding

Codificação de uma variável categórica em colunas 0/1, uma por categoria, em que só a coluna da categoria observada vale 1. Categorias raras podem ser agrupadas numa coluna única, para limitar o número de colunas.

**Exemplo:** `fase_dia` vira 4 colunas, e um acidente em "Pleno dia" tem 1 em `fase_dia_Pleno dia` e 0 nas outras três. Em `municipio_uf`, os 1.636 municípios com menos de 70 acidentes no treino dividem a coluna `municipio_uf_infrequent_sklearn`.

## Outlier

Valor muito distante do padrão da maioria dos registros. Pode ser erro de registro ou ocorrência real e rara, então precisa ser investigado antes de ser removido.

**Exemplo:** em `veiculos`, a mediana é 2 e o máximo é 82. O registro com 82 veículos e apenas 2 pessoas, classificado como incêndio, é suspeito de erro de digitação.

## Padronização

*Standardization*. Transformação que subtrai a média e divide pelo desvio-padrão, deixando a coluna com média 0 e desvio 1. Modelos baseados em distância ou com penalização, como KNN e Regressão Logística, precisam dela; árvores não.

**Exemplo:** sem padronização, `km` (de 0 a 1.248) pesaria muito mais na distância do KNN do que `latitude`. O `StandardScaler` aprende no treino a média de `km`, 259,76, e a aplica igual ao teste e à interface.

## Pipeline

Sequência de etapas encadeadas num único objeto, da transformação dos dados ao modelo. No scikit-learn, `Pipeline` garante que cada etapa que aprende com os dados seja ajustada só no treino de cada *fold*.

**Exemplo:** `criar_pipeline(modelo)`, em `src/pipeline.py`, encadeia a criação das *features*, a imputação, o *one-hot encoding*, a padronização e o modelo. O mesmo objeto é avaliado na validação cruzada e exportado com `joblib` para a interface.

## Precisão

*Precision*, ou valor preditivo positivo. Proporção dos casos classificados como positivos que são positivos de fato, VP / (VP + FP), com VP os verdadeiros positivos; não se confunde com a acurácia.

**Exemplo:** classificar todo acidente como fatal dá precisão de 7,18%: só 5.210 dos 72.529 alertas estariam certos. No problema, precisão baixa significa muitas saídas desnecessárias de ambulância avançada.

## Prevalência

*Prevalence.* Proporção de casos positivos numa população ou amostra; no projeto, a fração de acidentes com vítima fatal. Muda a precisão e a AUPRC de um mesmo modelo, enquanto a sensibilidade e a especificidade, calculadas dentro de cada classe, não dependem diretamente dela.

**Exemplo:** a prevalência é de 7,18% no teste nacional e de 10,57% nos acidentes de PE do teste. Só por essa diferença, mantidas a sensibilidade e a especificidade nacionais, a precisão do modelo final subiria de 22,2% para 30,4%, sem que o modelo tivesse melhorado. A observada em PE é 21,8%, porque lá o modelo separa pior as classes e o efeito da prevalência é anulado (notebook 05b).

## Previsão fora do fold

*Out-of-fold prediction*. Previsão de cada registro do treino feita pelo modelo ajustado nos outros *folds*, que não viu esse registro; no scikit-learn, `cross_val_predict`.

**Exemplo:** com os 5 *folds* do `CV`, cada um dos 58.023 acidentes do treino recebe a probabilidade de um modelo treinado nos outros cerca de 46.400. A #19 escolhe o limiar de decisão sobre essas previsões, sem tocar no teste ([ADR 0008](adr/0008-optimization-metric.md)).

## Qui-quadrado de independência

Teste de associação entre variáveis categóricas por comparação de frequências observadas e esperadas. No notebook 02b, cruza `tipo_pista` com `alvo_fatal` no treino; frequências esperadas pequenas podem comprometer a aproximação.

## Random Forest

*Random forest*, floresta aleatória. Conjunto de muitas árvores de decisão, cada uma treinada com uma amostra sorteada dos registros e com um sorteio das *features* candidatas a cada divisão; a probabilidade prevista é a média das árvores. Costuma ordenar melhor que uma árvore sozinha, mas é mais difícil de explicar.

**Exemplo:** na #17, a melhor combinação do Grid Search tem 200 árvores sem limite de profundidade, pelo menos 5 acidentes por folha e 28 das 784 colunas sorteadas a cada divisão (`max_features="sqrt"`). Teve a maior AUPRC na validação cruzada, 0,3221, só 0,0053 acima da Regressão Logística, uma diferença menor que a variação entre *folds*; por isso o modelo final é a Regressão Logística ([ADR 0010](adr/0010-final-model-and-decision-threshold.md)).

## Reamostragem

*Resampling.* Mudança da proporção das classes no treino, criando exemplos da classe rara (*oversampling*, como o *SMOTE*) ou descartando parte da majoritária (*undersampling*). Aprende com os dados, então só é aplicada no treino de cada *fold*, dentro do *pipeline*; a validação e o teste mantêm a proporção real.

**Exemplo:** no treino do primeiro *fold* (46.418 acidentes, 3.334 fatais), o SMOTE eleva os fatais a 43.084 e o `RandomUnderSampler` reduz os não fatais a 3.334, enquanto o *fold* de validação continua com 834 fatais em 11.605 acidentes (7,19%). Na #18, nenhuma das duas superou o modelo sem balanceamento na AUPRC ([ADR 0009](adr/0009-class-balancing-strategy.md)).

## Regressão logística

*Logistic regression.* Modelo linear de classificação: multiplica cada *feature* por um coeficiente, soma os resultados e transforma a soma numa probabilidade entre 0 e 1 pela função logística. É rápido e interpretável, porque cada coeficiente diz quanto a coluna aumenta ou reduz a chance do positivo.

**Exemplo:** sobre as 784 colunas do pré-processador, a Regressão Logística tem AUPRC de 0,3168 na validação cruzada do treino, contra 0,0718 do *baseline* (notebook 04a). É a referência que o KNN (#16) e o *Random Forest* (#17) precisam superar.

## Regularização

*Regularization.* Penalidade sobre o tamanho dos coeficientes, somada ao erro que o treino minimiza, para o modelo não se ajustar ao ruído do treino (sobreajuste). Na `LogisticRegression` do scikit-learn, o hiperparâmetro `C` é o inverso da força da regularização: quanto menor o `C`, menores os coeficientes.

**Exemplo:** uma `uop` com 70 acidentes no treino tem cerca de 5 fatais esperados, e dois ou três fatais a mais por acaso lhe dariam um coeficiente alto sem regularização. No *Grid Search* da #15, `C` variou de 0,001 a 10 em escala logarítmica, e o melhor foi 0,1, mais regularizado que o padrão `C = 1`.

## Sensibilidade

*Recall*, ou taxa de verdadeiros positivos. Proporção dos positivos reais que o modelo identifica, VP / (VP + FN), com FN os falsos negativos.

**Exemplo:** o *baseline* tem sensibilidade zero, porque não identifica nenhum dos 5.210 fatais, e responder sempre "fatal" dá 100%. Por isso a sensibilidade nunca é usada sozinha para escolher um modelo.

## SMOTE

*Synthetic Minority Over-sampling Technique*, técnica de criação de exemplos sintéticos da classe rara. Para cada exemplo novo, sorteia um positivo, escolhe um de seus k vizinhos positivos mais próximos (5, por padrão) e cria um ponto num lugar sorteado do segmento entre os dois. O *SMOTENC* é a variante para colunas categóricas: em vez de interpolá-las, usa a categoria mais frequente entre os vizinhos.

**Exemplo:** no notebook 04d, o SMOTE roda depois do *one-hot encoding* e cria 39.750 fatais sintéticos no treino do primeiro *fold*. 99,8% deles têm alguma coluna 0/1 com valor fracionário, como um acidente com 0,496 em `tracado_reta` e 0,504 em `tracado_curva`, um traçado que não existe ([ADR 0009](adr/0009-class-balancing-strategy.md)).

## Transformação logarítmica

Aplicação de um logaritmo para comprimir valores grandes e reduzir a assimetria de uma distribuição, sem mudar a ordem dos valores. `log1p` calcula log(1 + x) e aceita zero.

**Exemplo:** no treino, `pessoas` tem mediana 2 e máximo 76, com assimetria de 11,8. Depois de `log1p`, a assimetria cai para 1,0, e o acidente com 76 pessoas continua sendo o maior, sem dominar a padronização.

## Undersampling

Subamostragem: descarte, ao acaso, de parte dos exemplos da classe majoritária até a proporção desejada entre as classes. É rápido, mas o modelo deixa de ver a maior parte dos dados.

**Exemplo:** o `RandomUnderSampler`, na proporção padrão de um para um, mantém 3.334 dos 43.084 não fatais do treino de um *fold* e descarta 92,3% deles; o modelo treina com 6.668 acidentes em vez de 46.418. Na #18, teve a menor AUPRC entre as quatro estratégias, 0,3027, contra 0,3168 sem balanceamento ([ADR 0009](adr/0009-class-balancing-strategy.md)).

## Validação cruzada

*Cross-validation* (CV). Técnica que divide o treino em *folds*, treina e valida o modelo várias vezes, alternando o *fold* de validação, e resume o resultado pela média. Dá uma estimativa de desempenho mais estável do que uma única divisão.

**Exemplo:** usada junto com o Grid Search para comparar os hiperparâmetros sem tocar no conjunto de teste, que fica reservado para a avaliação final. O `CV` de `src/config.py` é estratificado: cada um dos 5 *folds* mantém os 7,18% de fatais ([ADR 0008](adr/0008-optimization-metric.md)).

## Valor ausente

Valor não informado ou indisponível para uma variável em um registro. Deve ser identificado e considerado antes da modelagem.

**Exemplo:** um registro tem `classificacao_acidente` ausente, mas informa `mortos = 1`; o alvo desse registro é fatal.

## V de Cramér

Medida de força da associação categórica baseada no qui-quadrado, entre 0 e 1. No notebook 02b, complementa o p-valor na análise de `tipo_pista` e outras candidatas.

## Variável-alvo

*Target*. Coluna que o modelo deve prever. As demais colunas servem de entrada.

**Exemplo:** no projeto, `alvo_fatal` indica se o acidente teve vítimas fatais, derivado de `mortos > 0`. A classe positiva representa 7,18% dos registros. A decisão está proposta no [ADR 0002](adr/0002-target-variable.md).
