# SIATER-ML: documentação do projeto

## 1. Introdução

O atendimento a acidentes em rodovias federais começa com informações incompletas. Ao receber um pedido de socorro, a central de regulação médica precisa avaliar a ocorrência e decidir quais recursos enviar. Uma unidade de suporte avançado dispõe de equipe e equipamentos para cuidados mais complexos, mas sua disponibilidade é limitada; uma escolha inadequada pode atrasar o atendimento necessário ou ocupar um recurso que poderia atender outra emergência.

O Sistema Inteligente de Apoio à Triagem de Emergências Rodoviárias (SIATER-ML) investiga o uso de aprendizado de máquina para apoiar essa avaliação. O problema é de **classificação supervisionada binária**: a partir de características disponíveis ou estimáveis no chamado, estimar a probabilidade de o registro do acidente apresentar ao menos uma morte. A classe positiva representa um acidente com vítima fatal; a negativa, um acidente sem morte registrada.

O objetivo é desenvolver e avaliar modelos com dados públicos da Polícia Rodoviária Federal (PRF), documentar suas escolhas e disponibilizar análises e resultados em uma interface interativa. O treinamento usa registros nacionais; Pernambuco é o estudo de caso geográfico. A estimativa não substitui a avaliação clínica nem a decisão do médico regulador. A presença de morte no registro da PRF é o desfecho estudado e não equivale, por si só, a uma indicação clínica validada de qual ambulância deve ser enviada.

A base de 2025 contém 72.529 acidentes e 30 atributos originais. Desses registros, 5.210 apresentam pelo menos uma morte e 67.319 não apresentam, uma proporção de aproximadamente 7,18% de fatais. Esse desbalanceamento torna insuficiente avaliar os modelos apenas pela acurácia: uma previsão sempre negativa acertaria a maioria dos casos sem identificar acidentes fatais. O recorte de Pernambuco contém 3.013 registros, selecionados pela UF da ocorrência ([ADR do alvo](adr/0002-target-variable.md); [ADR do recorte](adr/0003-pernambuco-scope.md)).

## 2. Metodologia

O trabalho segue as etapas representadas no fluxograma da Issue #21. A figura resume a metodologia e também apresenta resultados, discutidos na seção 3; as fontes são apresentadas na seção 4.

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

A avaliação nacional usa o conjunto de teste e considera matriz de confusão, acurácia, sensibilidade, especificidade, precisão, F1, AUROC e AUPRC. O estudo de caso aplica o modelo e o limiar já definidos aos registros de PE que pertencem ao teste, sem reajuste local. Os valores observados são apresentados na seção 3.

Há limitações para a leitura dessas avaliações: os gráficos exploratórios e o agrupamento fixo do traçado foram informados pela base completa; além disso, uma versão anterior do estudo abriu o teste com um limiar depois substituído. A escolha corrigida do limiar usa as previsões do treino, mas o teste não é totalmente inédito para a equipe ([histórico no ADR 0010](adr/0010-final-model-and-decision-threshold.md)). Hiperparâmetros e limiar também usam os mesmos *folds* em etapas sucessivas; há apenas um ano de dados e uma partição. A calibração das probabilidades não foi verificada.

Outra limitação é a diferença entre treino e uso: o modelo aprende com informações apuradas pela PRF, enquanto parte dos campos disponíveis no chamado seria estimada por quem liga. Portanto, as métricas obtidas com registros completos podem ser otimistas para uso real. Não há evidência nesta análise de validação clínica ou operacional do sistema.

### 2.7. Registro e rastreabilidade das decisões

As justificativas, alternativas e consequências são mantidas em registros de decisão arquitetural (*ADRs*), conforme o [ADR 0001](adr/0001-record-decisions-as-adrs.md). O formato foi adotado para que decisões relevantes não fiquem dispersas em notebooks e conversas; quando uma decisão aceita muda, registra-se sua substituição, preservando o histórico.

Os links desta metodologia apontam para os arquivos específicos: há dois ADRs numerados 0005 e dois numerados 0009 no repositório, por trabalho paralelo. O ADR de valores raros está marcado como **Aceita**, enquanto diversos outros, embora descrevam implementação integrada, permanecem marcados como **Proposto** nos próprios arquivos. A documentação relata seus estados sem presumir uma mudança de aprovação.

## 3. Resultados

### 3.1. Principais achados da análise

Dos 72.529 registros, 5.210 são fatais (7,18%) e 67.319 não fatais (92,82%). A análise encontrou poucos valores nulos nas colunas administrativas, uma classificação de acidente ausente com desfecho recuperável e alta cardinalidade em atributos de localização. As contagens de pessoas e veículos apresentam caudas longas; os valores extremos não foram descartados automaticamente.

O recorte estadual inclui 3.013 acidentes, dos quais 302 fatais (10,02%). Ele usa a UF da ocorrência: filtrar pela regional da PRF produziria outro conjunto, com acidentes da Bahia e sem alguns acidentes de PE. Os gráficos temporais e por atributo descrevem padrões observados na base; diferenças de taxas não estabelecem causalidade. As análises completas estão nos notebooks `01a` a `01e`, `02c` e `02d`.

