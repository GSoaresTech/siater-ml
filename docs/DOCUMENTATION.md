# SIATER-ML: documentação do projeto

## 1. Introdução

O atendimento a acidentes em rodovias federais começa com informações incompletas. Ao receber um pedido de socorro, a central de regulação médica precisa avaliar a ocorrência e decidir quais recursos enviar. Uma unidade de suporte avançado dispõe de equipe e equipamentos para cuidados mais complexos, mas sua disponibilidade é limitada; uma escolha inadequada pode atrasar o atendimento necessário ou ocupar um recurso que poderia atender outra emergência.

O Sistema Inteligente de Apoio à Triagem de Emergências Rodoviárias (SIATER-ML) investiga o uso de aprendizado de máquina para apoiar essa avaliação. O problema é de **classificação supervisionada binária**: a partir de características disponíveis ou estimáveis no chamado, estimar a probabilidade de o registro do acidente apresentar ao menos uma morte. A classe positiva representa um acidente com vítima fatal; a negativa, um acidente sem morte registrada.

O objetivo é desenvolver e avaliar modelos com dados públicos da Polícia Rodoviária Federal (PRF), documentar suas escolhas e disponibilizar análises e resultados em uma interface interativa. O treinamento usa registros nacionais; Pernambuco é o estudo de caso geográfico. A estimativa não substitui a avaliação clínica nem a decisão do médico regulador. A presença de morte no registro da PRF é o desfecho estudado e não equivale, por si só, a uma indicação clínica validada de qual ambulância deve ser enviada.

A base de 2025 contém 72.529 acidentes e 30 atributos originais. Desses registros, 5.210 apresentam pelo menos uma morte e 67.319 não apresentam, uma proporção de aproximadamente 7,18% de fatais. Esse desbalanceamento torna insuficiente avaliar os modelos apenas pela acurácia: uma previsão sempre negativa acertaria a maioria dos casos sem identificar acidentes fatais. O recorte de Pernambuco contém 3.013 registros, selecionados pela UF da ocorrência ([ADR do alvo](adr/0002-target-variable.md); [ADR do recorte](adr/0003-pernambuco-scope.md)).

## 2. Metodologia

O trabalho segue as etapas representadas no fluxograma da Issue #21. A figura resume a metodologia e também apresenta resultados, cuja discussão detalhada e referências bibliográficas serão tratadas na Issue #27.

![Fluxograma da metodologia do SIATER-ML: base, análise, seleção de variáveis, pré-processamento, modelagem, otimização e avaliação.](figures/fluxograma.png)

[Abrir o arquivo editável do fluxograma](fluxograma.drawio).

### 2.1. Base, unidade de análise e alvo

A fonte é o arquivo público `datatran2025.csv`, da PRF, agrupado por ocorrência: cada linha corresponde a um acidente registrado em rodovia federal em 2025. A leitura é centralizada em `carregar_datatran()`, de `src/dados.py`, com separador ponto e vírgula, codificação Latin-1 e vírgula decimal. A base não representa acidentes fora da cobertura da PRF nem substitui dados assistenciais.

A função `criar_alvo()` define `alvo_fatal = 1` quando `mortos > 0` e 0 quando `mortos = 0`. A linha com `classificacao_acidente` ausente foi mantida porque informa uma morte; o desfecho pode, portanto, ser definido sem imputar a classificação textual. Valores de `mortos` ausentes ou negativos impedem a criação do alvo. A escolha evita perder um registro cujo desfecho é conhecido, embora dependa da qualidade do dado registrado ([ADR 0002](adr/0002-target-variable.md)).

Para o estudo de caso, `uf == "PE"` delimita os acidentes ocorridos em Pernambuco, mesmo quando a regional da PRF indicada é outra. A regional `SPRF-PE` foi descartada como filtro geográfico porque inclui registros da Bahia e exclui alguns de PE. A UF identifica o local registrado, não a central de saúde responsável pelo atendimento ([ADR 0003](adr/0003-pernambuco-scope.md)).

### 2.2. Análise exploratória e qualidade dos dados

Os notebooks `01a` a `01e` examinam valores ausentes, distribuição de classes, variáveis numéricas e candidatos a *outliers*, categorias e cardinalidade, padrões temporais e diferenças entre os dois recortes de Pernambuco. Na base completa, foram observados 38 valores ausentes em `uop`, 22 em `delegacia`, dois em `regional` e um em `classificacao_acidente`. Identificaram-se também valores textuais que podem representar ausência, como “Ignorado” e “Não Informado”, em variáveis analisadas.

