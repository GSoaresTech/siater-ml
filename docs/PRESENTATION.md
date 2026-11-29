# Roteiro da apresentação

**Data prevista:** 30/11/2026
**Duração planejada:** 30 minutos
**Status:** roteiro atualizado com os resultados disponíveis em 29/11/2026. A distribuição de falas e os tempos abaixo seguem como proposta; confirmar com todos antes do ensaio.

> Os resultados de modelagem e de Pernambuco abaixo já constam nos notebooks e artefatos versionados na `main`. A página de resultados da Issue #25 está em uma PR draft aguardando integração à navegação da Issue #22. Custos de erro continuam sendo estimativas não verificadas (Issue #27), e o roteiro ainda precisa de confirmação dos integrantes e de ensaio real.

## Ordem das falas

O roteiro percorre as quatro páginas previstas para a interface. Os cinco integrantes atribuídos à apresentação têm pelo menos uma fala. A divisão é uma proposta baseada nas trilhas registradas nas Issues; os responsáveis devem confirmá-la em equipe.

| Ordem | Horário | Tempo | Parte | Responsável proposto |
|---|---:|---:|---|---|
| 1 | 00:00–01:00 | 1 min | Abertura e objetivo | Gabriel Soares (`GSoaresTech`) |
| 2 | 01:00–06:00 | 5 min | Página 1 — problema, contexto, base e alvo | Gabriel Soares (`GSoaresTech`) |
| 3 | 06:00–12:00 | 6 min | Página 2 — metodologia e decisões | Júlio Alves (`julioalves01967302`) |
| 4 | 12:00–18:00 | 6 min | Página 3 — análise gráfica | Iran Clenes Jacinto Lucena (`IranClenes`) |
| 5 | 18:00–24:00 | 6 min | Página 4 — comparação dos modelos | João Vitor Luna (`JoaoVitorLuna`) |
| 6 | 24:00–27:00 | 3 min | Página 4 — estudo de caso de Pernambuco | Heitor Emanuel (`HeitorEmanuel`) |
| 7 | 27:00–28:00 | 1 min | Encerramento e limitações | Gabriel Soares (`GSoaresTech`) |
| 8 | 28:00–30:00 | 2 min | Perguntas | Todos |

**Total planejado:** 30 minutos. Se a disciplina reservar os 30 minutos apenas para a exposição, ampliar a fala e mover as perguntas para o tempo adicional definido pelo professor.

## Guia de fala

### Abertura e página 1 — contexto

**Responsável proposto:** Gabriel Soares (`GSoaresTech`)
**Tempo:** 6 minutos, incluindo a abertura.

- Apresentar o problema: apoiar a triagem inicial de acidentes rodoviários para ajudar a avaliar a necessidade de suporte avançado.
- Explicar que o sistema estima a probabilidade de haver vítimas fatais a partir de informações do chamado.
- Reforçar que a ferramenta apoia a decisão do médico regulador e não substitui a avaliação clínica.
- Apresentar a base da PRF de 2025: 72.529 registros.
- Explicar o alvo: `alvo_fatal = 1` quando `mortos > 0`; são 5.210 casos (7,18%). A classificação textual registra 5.209 acidentes fatais; a diferença é um registro sem `classificacao_acidente`, mas com `mortos = 1`, mantido porque o desfecho é conhecido ([ADR 0002](adr/0002-target-variable.md)).
- Apresentar Pernambuco como recorte estadual (`uf == "PE"`), sem afirmar que o limite da UF identifica a central responsável por cada atendimento ([ADR 0003](adr/0003-pernambuco-scope.md)).

### Página 2 — metodologia

**Responsável proposto:** Júlio Alves (`julioalves01967302`)
**Tempo:** 6 minutos.

