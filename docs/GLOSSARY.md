# Glossário

Termos de ciência de dados e aprendizado de máquina usados no SIATER-ML, em ordem alfabética. Cada verbete traz uma definição curta e um exemplo com a base de acidentes da Polícia Rodoviária Federal (PRF), `datatran2025.csv`, que tem 72.529 registros e 30 colunas. Termos em inglês aparecem em *itálico* na primeira vez, com a tradução.

Quem introduzir um termo técnico novo deve incluí-lo aqui no mesmo PR (ver [CONTRIBUTING.md](../CONTRIBUTING.md)).

**Como ler os exemplos:** os números da base foram calculados a partir do `datatran2025.csv`. A divisão 80/20 é proposta no [ADR 0005](adr/0005-statistical-feature-selection.md); os exemplos com 5 *folds* são ilustrativos, pois o número de *folds* ainda não foi decidido.

---

## Acurácia

*Accuracy.* Proporção de previsões corretas entre todas as previsões feitas. Engana quando as classes são muito desiguais.

**Exemplo:** como 67.319 dos 72.529 acidentes não tiveram vítimas fatais, um modelo que responde sempre "não fatal" acerta 92,82% dos casos e, ainda assim, não identifica nenhum acidente fatal.

## Baseline

Modelo de referência, muito simples, que serve de piso de comparação. Qualquer modelo mais elaborado precisa superá-lo para justificar sua complexidade.

**Exemplo:** o *baseline* que sempre prevê a classe mais frequente (`DummyClassifier(strategy="most_frequent")`) tem 92,82% de acurácia e sensibilidade zero para acidentes fatais. O modelo final deve ser melhor que isso nas métricas que importam para o problema.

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

## Feature

Variável preditora, ou atributo: cada coluna usada como entrada do modelo para prever a variável-alvo.

**Exemplo:** `fase_dia`, `tipo_acidente`, `br`, `km` e `veiculos` são *features* candidatas. A hora extraída de `horario` é uma *feature* derivada, criada a partir de uma coluna existente.

## Fold

Cada uma das partes em que os dados de treino são divididos na validação cruzada. Em cada rodada, um *fold* serve de validação e os demais servem de treino.

**Exemplo:** no cenário ilustrativo, o treino tem cerca de 58 mil acidentes (80% de 72.529), dos quais cerca de 4.170 são fatais. Com 5 *folds*, cada parte tem cerca de 11.600 acidentes e 830 fatais. Em cada rodada, 4 partes treinam o modelo e a parte restante o avalia.

## Grid Search

Busca em grade de hiperparâmetros: testa todas as combinações de valores definidos pela equipe e escolhe a de melhor desempenho na validação cruzada. No scikit-learn, `GridSearchCV`.

**Exemplo:** testar `max_depth` em [5, 10, 20] e `n_estimators` em [100, 200] gera 6 combinações (3 × 2). Com 5 *folds*, são 30 treinos sobre os cerca de 58 mil acidentes do treino. O Grid Search indica qual combinação melhor identifica os acidentes fatais, que são apenas 7,18% da base.

## Hiperparâmetro

Configuração do modelo escolhida **antes** do treino, ao contrário dos parâmetros, que o próprio treino aprende a partir dos dados.

**Exemplo:** em uma *Random Forest*, `n_estimators` (número de árvores) e `max_depth` (profundidade máxima) são hiperparâmetros: a equipe os define antes de treinar. Já quais divisões cada árvore faz em `fase_dia` ou `tipo_acidente` para separar os 5.210 acidentes fatais dos demais é aprendido no treino.

## Histograma

Gráfico que agrupa valores em intervalos e mostra quantos registros caem em cada intervalo.

**Exemplo:** o histograma de pessoas mostra a concentração de acidentes com poucas pessoas e a cauda de registros com valores maiores.

## Imputação