As contagens de pessoas e veículos têm caudas e valores extremos. Um *outlier* estatístico não é necessariamente erro: ocorrências envolvendo ônibus ou múltiplos veículos podem ser reais. Por isso, a estratégia escolhida mantém os registros e reduz a influência das caudas no pré-processamento. Gráficos exploratórios comparam categorias e distribuições com o alvo e descrevem associações, não relações de causa e efeito. Os notebooks `02c` e `02d` complementam a análise com gráficos categóricos, numéricos, temporais e de coordenadas.

### 2.3. Divisão e seleção de variáveis

A função `dividir_treino_teste()` divide os dados nacionais por acidente, de forma estratificada por `alvo_fatal`, com 80% para treino e 20% para teste e `RANDOM_STATE = 42`. A divisão resulta em 58.023 registros de treino e 14.506 de teste. Ela preserva aproximadamente a proporção de fatais e fornece a mesma partição às etapas seguintes. O teste não deve orientar a escolha de variáveis, modelos, hiperparâmetros ou limiar.

Antes dos testes estatísticos, o filtro do [ADR 0004](adr/0004-column-leakage-and-availability.md) excluiu sete colunas de desfecho — incluindo `mortos` e `classificacao_acidente` — por revelar a resposta. Também excluiu `id`, `causa_acidente`, que depende de apuração posterior, e `regional`, considerada redundante com a localização. As demais 20 colunas de origem foram encaminhadas como candidatas, inclusive informações estimáveis por quem faz o chamado.

No treino, o notebook `02b` aplicou o critério previamente definido no [ADR de seleção estatística](adr/0005-statistical-feature-selection.md): p-valor menor que 0,05 e tamanho de efeito de pelo menos 0,05. Para categóricas, usou qui-quadrado e V de Cramér; para numéricas, Mann–Whitney e valor absoluto da correlação bisserial por postos. A informação mútua complementou a ordenação. O critério busca evitar que apenas um p-valor pequeno, favorecido pelo tamanho da amostra, determine a seleção.

Foram selecionadas 14 colunas de origem: `uf`, `br`, `municipio`, `tipo_acidente`, `fase_dia`, `tipo_pista`, `tracado_via`, `uso_solo`, `delegacia`, `uop`, `km`, `pessoas`, `veiculos` e `latitude`. A seleção de `municipio` é provisória devido à frequência esperada pequena em parte das células do qui-quadrado. Não passaram pelo corte `sentido_via`, `condicao_metereologica`, `dia_semana`, `longitude`, `data_inversa` e `horario` nas representações iniciais. O procedimento é exploratório e univariado, não corrige testes múltiplos nem resolve, por si só, a redundância entre atributos.

Posteriormente, a hora foi reavaliada como categoria, em vez de minutos numa escala linear. Ela atendeu ao critério, enquanto mês e fim de semana não; por isso `hora` integra o modelo, sem impor uma relação linear entre horário e desfecho. A dependência entre `hora` e `fase_dia` permanece uma limitação ([ADR 0007](adr/0007-hour-as-temporal-feature.md)).

### 2.4. Transformações e pré-processamento

O `Pipeline` compartilhado em `src/pipeline.py` recebe as colunas brutas, cria atributos determinísticos e aplica o pré-processador antes do modelo. Data, dia da semana e horário são validados; as transformações temporais geram hora, mês e indicador de fim de semana, mas somente a hora é encaminhada ao modelo. O município é combinado com a UF para distinguir nomes repetidos em estados diferentes.

`tracado_via` pode conter vários componentes separados por ponto e vírgula. O [ADR aceito sobre valores raros](adr/0005-valores-raros-tracado-via.md) adotou dez indicadores para componentes comuns e um para `tracado_outros`, reunindo “Desvio Temporário”, “Túnel” e valores novos. Os dois valores conhecidos foram agrupados por ocorrerem em menos de 1% das linhas da base analisada, reduzindo esparsidade; uma entrada ausente recebe zeros nos indicadores e gera aviso. O vocabulário é fixo na implementação. A identificação inicial desses valores usou a base completa, fato a considerar ao avaliar a independência estrita do teste.

O [ADR 0006](adr/0006-preprocessing-strategies.md) descreve as demais escolhas:

- **Ausentes:** mediana nas numéricas, constante “ausente” nas categóricas e valor mais frequente nas binárias; rótulos de ausência disfarçada são tratados como nulos.
- **Codificação:** *one-hot encoding* para categóricas, com agrupamento de categorias com menos de 70 registros no ajuste e encaminhamento de categorias desconhecidas ao grupo infrequente quando disponível. `br` e `hora` são tratadas como categorias.
- **Escala e extremos:** `log1p` em `pessoas` e `veiculos`, seguido de padronização das numéricas; registros extremos não são removidos ou recortados.