### 3.2. Comparação dos modelos

A tabela apresenta a AUPRC média e o desvio-padrão dos cinco *folds* de validação cruzada no treino, conforme [avaliacao_final.json](../models/results/avaliacao_final.json). Os valores são médias de `average_precision`, aproximação usada pelo projeto para resumir a curva precisão-revocação.

| Abordagem | AUPRC média no treino | Desvio-padrão |
|---|---:|---:|
| *Baseline* (classe majoritária) | 0,0718 | 0,0000 |
| Regressão Logística | 0,3168 | 0,0099 |
| Árvore de Decisão | 0,2898 | 0,0127 |
| KNN | 0,2691 | 0,0194 |
| Floresta Aleatória | 0,3221 | 0,0149 |

A Floresta Aleatória teve a maior média. A Regressão Logística ficou a 0,0053 dela; a regra registrada no [ADR 0010](adr/0010-final-model-and-decision-threshold.md) escolheu a solução mais simples entre modelos a menos de um desvio-padrão da melhor média. Essa regra é uma escolha operacional da equipe e a proximidade entre médias não prova equivalência estatística.

### 3.3. Limiar e matriz de confusão nacional

A Regressão Logística final usa `C = 0,1` e o limiar **0,08834**, selecionado pelo maior F2 nas previsões fora do *fold* do treino. O conjunto nacional de teste tem 14.506 acidentes, dos quais 1.042 fatais. A matriz abaixo apresenta **linhas reais** e **colunas previstas**, conforme o arquivo de resultados:

| Desfecho real | Previsto não fatal | Previsto fatal |
|---|---:|---:|
| Não fatal | 11.102 verdadeiros negativos | 2.362 falsos positivos |
| Fatal | 367 falsos negativos | 675 verdadeiros positivos |

No teste, a sensibilidade foi 64,78%, a especificidade 82,46%, a precisão 22,23%, o F1 0,3310, a AUPRC 0,3119 e a AUROC 0,8225. Foram sinalizados 20,94% dos acidentes. Em relação ao limiar padrão 0,5, a sensibilidade passou de 7,87% para 64,78%, acompanhada de mais falsos positivos. O ajuste não elimina os 367 fatais não identificados, nem estabelece que os falsos positivos seriam necessariamente despachos inadequados: o desfecho do modelo não é uma indicação clínica validada.

![Matriz de confusão da Regressão Logística no teste nacional com o limiar escolhido.](figures/05a_matriz_confusao_regressao_logistica_limiar_escolhido.png)

### 3.4. Estudo de caso de Pernambuco

O estudo aplica o mesmo modelo e limiar aos **558 acidentes de PE presentes no teste nacional**, dos quais 59 fatais; não são todos os 3.013 acidentes de PE da base. A matriz do recorte contém 384 verdadeiros negativos, 115 falsos positivos, 27 falsos negativos e 32 verdadeiros positivos. A sensibilidade foi 54,24%, a especificidade 76,95%, a precisão 21,77%, o F1 0,3107, a AUPRC 0,2963 e a AUROC 0,7695 ([estudo_caso_pe.json](../models/results/estudo_caso_pe.json)).

O teste nacional inclui PE, portanto as duas amostras não são independentes. O notebook também compara PE com o teste sem PE e estima intervalos de confiança. Com apenas 59 acidentes fatais no recorte de PE, as estimativas estaduais têm incerteza maior; a diferença de sensibilidade PE versus teste sem PE tem intervalo de confiança de 95% que inclui zero. Esses resultados não demonstram desempenho clínico em centrais específicas.

![Matriz de confusão da Regressão Logística no recorte de PE do teste.](figures/05b_matriz_confusao_pe.png)

As limitações de exposição anterior do teste, seleção feita antes dos *folds*, um único ano e falta de verificação da calibração estão detalhadas na seção 2.6. Os resultados devem ser lidos como análise retrospectiva, não como validação prospectiva ou autorização para uso clínico.

## 4. Referências e conferência das fontes

O quadro registra a consulta às fontes que o README original mencionava. **Conferida** significa que o texto foi localizado e a afirmação aqui preservada foi confrontada com ele; **corrigida** indica que uma afirmação ou identificação anterior foi removida ou ajustada. As normas devem ser consultadas na versão aplicável ao caso, inclusive alterações e revogações. Consulta realizada em 29 de novembro de 2026.

