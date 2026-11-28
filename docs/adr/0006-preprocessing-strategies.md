# ADR 0006: Estratégias de imputação, codificação, escala e *outliers*

- **Status:** Proposto
- **Data:** 2026-11-28
- **Issue:** #13
- **Responsáveis:** @GSoaresTech

## Contexto

O item 8 da diretriz pede que o pré-processamento seja justificado. Imputação, codificação e escala aprendem com os dados. Se fossem ajustadas na base inteira, levariam informação do teste para o modelo; por isso ficam num `ColumnTransformer` dentro do `Pipeline` (CONTRIBUTING, seção 7, regra 3), ajustado só no treino de cada *fold*. O mesmo objeto vai para os quatro notebooks de modelagem (#15 a #18) e é exportado na #19 para a interface, que o usa com os dados de um único chamado.

O pré-processador recebe 25 colunas: as 14 selecionadas pelo [ADR 0005](0005-statistical-feature-selection.md), com `municipio` combinado à `uf`, `tracado_via` expandida nos 11 indicadores da #12 e a `hora` do [ADR 0007](0007-hour-as-temporal-feature.md). Os números abaixo vêm do treino da `dividir_treino_teste()` (58.023 acidentes, 4.168 fatais) e estão em `notebooks/03b_preprocessamento.ipynb`:

- **Ausentes.** Entre as colunas usadas, só `delegacia` (20 no treino, 22 na base) e `uop` (30 no treino, 38 na base) têm nulos (#3). As numéricas não têm nenhum. Os ausentes disfarçados da #5, "Ignorado" (1.000 em `condicao_metereologica`) e "Não Informado" (167 em `sentido_via`), só aparecem em colunas que a #9 descartou. Na interface, porém, qualquer campo pode chegar vazio.
- **Cardinalidade no treino.** `municipio_uf` tem 1.834 categorias, `uop` 396, `delegacia` 154, `br` 114, `uf` 27, `hora` 24, `tipo_acidente` 17, `fase_dia` 4 e `tipo_pista` 3. O *one-hot encoding* sem agrupamento geraria 2.573 colunas. `br` e `hora` são inteiros, mas funcionam como códigos.
- **Caudas.** A #4 contou 6.360 candidatos a *outlier* pelo IQR em `pessoas`, 5.219 em `veiculos` e 691 em `km`, e recomendou não removê-los, porque engavetamentos e ônibus são ocorrências reais. No treino, `pessoas` e `veiculos` têm mediana 2, máximos de 76 e 31 e assimetria de 11,8 e 3,0. `km` vai de 0 a 1.248, com assimetria de 1,0.
- **Modelos.** A Regressão Logística (#15) e o KNN (#16) dependem da escala das variáveis; a árvore (#16) e o *Random Forest* (#17) não.

## Opções Consideradas

**Imputação**

1. **Remover as linhas com nulo.** Perde 30 acidentes do treino e não resolve um chamado com campo vazio na interface.
2. **Média nas numéricas.** É puxada pelas caudas de `pessoas` e `veiculos`.
3. **Mediana nas numéricas.** É robusta às caudas e resulta num valor plausível: 2 pessoas e 2 veículos.
4. **Valor mais frequente nas categóricas.** Um acidente sem UOP receberia a UOP mais comum do país, uma localização inventada.
5. **Constante `"ausente"` nas categóricas.** Preserva a informação de que o campo não foi informado, sem atribuir uma unidade.

**Codificação**

1. **One-hot sem agrupamento.** São 2.573 colunas, muitas com um ou dois registros, cuja taxa de fatais não se estima.
2. **One-hot com `min_frequency`.** Categorias abaixo do corte viram uma coluna única (`*_infrequent_sklearn`). Cortes avaliados no treino:
   - 30 registros, o agrupamento do qui-quadrado da #9: 1.164 colunas, com cerca de 2 fatais esperados por categoria;
   - 70 registros: 768 colunas, com cerca de 5 fatais esperados (5 / 0,0718 ≈ 70);
   - 1% das linhas, o critério de raridade da #5, ou 580 registros: 135 colunas, mas só 4 municípios ficariam com coluna própria e 95,4% dos registros iriam para o grupo de raras.
3. ***Target encoding*.** Uma coluna por variável, mas a codificação usa o alvo: precisa de validação cruzada interna para não vazar e é mais difícil de explicar à banca.

**Categoria nunca vista** (`handle_unknown`, com `min_frequency`):

1. **`"ignore"`, como diz a Issue.** Na scikit-learn 1.9.1, a linha fica com zero em todas as colunas da variável. Um município visto 5 vezes no treino vai para o grupo de raras, mas um nunca visto, que é ainda mais raro, recebe outro tratamento.
2. **`"infrequent_if_exist"`.** A categoria nova vai para o grupo de raras. Nas colunas sem grupo de raras (`uf`, `fase_dia`, `tipo_pista` e `hora`), o resultado é igual ao de `"ignore"`.

**Escala**

1. **Sem escala.** `km` (0 a 1.248) dominaria a distância do KNN e a penalização da Regressão Logística.
2. **`RobustScaler`.** Divide pelo IQR, que vale 1 em `pessoas` e em `veiculos`; nessas colunas, só centraliza.
3. **`StandardScaler`.** Média 0 e desvio 1 calculados no treino. É aplicado só às 4 numéricas; as colunas 0/1 ficam como estão, o que mantém a matriz esparsa.

***Outliers***

1. **Remover.** Descartado pela #4.
2. **Manter sem tratamento.** As árvores não se importam, mas a média e o desvio do `StandardScaler` ficam dominados pelos extremos de `pessoas` e `veiculos`.
3. **Recortar por percentis aprendidos no treino.** O percentil 99 é de 8 pessoas e 6 veículos. Exige um transformador próprio que aprende os limites, e um engavetamento de 31 veículos passaria a valer o mesmo que um acidente com 6.
4. **`log1p` em `pessoas` e `veiculos`.** Reduz a assimetria de 11,8 para 1,0 e de 3,0 para 0,8, preserva a ordem dos valores e não aprende nada com os dados. Em `km`, que é uma posição na rodovia e não uma contagem, o log piora a assimetria (−1,2), então `km` e `latitude` ficam sem transformação.

## Decisão

- **Imputação:** mediana nas numéricas, constante `"ausente"` nas categóricas e valor mais frequente nas binárias. "Ignorado" e "Não Informado" viram nulo antes da imputação.
- **Codificação:** *one-hot encoding* com `min_frequency=70` e `handle_unknown="infrequent_if_exist"`. `br` e `hora` são convertidas em texto antes, e `municipio` entra combinado à `uf` (`municipio_uf`). Trocar o `"ignore"` da Issue dá a uma categoria nova o mesmo tratamento de uma categoria rara. O corte de 70 é o menor que garante cerca de 5 fatais esperados por categoria.
- **Escala:** `StandardScaler` nas 4 numéricas.
- ***Outliers*:** `log1p` em `pessoas` e `veiculos`, antes da imputação e da escala, sem remover nem recortar registros.

Tudo fica em `criar_preprocessador()` de `src/pipeline.py`. `criar_pipeline(modelo, amostrador=None)` monta, nesta ordem: as *features* determinísticas, o pré-processador, o amostrador opcional e o modelo.

## Consequências

- A saída tem 784 colunas, com 1,88% de valores diferentes de zero, e é devolvida como matriz esparsa: 10,5 MB no treino, contra 364 MB na forma densa. Regressão Logística, árvore, *Random Forest* e KNN aceitam a matriz esparsa. Com ela, o KNN usa busca por força bruta, o que deixa a predição mais lenta na #16.
- O mesmo pré-processador vale para os quatro modelos, o que mantém a comparação justa. A padronização não altera as árvores.
- `municipio_uf` fica com 198 municípios com coluna própria, e 44,4% dos registros caem no grupo de raras. O modelo não distingue municípios pequenos entre si.
- Com 20 e 30 registros no treino, o valor `"ausente"` de `delegacia` e `uop` cai no grupo de raras. O modelo não separa "não informado" de "unidade pouco frequente".
- As contagens entram em escala log. Coeficientes (#15) e importâncias (#17) devem ser lidos com isso em mente. Os nomes das colunas saem de `pipeline.named_steps["preprocessador"].get_feature_names_out()`, por exemplo `categoricas__municipio_uf_infrequent_sklearn`.
- O `SMOTE` (#18) roda depois do *one-hot encoding* e interpola as colunas 0/1, criando valores entre 0 e 1. A comparação de estratégias de balanceamento precisa levar isso em conta.
- O modelo exportado (#19) recebe 17 colunas brutas de um chamado. A interface (#25) envia `uso_solo` como "Sim"/"Não" e contagens maiores ou iguais a zero.
- A validação cruzada do notebook 03b é provisória até a #14 definir `CV` e `METRICA_OTIMIZACAO` em `src/config.py`.
- **Issues afetadas:** #15, #16, #17, #18, #19 e #25.