- Percorrer o fluxograma quando a entrega da Issue #21 estiver disponível.
- Explicar a separação entre análise e seleção de variáveis, pré-processamento, treino, validação e avaliação final.
- Explicar a divisão estratificada: 58.023 acidentes para treino e 14.506 para teste, com o teste reservado para a avaliação final. Os resultados da seleção estatística devem ser conferidos no notebook correspondente antes da fala.
- Explicar que colunas conhecidas somente após o acidente não podem ser preditoras. `mortos` define o alvo e não entra como entrada do modelo; `causa_acidente` foi excluída porque depende de apuração posterior ([ADR 0004](adr/0004-column-leakage-and-availability.md)).
- A métrica de busca é AUPRC (`average_precision`), com validação cruzada estratificada em 5 folds. O modelo final usa o pipeline sem reamostragem; a comparação da Issue #18 indicou melhor resultado para essa estratégia.
- Reforçar que o conjunto de teste fica reservado para a avaliação final.

### Página 3 — análise gráfica

**Responsável proposto:** Iran Clenes Jacinto Lucena (`IranClenes`)
**Tempo:** 6 minutos.

- Mostrar os gráficos da página 3 quando as Issues #22 e #24 estiverem integradas.
- Comparar os atributos numéricos e as taxas descritivas por hora, dia da semana e mês. Na base completa, a análise temporal encontrou taxas de 13,70% às 03h e 3,80% às 07h; 8,87% no domingo e 6,36% na quarta-feira; 8,27% em maio e 6,49% em janeiro. São associações descritivas, não previsões causais.
- Explicar que a linha de referência é a taxa geral de 7,18% e que as tabelas mostram também o total de registros por período.
- Apresentar a dispersão das coordenadas como localização de ocorrências, não como risco ajustado pelo tráfego.
- Ressaltar que diferenças observadas são associações descritivas; não demonstram causa e efeito.

### Página 4 — comparação dos modelos

**Responsável proposto:** João Vitor Luna (`JoaoVitorLuna`)
**Tempo:** 6 minutos.

- Apresentar a AUPRC média da validação cruzada: baseline 0,0718; Regressão Logística 0,3168; Árvore de Decisão 0,2898; KNN 0,2691; Random Forest 0,3221. A regra de um desvio padrão e menor complexidade selecionou a Regressão Logística para o modelo final.
- Explicar que a AUPRC é a métrica de busca e que a seleção foi feita em validação cruzada; não confundir isso com as métricas do teste.
- No teste nacional, a AUPRC foi 0,3119 e AUROC 0,8225. Com o limiar operacional exploratório de 0,01155, a sensibilidade foi 99,42%, a especificidade 11,89%, a precisão 8,03% e 88,92% dos casos foram sinalizados (1.036 verdadeiros positivos, 11.863 falsos positivos, 6 falsos negativos e 1.601 verdadeiros negativos).
- Explicar que o limiar usa custos estimados no README (R$ 1.150 para FP e R$ 120.000 para FN), ainda sem fonte conferida na Issue #27. Portanto, o resultado é exploratório, depende desses valores provisórios e não indica prontidão operacional. Mostrar as matrizes e curvas já geradas nos artefatos de avaliação.

### Página 4 — estudo de caso de Pernambuco

**Responsável proposto:** Heitor Emanuel (`HeitorEmanuel`)
**Tempo:** 3 minutos.

- Aplicar o recorte `uf == "PE"`, conforme a proposta do [ADR 0003](adr/0003-pernambuco-scope.md).
- A base completa tem 3.013 ocorrências em PE e 302 com vítimas fatais (10,02%); esses números descrevem o conjunto estadual, não o subconjunto de teste.
- No teste estadual, PE tem 558 acidentes, dos quais 59 fatais (10,57%). Com o mesmo limiar 0,01155, foram identificados os 59 fatais (sensibilidade 100%), mas a especificidade foi 4,81% e a precisão 11,05%; 475 dos 499 casos não fatais foram sinalizados.
- Informar que a amostra é pequena e que os intervalos de confiança são mais largos que os nacionais; não interpretar a sensibilidade observada como garantia de 100% em uso futuro.
- Não interpretar o recorte da UF como mapa de cobertura das centrais de regulação.

### Encerramento

**Responsável proposto:** Gabriel Soares (`GSoaresTech`)
**Tempo:** 1 minuto.

- Retomar o objetivo e o papel de apoio à decisão.
- Resumir as limitações: dados registrados pela PRF após o evento, variáveis estimáveis a partir do chamado e necessidade de validar o desempenho antes de qualquer uso operacional.
- Agradecer e abrir para perguntas.