Imputação, codificação e padronização são ajustadas dentro do pipeline com os dados de treino de cada *fold*, sem aprender parâmetros no conjunto de validação daquele *fold*. A seleção univariada da Issue #9, porém, foi feita uma vez sobre todo o treino, antes da validação cruzada; ela não foi refeita dentro de cada *fold*. Isso pode tornar as estimativas de validação otimistas e deve ser considerado ao interpretar os resultados.

### 2.5. Modelos, validação e escolha de hiperparâmetros

Os notebooks de modelagem comparam um *baseline* que prevê a classe majoritária com Regressão Logística, Árvore de Decisão, KNN e Floresta Aleatória. Os modelos usam o mesmo pré-processamento compartilhado. Para os modelos ajustáveis, o *Grid Search* avalia combinações de hiperparâmetros no treino.

A validação cruzada usa cinco *folds* estratificados, com semente 42: em cada rodada, quatro partes ajustam o pipeline e a outra avalia a combinação. A métrica de otimização é `average_precision`, utilizada no projeto como resumo da curva precisão-revocação (AUPRC). Ela dá destaque ao comportamento na classe fatal, minoritária. Sensibilidade, precisão, F1 e F2 também são acompanhadas; as definições de validação e métrica estão em `src/config.py` ([ADR 0008](adr/0008-optimization-metric.md)).

A comparação de estratégias para a Regressão Logística incluiu treinamento sem balanceamento, pesos de classe, *undersampling* e *SMOTE*. Foi escolhida para o modelo final a estratégia sem pesos nem reamostragem, pela comparação de AUPRC e pelos compromissos entre simplicidade, tempo e plausibilidade dos dados sintéticos. Essa decisão não altera o fato de a classe fatal continuar minoritária, nem implica que a estratégia seja a melhor para todos os modelos ([ADR de balanceamento](adr/0009-class-balancing-strategy.md)).

### 2.6. Avaliação, limiar e limitações

O modelo final foi escolhido por AUPRC na validação cruzada, com desempate pela simplicidade entre modelos próximos da melhor média. A Regressão Logística foi escolhida com `C = 0,1`. O limiar de classificação foi definido pelo maior F2 em previsões fora do *fold* do treino: F2 privilegia a sensibilidade sem ignorar a precisão. O pipeline ajustado, o limiar e os metadados foram exportados em `models/modelo_final.joblib` ([ADR 0010](adr/0010-final-model-and-decision-threshold.md)).

A avaliação nacional usa o conjunto de teste e considera matriz de confusão, acurácia, sensibilidade, especificidade, precisão, F1, AUROC e AUPRC. O estudo de caso aplica o modelo e o limiar já definidos aos registros de PE que pertencem ao teste, sem reajuste local. A discussão dos valores observados cabe à Issue #27.

Há limitações para a leitura dessas avaliações: os gráficos exploratórios e o agrupamento fixo do traçado foram informados pela base completa; além disso, uma versão anterior do estudo abriu o teste com um limiar depois substituído. A escolha corrigida do limiar usa as previsões do treino, mas o teste não é totalmente inédito para a equipe ([histórico no ADR 0010](adr/0010-final-model-and-decision-threshold.md)). Hiperparâmetros e limiar também usam os mesmos *folds* em etapas sucessivas; há apenas um ano de dados e uma partição. A calibração das probabilidades não foi verificada.

Outra limitação é a diferença entre treino e uso: o modelo aprende com informações apuradas pela PRF, enquanto parte dos campos disponíveis no chamado seria estimada por quem liga. Portanto, as métricas obtidas com registros completos podem ser otimistas para uso real. Não há evidência nesta análise de validação clínica ou operacional do sistema.

### 2.7. Registro e rastreabilidade das decisões

As justificativas, alternativas e consequências são mantidas em registros de decisão arquitetural (*ADRs*), conforme o [ADR 0001](adr/0001-record-decisions-as-adrs.md). O formato foi adotado para que decisões relevantes não fiquem dispersas em notebooks e conversas; quando uma decisão aceita muda, registra-se sua substituição, preservando o histórico.

Os links desta metodologia apontam para os arquivos específicos: há dois ADRs numerados 0005 e dois numerados 0009 no repositório, por trabalho paralelo. O ADR de valores raros está marcado como **Aceita**, enquanto diversos outros, embora descrevam implementação integrada, permanecem marcados como **Proposto** nos próprios arquivos. A documentação relata seus estados sem presumir uma mudança de aprovação.
