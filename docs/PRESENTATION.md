# Roteiro da apresentação

**Data prevista:** 30/11/2026
**Duração planejada:** 30 minutos
**Status:** rascunho para revisão da equipe. A distribuição de falas e os tempos abaixo são uma proposta; confirmar com todos antes do ensaio.

> **Não apresentar este rascunho como resultado final ainda.** As Issues #13, #14, #15, #16, #17, #18, #19, #20, #21, #22, #23, #24 e #25 continuam abertas. Em particular, a métrica de otimização, os resultados comparativos dos modelos, o limiar, o estudo de caso de Pernambuco, o fluxograma e as páginas da interface precisam ser atualizados quando suas entregas forem revisadas.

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
- Dizer que a definição da divisão treino/teste e os critérios estatísticos ainda precisam ser apresentados após a conclusão da Issue #9.
- Explicar que colunas conhecidas somente após o acidente não podem ser preditoras. `mortos` define o alvo e não entra como entrada do modelo; `causa_acidente` foi excluída porque depende de apuração posterior ([ADR 0004](adr/0004-column-leakage-and-availability.md)).
- Atualizar a fala com o `Pipeline`, a estratégia de balanceamento e a métrica somente após as decisões das Issues #13, #14 e #18.
- Reforçar que o conjunto de teste fica reservado para a avaliação final.

### Página 3 — análise gráfica

**Responsável proposto:** Iran Clenes Jacinto Lucena (`IranClenes`)
**Tempo:** 6 minutos.

- Mostrar os gráficos da página 3 quando as Issues #22 e #24 estiverem integradas.
- Comparar os cinco atributos numéricos e as taxas de fatalidade por hora, dia da semana e mês. O trabalho preparado na [Issue #11](https://github.com/GSoaresTech/siater-ml/pull/41) observou, na base completa, taxas de 13,70% às 03h e 3,80% às 07h; 8,87% no domingo e 6,36% na quarta-feira; 8,27% em maio e 6,49% em janeiro. Confirmar os números após a revisão e a integração da PR #41.
- Explicar que a linha de referência é a taxa geral de 7,18% e que as tabelas mostram também o total de registros por período.
- Apresentar a dispersão das coordenadas como localização de ocorrências, não como risco ajustado pelo tráfego.
- Ressaltar que diferenças observadas são associações descritivas; não demonstram causa e efeito.

### Página 4 — comparação dos modelos

**Responsável proposto:** João Vitor Luna (`JoaoVitorLuna`)
**Tempo:** 6 minutos.

- Apresentar o *baseline* e os modelos que tiverem sido executados e avaliados até a data da apresentação.
- Preencher a tabela comparativa com métricas produzidas pelas Issues #15, #16, #17 e #19. Não inserir valores estimados ou provisórios como se fossem resultados finais.
- Explicar a métrica de otimização depois que a equipe concluir a Issue #14.
- Mostrar matrizes de confusão e curvas somente a partir dos arquivos gerados na avaliação final.

### Página 4 — estudo de caso de Pernambuco

**Responsável proposto:** Heitor Emanuel (`HeitorEmanuel`)
**Tempo:** 3 minutos.

- Aplicar o recorte `uf == "PE"`, conforme a proposta do [ADR 0003](adr/0003-pernambuco-scope.md).
- A base completa tem 3.013 ocorrências em PE e 302 com vítimas fatais (10,02%); esses números descrevem o conjunto estadual, não o subconjunto de teste.
- Preencher a comparação de desempenho nacional e estadual somente depois da Issue #20, usando os acidentes de PE que pertencem ao teste.
- Informar o número de casos fatais no teste estadual e discutir a incerteza decorrente do tamanho dessa amostra.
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

**Atualizar após a Issue #14.** Sensibilidade mede a parcela dos acidentes fatais identificados; F2 dá mais peso à sensibilidade que à precisão; AUPRC resume a relação entre precisão e sensibilidade para vários limiares; AUROC mede a capacidade de ordenar positivos acima de negativos ao longo dos limiares. A equipe ainda compara essas opções considerando os custos estimados dos erros, cujas fontes devem ser conferidas na #27. A métrica que escolhe hiperparâmetros e o limiar que transforma probabilidade em classe são decisões diferentes; a escolha do limiar será documentada na Issue #19.

### Por que não usar acurácia como única métrica?

Só 7,18% dos registros têm vítimas fatais. Um modelo que previsse sempre a classe não fatal teria aproximadamente 92,82% de acurácia e deixaria de identificar todos os acidentes fatais. A escolha final de métricas deve seguir a decisão da #14.

### Como o projeto evita que o balanceamento contamine a validação?

O princípio é aplicar qualquer reamostragem somente no treino de cada *fold*. O *fold* de validação permanece sem alteração. A estratégia e sua integração ao `Pipeline` devem ser atualizadas após as Issues #13 e #18.

### Como será escolhido o limiar de decisão?

O limiar será avaliado no treino, por validação cruzada, conforme o custo dos erros definido pela equipe. O conjunto de teste não será usado para ajustar esse limiar. Atualizar a resposta com o valor e a justificativa da Issue #19.

### Como os resultados de Pernambuco serão avaliados?

O estudo usa `uf == "PE"` e avalia somente os registros pernambucanos que ficaram no conjunto de teste. As métricas e o número de fatais na amostra de teste serão acrescentados após a Issue #20; os 3.013 registros e 302 fatais citados neste roteiro referem-se à base estadual completa.

### O gráfico de coordenadas mostra onde o risco é maior?

Não. Ele mostra onde os acidentes observados estão localizados, sem ajustar pelo volume de tráfego ou pela quantidade de chamados. É uma visualização exploratória, não um mapa de risco.

### O modelo decide qual ambulância enviar?

Não. O projeto estima uma probabilidade para apoiar a triagem. A decisão final continua sendo do médico regulador, conforme o escopo e os limites legais descritos no README.

## Atualizações obrigatórias antes da apresentação

- [ ] Confirmar com a equipe a distribuição das falas, os nomes e os tempos.
- [ ] Atualizar a métrica escolhida e sua justificativa após #14.
- [ ] Atualizar os resultados e o critério de corte da seleção estatística após #9.
- [ ] Atualizar a descrição do pré-processamento e do balanceamento após #13 e #18.
- [ ] Inserir resultados finais de cada modelo e o limiar após #15, #16, #17 e #19.
- [ ] Inserir métricas de Pernambuco e o tamanho da amostra de teste após #20.
- [ ] Confirmar que as quatro páginas e o fluxograma estão disponíveis após #21–#25.
- [ ] Conferir e atualizar os números descritivos após a integração das PRs correspondentes.
- [ ] Realizar um ensaio cronometrado com todos os cinco integrantes.
- [ ] Registrar abaixo a data, a duração e os ajustes definidos no ensaio.

## Registro do ensaio

**Status:** ainda não realizado por este roteiro. Preencher após o ensaio real com toda a equipe.

| Data | Participantes | Duração | Ajustes definidos |
|---|---|---:|---|
| A preencher | A confirmar com a equipe | A preencher | A preencher |