## Perguntas prováveis

### Por que as colunas de desfecho não entram como preditoras?

Porque descrevem o que aconteceu depois do acidente e revelam a resposta. O alvo é derivado de `mortos > 0`; usar `mortos`, feridos ou `classificacao_acidente` como entrada provocaria vazamento de dados e não representaria as informações disponíveis no chamado.

### Por que `causa_acidente` foi removida?

Porque a causa é apurada pela PRF depois do atendimento. O modelo pretende apoiar uma decisão com informações iniciais do chamado; usar uma causa conhecida posteriormente tornaria a avaliação incompatível com esse uso ([ADR 0004](adr/0004-column-leakage-and-availability.md)).

### Qual métrica foi escolhida para o *Grid Search*?

A AUPRC (`average_precision`) foi escolhida para o Grid Search porque avalia a ordenação da classe rara sem fixar um limiar. A validação cruzada é estratificada em cinco folds. O limiar final de 0,01155 foi escolhido pelas previsões fora de fold do treino usando custos estimados de FP e FN; esses custos ainda aguardam verificação na Issue #27.

### Por que não usar acurácia como única métrica?

Só 7,18% dos registros têm vítimas fatais. Um modelo que previsse sempre a classe não fatal teria aproximadamente 92,82% de acurácia e deixaria de identificar todos os acidentes fatais. A AUPRC média do baseline foi 0,0718; a métrica de busca ficou bem acima desse valor nos modelos treinados.

### Como o projeto evita que o balanceamento contamine a validação?

O princípio é aplicar qualquer reamostragem somente no treino de cada *fold*. O *fold* de validação permanece sem alteração. A estratégia e sua integração ao `Pipeline` devem ser atualizadas após as Issues #13 e #18.

### Como será escolhido o limiar de decisão?

O limiar escolhido foi 0,01155, calculado a partir das previsões fora de fold do treino. O teste não participou da escolha. A justificativa usa R$ 1.150 por falso positivo e R$ 120.000 por falso negativo, valores estimados e ainda não verificados; por isso, o limiar precisa ser revisto se a Issue #27 confirmar outros custos.

### Como os resultados de Pernambuco serão avaliados?

O estudo usa `uf == "PE"` e avalia somente os registros pernambucanos que ficaram no conjunto de teste. Foram avaliados 558 casos, incluindo 59 fatais. Com o limiar 0,01155, a sensibilidade observada foi 100%, mas a especificidade foi 4,81%; os intervalos de confiança refletem a incerteza da amostra. Os 3.013 registros e 302 fatais citados anteriormente referem-se à base estadual completa.

### O gráfico de coordenadas mostra onde o risco é maior?

Não. Ele mostra onde os acidentes observados estão localizados, sem ajustar pelo volume de tráfego ou pela quantidade de chamados. É uma visualização exploratória, não um mapa de risco.

### O modelo decide qual ambulância enviar?

Não. O projeto estima uma probabilidade para apoiar a triagem. A decisão final continua sendo do médico regulador, conforme o escopo e os limites legais descritos no README.

## Atualizações obrigatórias antes da apresentação

- [ ] Confirmar com a equipe a distribuição das falas, os nomes e os tempos.
- [ ] Conferir no notebook de seleção estatística os critérios e resultados que serão apresentados.
- [ ] Conferir se a navegação e as páginas da interface (#22–#25) estão integradas e funcionando no dia da apresentação.
- [ ] Verificar a fonte dos custos usados para justificar o limiar (Issue #27); atualizar limiar e métricas do ponto de operação se os custos mudarem.
- [ ] Ensaiar a apresentação com todos os cinco integrantes, medir o tempo e registrar ajustes.
- [ ] Conferir as figuras e os números diretamente nos notebooks/artefatos antes da apresentação.

## Registro do ensaio

**Status:** ainda não realizado por este roteiro. Preencher após o ensaio real com toda a equipe.

| Data | Participantes | Duração | Ajustes definidos |
|---|---|---:|---|
| A preencher | A confirmar com a equipe | A preencher | A preencher |