Preenchimento de valores ausentes por uma regra, como a mediana da coluna ou uma constante. A regra é aprendida só no treino, dentro do *pipeline*, para não levar informação do teste ao modelo.

**Exemplo:** `uop` tem 30 nulos no treino e recebe a constante `"ausente"`, que preserva a informação de que o campo não foi informado. Se `pessoas` chegar vazia num chamado, recebe a mediana do treino, 2 pessoas. A decisão está no [ADR 0006](adr/0006-preprocessing-strategies.md).

## Informação mútua

Medida de dependência entre variáveis, expressa em nats no scikit-learn. No notebook 02b, ordena as candidatas pela informação compartilhada com `alvo_fatal`; alta cardinalidade pode inflar a estimativa.

## Intervalo interquartil

*Interquartile Range* (IQR), ou intervalo interquartil: diferença entre o terceiro e o primeiro quartil, usada para sinalizar valores afastados. A regra comum marca abaixo de Q1 - 1,5 x IQR ou acima de Q3 + 1,5 x IQR.

**Exemplo:** para `veiculos`, Q1=1 e Q3=2, então IQR=1 e valores acima de 3,5 são candidatos estatísticos; isso não prova que sejam erros.

## Limiar de decisão

*Threshold*. Probabilidade a partir da qual o modelo classifica um acidente como positivo (fatal). O padrão é 0,5, mas pode ser ajustado ao custo de cada tipo de erro.

**Exemplo:** como só 7,18% dos acidentes são fatais (cerca de 1 fatal para cada 13 não fatais), um limiar de 0,5 deixa passar muitos casos graves. Baixá-lo aumenta a sensibilidade, mas gera mais falsos positivos, isto é, mais envios desnecessários de ambulância avançada. O limiar deve ser escolhido só com dados de treino.

## Mann–Whitney U

Teste que compara distribuições de dois grupos independentes usando postos. No notebook 02b, compara, por exemplo, a distribuição de `veiculos` entre acidentes fatais e não fatais no treino.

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

## Qui-quadrado de independência

Teste de associação entre variáveis categóricas por comparação de frequências observadas e esperadas. No notebook 02b, cruza `tipo_pista` com `alvo_fatal` no treino; frequências esperadas pequenas podem comprometer a aproximação.

## Transformação logarítmica

Aplicação de um logaritmo para comprimir valores grandes e reduzir a assimetria de uma distribuição, sem mudar a ordem dos valores. `log1p` calcula log(1 + x) e aceita zero.

**Exemplo:** no treino, `pessoas` tem mediana 2 e máximo 76, com assimetria de 11,8. Depois de `log1p`, a assimetria cai para 1,0, e o acidente com 76 pessoas continua sendo o maior, sem dominar a padronização.

## Validação cruzada

*Cross-validation* (CV). Técnica que divide o treino em *folds*, treina e valida o modelo várias vezes, alternando o *fold* de validação, e resume o resultado pela média. Dá uma estimativa de desempenho mais estável do que uma única divisão.

**Exemplo:** usada junto com o Grid Search para comparar os hiperparâmetros sem tocar no conjunto de teste, que fica reservado para a avaliação final.

## Valor ausente

Valor não informado ou indisponível para uma variável em um registro. Deve ser identificado e considerado antes da modelagem.

**Exemplo:** um registro tem `classificacao_acidente` ausente, mas informa `mortos = 1`; o alvo desse registro é fatal.

## V de Cramér

Medida de força da associação categórica baseada no qui-quadrado, entre 0 e 1. No notebook 02b, complementa o p-valor na análise de `tipo_pista` e outras candidatas.

## Variável-alvo

*Target*. Coluna que o modelo deve prever. As demais colunas servem de entrada.

**Exemplo:** no projeto, `alvo_fatal` indica se o acidente teve vítimas fatais, derivado de `mortos > 0`. A classe positiva representa 7,18% dos registros. A decisão está proposta no [ADR 0002](adr/0002-target-variable.md).
