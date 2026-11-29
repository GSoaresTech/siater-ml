# ADR 0010: Modelo final, limiar de decisão e formato do modelo exportado

- **Status:** Proposto
- **Data:** 2026-11-29
- **Issue:** #19
- **Responsáveis:** @GSoaresTech e @JoaoVitorLuna

## Contexto

O item 10 da diretriz pede o teste dos modelos com métricas adequadas. A #19 escolhe o modelo final entre os da #15, da #16 e da #17, escolhe o limiar que transforma a probabilidade em indicação de suporte avançado, avalia tudo uma única vez no teste e exporta o modelo para a interface (#25) e o *deploy* (#28). As três escolhas usam só o treino da `dividir_treino_teste()`: 58.023 acidentes, 4.168 fatais (7,18%), com os 5 *folds* do `CV` e a AUPRC como métrica ([ADR 0008](0008-optimization-metric.md)). Nenhum modelo usa balanceamento ([ADR 0009](0009-class-balancing-strategy.md), #18). Os cálculos estão em `notebooks/05a_avaliacao_final.ipynb`.

**Validação cruzada** (AUPRC média ± desvio-padrão entre os 5 *folds*, dos JSON de `models/results/`):

| Modelo | AUPRC | Distância da melhor |
|---|---|---|
| *Random Forest* (#17) | 0,3221 ± 0,0149 | — |
| Regressão Logística (#15) | 0,3168 ± 0,0099 | 0,0053 |
| Árvore de Decisão (#16) | 0,2898 ± 0,0127 | 0,0323 |
| KNN (#16) | 0,2691 ± 0,0194 | 0,0530 |
| *Baseline* (#15) | 0,0718 | 0,2503 |

**Histórico.** A primeira entrega da #19 (PR #50, registrada no [ADR 0009 de avaliação](0009-avaliacao-final-limiar-exportacao.md), que este substitui) escolheu o limiar pelo menor custo empírico, com o falso positivo a R$ 1.150 e o falso negativo a R$ 120.000, e chegou a 0,0115. O critério contrariava o ADR 0008, que a Issue manda seguir, e usava como valores exatos custos que o ADR 0008 aceita só como ordem de grandeza, porque ainda não foram conferidos (#27). O problema já aparecia nas previsões fora do *fold* do treino, sem olhar o teste: com 0,0115, o modelo sinalizava 89,32% dos acidentes, com especificidade de 11,47%. O teste já tinha sido aberto com o limiar antigo (sensibilidade de 99,42% e 88,92% dos acidentes sinalizados, na primeira versão do notebook 05b). A correção não usou esses números: o limiar novo sai só das previsões fora do *fold* do treino, por um critério fixado no ADR 0008 antes de qualquer contato com o teste.

## Opções Consideradas

**Modelo final**

1. **Maior AUPRC média.** Escolheria o *Random Forest*, por 0,0053, uma diferença menor que o desvio-padrão entre *folds* de qualquer um dos dois modelos. São 200 árvores sem limite de profundidade, mais difíceis de explicar ao médico regulador e à banca.
2. **Maior AUPRC média, com desempate pela simplicidade.** Entre os modelos a menos de um desvio-padrão da melhor média, vence o mais simples, na ordem Regressão Logística, Árvore de Decisão, *Random Forest* e KNN. Uma diferença menor que a variação entre *folds* não mostra que um modelo ordena melhor os acidentes. Escolhe a Regressão Logística. Com o erro-padrão da média (desvio ÷ √5 = 0,0066), a versão clássica e mais exigente da regra, o resultado é o mesmo.

**Limiar** (previsões fora do *fold* do treino da Regressão Logística, com `cross_val_predict` e o `CV`)

| Critério | Limiar | Sinalizados | Sensibilidade | Especificidade | Precisão | F2 |
|---|---|---|---|---|---|---|
| Padrão | 0,5000 | 1,18% | 0,0854 | 0,9939 | 0,5182 | 0,1025 |
| **Maior F2** | **0,0883** | **20,86%** | **0,6440** | **0,8251** | **0,2218** | **0,4664** |
| Menor custo, FN = 30 × FP | 0,0324 | 52,64% | 0,9000 | 0,5025 | 0,1228 | 0,3972 |
| Menor custo, FN ≈ 100 × FP (PR #50) | 0,0115 | 89,32% | 0,9947 | 0,1147 | 0,0800 | 0,3026 |

1. **Manter 0,5.** Não tem justificativa no problema: o modelo sem balanceamento tem probabilidades na escala dos 7,18% de fatais e, nesse limiar, pega só 8,54% deles.
2. **Maior F2 ([ADR 0008](0008-optimization-metric.md)).** Prioriza a sensibilidade sem ignorar a precisão e depende só da ordem das probabilidades. O máximo é largo: entre os limiares 0,070 e 0,114, o F2 fica a menos de 0,005 do máximo. O beta = 2 é uma convenção, mas tem leitura em custos: o limiar do maior F2 é exatamente o de menor custo quando o falso negativo custa 10 vezes o falso positivo (com razão 9, o limiar seria 0,1076; com 11, 0,0706).
3. **Menor custo com os valores do README.** Com R$ 120.000 contra R$ 1.150, uma razão de cerca de 104, o limiar cai para 0,0115 e o modelo indica suporte avançado para quase todo chamado. Depende de custos sem fonte conferida e da parte do custo social do acidente que o suporte avançado evitaria, que ninguém estimou (ADR 0008).
4. **`TunedThresholdClassifierCV`.** O scikit-learn faz uma busca parecida, mas escolhe pela média do F2 entre *folds* numa grade de limiares e guarda o limiar dentro do estimador. O ADR 0008 já fixou as previsões fora do *fold* agrupadas, com `cross_val_predict`, e o formato exportado abaixo mantém o limiar visível.

**Formato do arquivo exportado**

1. **Dicionário com `pipeline`, `limiar` e `metadados`.** A interface obtém a probabilidade com `predict_proba` e a classe com `prever_com_limiar`; o limiar fica visível e pode ser trocado sem reajustar o modelo; os metadados registram hiperparâmetros, critério, versões das bibliotecas e colunas de entrada. O 05b (#20) já lê esse formato.
2. **`FixedThresholdClassifier` com o limiar embutido.** O `predict` devolveria a classe direto, mas a interface precisa também da probabilidade, e o limiar ficaria escondido dentro do objeto.

## Decisão

- **Modelo final: Regressão Logística com `C = 0,1` e sem `class_weight`**, pela maior AUPRC média com desempate pela simplicidade dentro de um desvio-padrão (`escolher_modelo_final`, em `src/avaliacao.py`).
- **Limiar: 0,0883** (0,08834048), o de maior F2 nas previsões fora do *fold* do treino, com empate decidido pelo maior limiar (`escolher_limiar_f2`, em `src/limiar.py`). As funções de custo de `src/limiar.py` ficam só para a leitura em custos.
- **Exportação:** `models/modelo_final.joblib`, um dicionário com `pipeline` (o `Pipeline` completo da #13, ajustado no treino inteiro), `limiar` e `metadados`, gravado com `joblib` e compressão 3, com cerca de 32 KB. Para usar:

```python
from src.exportacao import carregar_modelo_final, prever_com_limiar

modelo = carregar_modelo_final("models/modelo_final.joblib")
probabilidades, classes = prever_com_limiar(modelo, chamados)
```

`chamados` é um DataFrame com as colunas brutas da PRF. O *pipeline* usa 17 delas: `data_inversa`, `dia_semana`, `horario`, `uf`, `br`, `km`, `municipio`, `tipo_acidente`, `fase_dia`, `tipo_pista`, `tracado_via`, `uso_solo`, `pessoas`, `veiculos`, `latitude`, `delegacia` e `uop`.

**Resultado no teste**, avaliado uma única vez, depois das três escolhas (14.506 acidentes, 1.042 fatais):

| Modelo | Limiar | AUROC | AUPRC | Sensibilidade | Especificidade | Precisão | F1 | Acurácia |
|---|---|---|---|---|---|---|---|---|
| **Regressão Logística** | **0,0883** | **0,8225** | **0,3119** | **0,6478** | **0,8246** | **0,2223** | **0,3310** | **0,8119** |
| Regressão Logística | 0,5 | 0,8225 | 0,3119 | 0,0787 | 0,9938 | 0,4970 | 0,1359 | 0,9281 |
| *Random Forest* | 0,5 | 0,8180 | 0,3138 | 0 | 1 | 0 | 0 | 0,9282 |
| Árvore de Decisão | 0,5 | 0,8032 | 0,2861 | 0,6583 | 0,7998 | 0,2028 | 0,3101 | 0,7896 |
| KNN | 0,5 | 0,7913 | 0,2617 | 0 | 1 | 0 | 0 | 0,9282 |
| *Baseline* | 0,5 | 0,5000 | 0,0718 | 0 | 1 | 0 | 0 | 0,9282 |

No limiar escolhido, o modelo final tem 675 verdadeiros positivos, 367 falsos negativos, 2.362 falsos positivos e 11.102 verdadeiros negativos, e sinaliza 20,94% dos acidentes, contra 20,86% no treino. A AUPRC do teste ficou de 0,0037 a 0,0083 abaixo da validação cruzada em todos os modelos. O *Random Forest* teve AUPRC 0,0019 maior que a Regressão Logística no teste; a diferença é menor que a variação entre *folds* e não muda a escolha, que cabe à validação cruzada.

## Consequências

- **#20:** o estudo de Pernambuco usa este limiar. O notebook 05b foi reexecutado no mesmo PR e passou a conferir as métricas nacionais contra `models/results/avaliacao_final.json`. Nos 558 acidentes de PE do teste, o modelo pega 32 dos 59 fatais (sensibilidade de 54,24%), com especificidade de 76,95%, e sinaliza 26,34% dos acidentes.
- **#25:** a interface carrega o modelo com `carregar_modelo_final`, mostra a probabilidade e indica suporte avançado quando ela for maior ou igual a 0,0883. Precisa de `src` importável e do scikit-learn 1.9.1 de `requirements.txt`, registrado em `metadados["versoes"]`; só se carrega um `.joblib` de fonte confiável, porque o formato executa código ao ser lido. Métricas, matrizes de confusão e pontos das curvas estão em `avaliacao_final.json`, sem precisar recalcular.
- **#27 e #29:** a documentação e a apresentação citam os números deste ADR. Para cada fatal identificado, o limiar envia cerca de 3,5 ambulâncias avançadas sem necessidade (2.362 ÷ 675), e cerca de um terço dos fatais (367 de 1.042) fica abaixo do limiar. A decisão continua com o médico regulador (Lei 12.842/2013); o sistema só apoia.
- **Custos:** se a #27 conferir custos que justifiquem uma razão diferente de 10, o limiar pode ser recalculado com as mesmas previsões fora do *fold* (seção 3 do 05a) e registrado em novo ADR, sem reajustar o modelo e sem usar o teste.
- **#28:** com cerca de 32 KB, o arquivo vai no repositório (o `.gitignore` só libera `models/modelo_final.joblib`), e o *deploy* não precisa de armazenamento externo.
- **Limitações que a documentação deve trazer:** o beta = 2 é convenção; hiperparâmetros e limiar usam os mesmos *folds* em etapas sucessivas, o que deixa as estimativas do treino levemente otimistas (o teste não mostrou esse efeito); a calibração das probabilidades não foi verificada; é um ano de dados e uma única divisão treino/teste.
- **Issues afetadas:** #20, #25, #27, #28 e #29.
