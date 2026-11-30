# Roteiro da apresentação

**Data prevista:** 30/11/2026

**Apresentadores sorteados:** Gabriel Soares e Júlio Alves

**Duração planejada:** 6 minutos, incluindo 30 segundos reservados para perguntas.

A divisão abaixo é uma proposta para o intervalo de 5 a 7 minutos informado. Confirmar com o professor se as perguntas integram esse limite. A Issue #29 menciona a presença e a participação de toda a equipe; confirmar como os demais integrantes devem participar.

**Interface:** [siater-ml.streamlit.app](https://siater-ml.streamlit.app/). Abrir antes da apresentação e conferir as quatro páginas. Após inatividade, o aplicativo pode precisar ser despertado; manter as figuras salvas como alternativa.

## Ordem das falas

| Horário | Duração | Conteúdo | Responsável |
|---|---:|---|---|
| 00:00–01:00 | 1 min | Abertura e página 1: contexto, objetivo, base e alvo | Gabriel |
| 01:00–02:15 | 1 min 15 s | Página 2: metodologia e prevenção de vazamento | Júlio |
| 02:15–03:15 | 1 min | Página 3: análise gráfica | Gabriel |
| 03:15–04:45 | 1 min 30 s | Página 4: comparação de modelos e limiar | Júlio |
| 04:45–05:30 | 45 s | Pernambuco, limites e encerramento | Gabriel |
| 05:30–06:00 | 30 s | Perguntas, se incluídas no limite | Ambos |

Cada apresentador tem **2 min 45 s de exposição**. Se a banca tiver tempo próprio para perguntas, usar os 30 segundos restantes como margem para a navegação, sem ultrapassar os 7 minutos de exposição.

## Guia de fala

### 1. Contexto — Gabriel | 1 minuto

> Nosso projeto é o SIATER-ML, um sistema que estuda como apoiar a triagem de acidentes em rodovias federais. A proposta é estimar se um acidente pode ter vítima fatal a partir das informações disponíveis ou estimáveis no chamado.
>
> Usamos a base da PRF de 2025, com 72.529 acidentes. O alvo é fatal quando há pelo menos uma morte: são 5.210 registros, cerca de 7,18% da base. A ferramenta é de apoio; a decisão sobre o atendimento continua com o médico regulador.

**Na interface:** abrir Contexto e apontar o tamanho da base e a proporção de fatais.

### 2. Metodologia — Júlio | 1 minuto e 15 segundos

> Dividimos a base de forma estratificada: 80% para treino e 20% para teste. Para evitar vazamento, excluímos variáveis que entregam o desfecho, como o número de mortos, e também a causa do acidente, que normalmente é apurada depois do chamado.
>
> As variáveis candidatas passaram por testes de associação no treino. No pipeline, tratamos ausências, codificamos categorias e padronizamos os dados. Comparamos os modelos usando validação cruzada em cinco partes e AUPRC, uma métrica adequada à classe fatal, que é minoritária.

**Na interface:** abrir Metodologia e mostrar brevemente o fluxograma. Detalhes de balanceamento e limitações ficam para as perguntas.

### 3. Análise gráfica — Gabriel | 1 minuto

> Na análise gráfica, podemos escolher uma variável e comparar Brasil e Pernambuco. Por exemplo, ao observar a quantidade de pessoas envolvidas, comparamos a distribuição entre acidentes fatais e não fatais.
>
> Os gráficos desta página usam o conjunto de treino; as quantidades mudam conforme o recorte. Eles mostram associações observadas nos registros e não demonstram que uma variável causou uma morte.

**Na interface:** abrir Análise gráfica, selecionar uma variável e alternar o recorte se houver tempo. Se a navegação estiver lenta, explicar o gráfico que já estiver na tela.

### 4. Resultados dos modelos — Júlio | 1 minuto e 30 segundos

> Comparamos modelos como Regressão Logística, Árvore de Decisão, KNN e Floresta Aleatória. Na validação cruzada, a Floresta teve AUPRC média de 0,3221 e a Regressão Logística de 0,3168. Como os resultados ficaram próximos, a regra do projeto privilegiou o modelo mais simples: a Regressão Logística.
>
> Escolhemos no treino o limiar de 0,08834 pelo maior F2, que dá mais peso à sensibilidade. No teste nacional, o modelo identificou 675 dos 1.042 acidentes fatais, uma sensibilidade de 64,78%. Também houve 2.362 falsos positivos e 367 fatais não identificados. Esses resultados não demonstram que o sistema esteja pronto para uso clínico.

**Na interface:** abrir Resultados e mostrar a comparação e a matriz de confusão. Uma versão anterior já havia exposto o teste com outro limiar; a escolha corrigida não utilizou esse resultado.

### 5. Pernambuco e encerramento — Gabriel | 45 segundos

> Pernambuco é definido pela UF registrada na ocorrência. Na base completa são 3.013 acidentes; para avaliar o modelo, usamos somente os 558 que ficaram no teste. Desses, 59 foram fatais e o modelo identificou 32, com sensibilidade de 54,24%.
>
> Como a amostra é pequena e o modelo usa dados registrados pela PRF após o acidente, ainda é necessária validação para o uso real. O sistema apoia a análise e não substitui o médico regulador.

**Na interface:** mostrar o estudo de caso de PE. Não confundir os 3.013 registros da base com os 558 do teste.

## Perguntas prováveis

### Por que as colunas de desfecho não entram como preditoras?

Porque descrevem o que aconteceu depois do acidente e revelam a resposta. O alvo é derivado de `mortos > 0`; usar `mortos`, feridos ou `classificacao_acidente` como entrada provocaria vazamento de dados e não representaria as informações disponíveis no chamado.

### Por que `causa_acidente` foi removida?

Porque a causa é apurada pela PRF depois do atendimento. O modelo pretende apoiar uma decisão com informações iniciais do chamado; usar uma causa conhecida posteriormente tornaria a avaliação incompatível com esse uso ([ADR 0004](adr/0004-column-leakage-and-availability.md)).

### Qual métrica foi escolhida para o *Grid Search*?

A AUPRC (`average_precision`) foi escolhida para o Grid Search porque avalia a ordenação da classe rara sem fixar um limiar. A validação cruzada é estratificada em cinco folds. O limiar corrigido de 0,08834 maximiza o F2 nas previsões fora de fold do treino; o resultado do teste não foi usado nessa escolha. Uma versão anterior já havia aberto o teste com outro limiar.

### Por que não usar acurácia como única métrica?

Só 7,18% dos registros têm vítimas fatais. Um modelo que previsse sempre a classe não fatal teria aproximadamente 92,82% de acurácia e deixaria de identificar todos os acidentes fatais. A AUPRC média do baseline foi 0,0718; a métrica de busca ficou bem acima desse valor nos modelos treinados.

### Como o projeto evita que o balanceamento contamine a validação?

A reamostragem testada fica no `Pipeline` e é aplicada somente ao treino de cada *fold*; a validação mantém sua distribuição original. A comparação da Issue #18 escolheu, para a Regressão Logística final, o treinamento sem pesos de classe nem reamostragem. A seleção prévia de variáveis foi feita uma vez em todo o treino, antes dos folds, o que limita a independência da validação cruzada.

### Como será escolhido o limiar de decisão?

O limiar escolhido foi 0,08834, que maximiza o F2 nas previsões fora de fold do treino. O resultado do teste não foi usado para escolher o limiar corrigido, embora uma versão anterior já tivesse aberto esse conjunto com outro limiar. A regra dá mais peso à sensibilidade que à precisão e não usa os valores monetários antes citados no README.

### Como os resultados de Pernambuco serão avaliados?

O estudo usa `uf == "PE"` e avalia somente os registros pernambucanos que ficaram no conjunto de teste. Foram avaliados 558 casos, incluindo 59 fatais. Com o limiar 0,08834, a sensibilidade observada foi 54,24% e a especificidade foi 76,95%; os intervalos de confiança refletem a incerteza da amostra. Os 3.013 registros e 302 fatais referem-se à base estadual completa.

### O gráfico de coordenadas mostra onde o risco é maior?

Não. Ele mostra onde os acidentes observados estão localizados, sem ajustar pelo volume de tráfego ou pela quantidade de chamados. É uma visualização exploratória, não um mapa de risco.

### O modelo decide qual ambulância enviar?

Não. O projeto estima uma probabilidade para apoiar a triagem. A decisão final continua sendo do médico regulador, conforme o escopo e os limites legais descritos no README.

## Atualizações obrigatórias antes da apresentação

- [ ] Gabriel e Júlio devem confirmar a divisão e ensaiar a duração.
- [ ] Confirmar com o professor se a apresentação por duas pessoas atende à exigência de participação de toda a equipe indicada na Issue #29.
- [ ] Conferir no notebook de seleção estatística os critérios e resultados que serão apresentados.
- [ ] Conferir o link publicado e a navegação das quatro páginas antes de apresentar; se necessário, usar as figuras salvas do notebook 02d.
- [x] Página Resultados integrada pela PR #60.
- [x] Documentação de Resultados e Referências integrada pela PR #59. Não usar valores monetários removidos do README nem atribuí-los à escolha do limiar.
- [ ] Realizar um ensaio completo e cronometrado; registrar data, participantes, duração e ajustes. Confirmar se a Issue exige a presença dos cinco integrantes.
- [ ] Conferir as figuras e os números diretamente nos notebooks/artefatos antes da apresentação.

## Registro do ensaio

**Status:** ainda não realizado por este roteiro. Preencher após o ensaio real e registrar todos os participantes.

| Data | Participantes | Duração | Ajustes definidos |
|---|---|---:|---|
| A preencher | A confirmar com a equipe | A preencher | A preencher |