| Fonte | Situação da conferência e correção |
|---|---|
| [Portaria GM/MS nº 2.048/2002](https://bvsms.saude.gov.br/bvs/saudelegis/gm/2002/prt2048_05_11_2002.html) | **Conferida.** O regulamento descreve suporte básico e avançado e a regulação médica. A decisão de despacho não é atribuída apenas à Lei nº 12.842/2013. |
| [Portaria GM/MS nº 1.010/2012](https://bvsms.saude.gov.br/bvs/saudelegis/gm/2012/prt1010_21_05_2012_comp.html) | **Corrigida.** Dispõe sobre diretrizes do SAMU e sua central. As proporções populacionais e os custos mensais anteriormente afirmados no README foram removidos por não terem sido confirmados como apresentados; os repasses não devem ser confundidos automaticamente com custo total de operação. |
| [Portaria de Consolidação GM/MS nº 3/2017 — texto principal na base da Anvisa](https://anvisalegis.datalegis.net/action/ActionDatalegis.php?acao=detalharAto&cod_menu=9486&cod_modulo=644&nomeTitulo=codigos&numeroAto=00000003&orgao=MS&seqAto=000&tipo=POR&valorAno=2017) | **Conferida para as afirmações utilizadas.** O art. 3º, II, identifica a Rede de Atenção às Urgências e Emergências no Anexo III; o art. 6º, XIII, lista dispositivos da Portaria nº 1.010/2012 revogados por consolidação. A [Portaria SAS/MS nº 288/2018](https://bvsms.saude.gov.br/bvs/saudelegis/sas/2018/prt0288_29_03_2018.html) identifica o componente SAMU no título II do Anexo III. O conteúdo integral do Anexo III não foi conferido nesta consulta; nenhum número específico é atribuído a ele aqui. |
| [Portaria SAS/MS nº 288/2018](https://bvsms.saude.gov.br/bvs/saudelegis/sas/2018/prt0288_29_03_2018.html) | **Corrigida.** O texto consultado é da Secretaria de Atenção à Saúde, não uma portaria de consolidação; trata do cadastro dos serviços e das equipes do SAMU. Ele não comprova os custos mensais e por acionamento antes atribuídos a ela. |
| [Lei nº 12.842/2013](https://www.planalto.gov.br/ccivil_03/_ato2011-2014/2013/lei/l12842.htm) | **Corrigida.** A lei disciplina o exercício da medicina; o README deixou de atribuir exclusivamente a ela a regra específica de escolha da ambulância. |
| [Resolução CFM nº 2.110/2014](https://sistemas.cfm.org.br/normas/arquivos/resolucoes/BR/2014/2110_2014.pdf) | **Conferida.** Trata do atendimento pré-hospitalar móvel e das responsabilidades profissionais; não valida o modelo do projeto para uso clínico. |
| [Ipea, *Estimativa dos custos dos acidentes de trânsito no Brasil*, 2015, tabela 3](https://repositorio.ipea.gov.br/bitstream/11058/7456/1/RP_Estimativa_2015.pdf) | **Corrigida.** Para rodovias federais, o relatório apresenta R$ 96.747,79 por acidente “com vítimas” e R$ 664.821,46 por acidente “com fatalidade”, em valores de dezembro de 2014. O valor anterior de R$ 120 mil não corresponde a essa tabela. Os números são custos sociais estimados, não custo evitável por um despacho. |
| [Resolução ANTT nº 6.000/2022](https://anttlegis.antt.gov.br/action/ActionDatalegis.php?acao=abrirTextoAto&cod_menu=10602&cod_modulo=422&link=S&numeroAto=00006000&orgao=DG%2FANTT%2FMI&seqAto=000&tipo=RES&valorAno=2022) | **Corrigida.** O regulamento aborda concessões rodoviárias; foi removida a afirmação de que um atraso específico resulta automaticamente em multa contratual, pois a conclusão depende das regras e do contrato aplicáveis. |

Os tempos de atendimento em Caruaru e os valores por saída e de operação mensal antes citados no README não foram confirmados pelas fontes acima e foram removidos. Os valores de custo hipotéticos preservados nos arquivos históricos de modelagem não foram usados como fonte para escolher o limiar atual.

### Dados e bibliotecas

- **Polícia Rodoviária Federal.** [Dados Abertos da PRF](https://www.gov.br/prf/pt-br/acesso-a-informacao/dados-abertos/dados-abertos-da-prf), arquivo de acidentes de 2025 agrupados por ocorrência, `datatran2025.csv`. Portal consultado em 29 nov. 2026. Os resultados deste projeto correspondem à cópia registrada no repositório; a data original de obtenção dessa cópia não foi identificada.
- **scikit-learn.** [Documentação oficial](https://scikit-learn.org/stable/), versão 1.9.1 no ambiente registrado. A documentação de [`average_precision_score`](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.average_precision_score.html) explica a forma não interpolada de calcular a precisão média.
- **imbalanced-learn.** [Documentação oficial](https://imbalanced-learn.org/stable/), versão 0.14.2, usada nos experimentos de reamostragem e pipelines correspondentes.
- **Resultados reproduzíveis do projeto.** [Avaliação nacional](../models/results/avaliacao_final.json), [estudo de caso de Pernambuco](../models/results/estudo_caso_pe.json) e notebooks `05a` e `05b`.
