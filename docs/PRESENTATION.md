# Roteiro da apresentação

Roteiro para a equipe ensaiar a apresentação de 30/11/2026 (Issue #29). Não é material para o público: na apresentação, a tela mostra a [interface publicada](https://siater-ml.streamlit.app/), e as falas seguem as quatro páginas dela. Pelo item 13 da [diretriz](project-guidelines.pdf), toda a equipe está presente e responde aos questionamentos.

Todo número citado vem dos ADRs, de [`DOCUMENTATION.md`](DOCUMENTATION.md) ou dos arquivos de resultado [`avaliacao_final.json`](../models/results/avaliacao_final.json) e [`estudo_caso_pe.json`](../models/results/estudo_caso_pe.json). O limiar aparece como 0,0883, como na página de Resultados e no [ADR 0010](adr/0010-final-model-and-decision-threshold.md); o valor exato é 0,08834048.

## 1. Formato

- **Duração:** 6 minutos, com 5 min 30 s de exposição e 30 s de margem para a navegação. O limite é 7 minutos.
- **Condução:** @JoaoVitorLuna e @GSoaresTech fazem toda a exposição, com uma única troca, no meio. Enquanto um fala, o outro navega a interface.
- **Perguntas:** cada pergunta da seção 3 tem um integrante que responde primeiro, e os demais completam. As perguntas são a parte de fala de @HeitorEmanuel, @IranClenes e @julioalves01967302, que respondem primeiro à maioria delas.
- **Pergunta fora da lista:** responde quem souber. Se a resposta depender de um número que não está aqui, dizer em que ADR ou notebook ele está, sem estimar.

| Integrante | Parte da fala |
|---|---|
| @JoaoVitorLuna | Exposição das páginas 1 e 2 (2 min 30 s); perguntas 3.13 e 3.14 |
| @GSoaresTech | Exposição das páginas 3 e 4 e encerramento (3 min); perguntas 3.1 a 3.3 |
| @HeitorEmanuel | Perguntas 3.5, 3.6, 3.10 e 3.11 |
| @IranClenes | Perguntas 3.4, 3.9 e 3.15 |
| @julioalves01967302 | Perguntas 3.7, 3.8, 3.12 e 3.16 |

## 2. Roteiro

| Parte | Tempo | Responsável | Página e o que aparece na tela |
|---|---|---|---|
| 1. Problema, base e alvo | 00:00–01:00 (1 min) | @JoaoVitorLuna | Contexto: aviso "O sistema apoia, não decide" e bloco "Em números" |
| 2. Metodologia | 01:00–02:30 (1 min 30 s) | @JoaoVitorLuna | Metodologia: fluxograma e, se sobrar tempo, uma etapa aberta |
| 3. Análise gráfica | 02:30–03:15 (45 s) | @GSoaresTech | Análise gráfica: "Tipo de acidente" no Brasil e em Pernambuco |
| 4. Modelos e limiar | 03:15–04:45 (1 min 30 s) | @GSoaresTech | Resultados: "O modelo final no teste", comparação e matriz de confusão |
| 5. Pernambuco, limites e encerramento | 04:45–05:30 (45 s) | @GSoaresTech | Resultados: "Estudo de caso: Pernambuco" e "Limites dos resultados" |
| Margem | 05:30–06:00 (30 s) | — | Atrasos da navegação |

Os pontos abaixo são lembretes em frases curtas, não um texto para ler. Cada parte indica a fonte dos números.

### Parte 1. Problema, base e alvo — @JoaoVitorLuna, 1 min

**Na tela:** página Contexto. Apontar o aviso "O sistema apoia, não decide" e os quatro números de "Em números".

- Problema: logo após o chamado, a central de regulação escolhe entre suporte básico e avançado com pouca informação.
- Objetivo: estimar a probabilidade de o acidente ter vítima fatal com o que se sabe ou se estima no chamado.
- O sistema apoia; quem decide é o médico regulador.
- Base: PRF, `datatran2025.csv`, 72.529 acidentes de 2025 e 30 atributos.
- Alvo: `alvo_fatal = 1` quando `mortos > 0`, com 5.210 fatais (7,18%). A classe rara orienta as escolhas seguintes.
- Estudo de caso: Pernambuco, `uf == "PE"`, com 3.013 acidentes e 10,02% de fatais.

**Fontes:** [ADR 0002](adr/0002-target-variable.md), [ADR 0003](adr/0003-pernambuco-scope.md) e [`DOCUMENTATION.md`](DOCUMENTATION.md), seção 1.

### Parte 2. Metodologia — @JoaoVitorLuna, 1 min 30 s

**Na tela:** página Metodologia, no fluxograma. Abrir uma etapa só se sobrar tempo, de preferência "7. Avaliação".

- Divisão estratificada 80/20: 58.023 acidentes no treino e 14.506 no teste. O teste só entra no fim.
- Vazamento de dados (*data leak*): saem as 7 colunas de desfecho, `id`, `regional` e `causa_acidente`, que só existe depois da apuração da PRF. Ficam 20 candidatas.
- Seleção estatística no treino: p-valor menor que 0,05 e tamanho de efeito de pelo menos 0,05. Ficam 14 colunas de origem, mais `hora`.
- *Pipeline*: imputação, *one-hot encoding*, `log1p` e padronização, ajustados no treino de cada *fold*.
- Balanceamento: 4 estratégias comparadas; venceu treinar sem balancear.
- *Baseline*, Regressão Logística, Árvore de Decisão, KNN e *Random Forest*, com *Grid Search* em 5 *folds* estratificados e AUPRC como métrica.
- Passagem: anunciar a página 3 e passar a palavra a @GSoaresTech.

**Fontes:** [`DOCUMENTATION.md`](DOCUMENTATION.md), seções 2.3 a 2.5; [ADR 0004](adr/0004-column-leakage-and-availability.md), [ADR 0005](adr/0005-statistical-feature-selection.md), [ADR 0006](adr/0006-preprocessing-strategies.md), [ADR 0007](adr/0007-hour-as-temporal-feature.md), [ADR 0008](adr/0008-optimization-metric.md) e [ADR 0009](adr/0009-class-balancing-strategy.md).

### Ideia central das partes 3 a 5

O sistema monta uma lista dos acidentes, do mais grave ao menos grave, e traça uma linha de corte: acima da linha, sugere a ambulância avançada. As partes 3 a 5 usam essa imagem em linguagem simples; o termo técnico aparece entre parênteses para quem for responder às perguntas. Ao citar um número, dizer o valor da tela e, em seguida, a tradução ("64,78%, ou seja, cerca de 2 em cada 3").

O modelo não acerta sempre: ordena os acidentes pelo risco melhor que o acaso, e a linha de corte troca alarmes falsos por mais graves encontrados.

### Parte 3. Análise gráfica — @GSoaresTech, 45 s

**Na tela:** página Análise gráfica, com o recorte "Brasil" e a variável "Tipo de acidente"; depois, trocar o recorte para "Pernambuco".

- Os dados antes do modelo: cada barra é um tipo de acidente, e a altura diz quantos, em cada 100, tiveram morte.
- A linha tracejada é a média: cerca de 7 em cada 100 no Brasil (7,18%).
- Colisão frontal e atropelamento de pedestre são as barras mais altas, cerca de 4 vezes a média. Ler o valor na tela.
- Em Pernambuco, a média sobe para cerca de 10 em cada 100 (9,90%).
- Cuidado: o gráfico mostra o que aparece junto, não prova o que causa a morte.
- Se perguntarem pelos números: a página usa só o treino, com 58.023 acidentes no Brasil e 2.455 em Pernambuco, não os 3.013 da base inteira.

**Fontes:** página Análise gráfica; [`DOCUMENTATION.md`](DOCUMENTATION.md), seção 2.2; notebook `02c_graficos_categoricas.ipynb`, em que o atropelamento de pedestre tem 4,11 vezes a taxa geral na base completa; e [`estudo_caso_pe.json`](../models/results/estudo_caso_pe.json), amostra "PE no treino".

### Parte 4. O modelo e a linha de corte — @GSoaresTech, 1 min 30 s

**Na tela:** topo da página Resultados, em "O modelo final no teste". A comparação entre os modelos e a matriz de confusão ficam para as perguntas.

- O que o modelo olha: o que aconteceu (tipo de acidente, pessoas e veículos), onde (UF, rodovia, km, município, latitude e unidade da PRF), quando (hora e fase do dia) e como é a via (tipo de pista, traçado e uso do solo).
- Como aprende: nos 58.023 acidentes do treino, quais combinações dessas características aparecem mais nos acidentes com morte. Para um acidente novo, calcula uma chance e o coloca na lista.
- Prova final (conjunto de teste): 1 em cada 5 acidentes ficou guardado, e nenhum modelo o viu no treino.
- Quatro modelos testados. A Regressão Logística empatou na prática com o melhor (AUPRC de 0,3168 contra 0,3221) e é a mais fácil de explicar ao médico.
- Linha de corte (limiar de decisão): 0,0883, cerca de 9% de chance. Parece baixo, mas morte é rara: 7 em cada 100 acidentes. Com 50%, o sistema quase nunca alertaria e pegaria só 7,87% dos fatais.
- "Fatais identificados" (sensibilidade), 64,78%: cerca de 2 em cada 3 acidentes com morte recebem o alerta, ou 675 de 1.042.
- "Indicações corretas" (precisão), 22,23%: de cada 100 alertas, cerca de 22 eram mesmo graves.
- O preço, no texto abaixo dos quadros: cerca de 3,5 ambulâncias avançadas sem necessidade para cada fatal encontrado (2.362 falsos positivos), e cerca de 1 em cada 3 fatais passa sem alerta (367 falsos negativos).
- Baixar a linha acharia mais graves, com mais alarmes falsos; a linha escolhida equilibra os dois lados.
- Se faltar tempo, cortar a frase sobre a linha em 50%.

**Fontes:** [ADR 0010](adr/0010-final-model-and-decision-threshold.md), que lista as colunas usadas pelo modelo; [ADR 0007](adr/0007-hour-as-temporal-feature.md); [`DOCUMENTATION.md`](DOCUMENTATION.md), seção 2.3; e [`avaliacao_final.json`](../models/results/avaliacao_final.json).

### Parte 5. Pernambuco, limites e encerramento — @GSoaresTech, 45 s

**Na tela:** página Resultados, em "Estudo de caso: Pernambuco", com o aviso "Amostra pequena", e depois em "Limites dos resultados".

- Pernambuco: o mesmo modelo, sem nenhum ajuste, nos 558 acidentes do estado que estavam na prova final. Desses, 59 tiveram morte. Não são os 3.013 acidentes de PE da base inteira.
- O sistema alertou 32 dos 59: pouco mais da metade (sensibilidade de 54,24%).
- São poucos casos: o valor real provavelmente fica entre 41,7% e 66,3% (intervalo de confiança de 95%), e a diferença para o resto do país pode ser acaso.
- Limites: no chamado, quem liga só estima quantas pessoas e veículos há; é um ano de dados e uma única divisão; e a chance serve para ordenar o risco, não é uma probabilidade exata.
- Fecho: o SIATER-ML não decide. Ele organiza a informação, e quem escolhe a ambulância é o médico regulador. Abrir para perguntas.

**Fontes:** [`estudo_caso_pe.json`](../models/results/estudo_caso_pe.json), [`DOCUMENTATION.md`](DOCUMENTATION.md), seção 3.4, e o verbete "Intervalo de confiança" do [glossário](GLOSSARY.md).

## 3. Perguntas prováveis

Respostas de duas a quatro frases. Responde primeiro quem está indicado; os demais completam. A base indica onde conferir os números.

### 3.1. O modelo usa alguma informação que entrega a resposta?

**Responde:** @GSoaresTech. **Base:** [ADR 0002](adr/0002-target-variable.md) e [ADR 0004](adr/0004-column-leakage-and-availability.md).

Não. O alvo vem de `mortos > 0`, e as sete colunas de desfecho (`mortos`, `feridos_leves`, `feridos_graves`, `feridos`, `ilesos`, `ignorados` e `classificacao_acidente`) saíram antes de qualquer análise com o alvo, porque juntas permitem deduzir `mortos` por subtração. Imputação, codificação e escala são ajustadas só no treino de cada *fold*, dentro do `Pipeline`.

### 3.2. Por que `causa_acidente` ficou de fora, se provavelmente ajudaria o modelo?

**Responde:** @GSoaresTech. **Base:** [ADR 0004](adr/0004-column-leakage-and-availability.md).

Porque a causa principal só existe depois da apuração da PRF, e a central não a tem no chamado. As duas causas mais frequentes, "Ausência de reação do condutor" e "Reação tardia ou ineficiente do condutor", somam 30,70% dos registros e são julgamentos sobre o condutor. Com ela, as métricas do teste descreveriam um uso que não existe; sem ela, o desempenho provavelmente é menor, mas o modelo não usa informação posterior ao acidente.

### 3.3. Por que AUPRC no *Grid Search*, e não AUROC ou F1?

**Responde:** @GSoaresTech. **Base:** [ADR 0008](adr/0008-optimization-metric.md) e [ADR 0010](adr/0010-final-model-and-decision-threshold.md).

A AUPRC mede se os fatais ficam no topo da ordenação, não depende do limiar e cai a cada alarme falso. A AUROC mede os alarmes falsos contra os cerca de 10.771 não fatais de cada *fold* de validação e quase não registra a perda de precisão. F1 e F2 dentro do *Grid Search* seriam calculados no limiar 0,5, que depois é trocado. O piso da AUPRC é a proporção de fatais, 0,0718, e os modelos ficaram entre 0,2691 e 0,3221.

### 3.4. Por que não usar a acurácia?

**Responde:** @IranClenes. **Base:** [ADR 0008](adr/0008-optimization-metric.md) e [ADR 0010](adr/0010-final-model-and-decision-threshold.md).

Com 7,18% de fatais, o *baseline* que sempre responde "não fatal" acerta 92,82% e não identifica nenhum fatal. No teste, a Regressão Logística no limiar 0,5 tem acurácia de 0,9281 e pega 7,87% dos fatais; no limiar 0,0883, a acurácia cai para 0,8119, e a sensibilidade sobe para 64,78%. Aqui, acurácia maior significa um modelo pior para o problema.

### 3.5. Como o balanceamento fica dentro do *fold*, sem contaminar a validação?

**Responde:** @HeitorEmanuel. **Base:** [ADR 0009](adr/0009-class-balancing-strategy.md).

A reamostragem fica dentro do `Pipeline` do `imbalanced-learn`, que só a aplica no `fit`: o *SMOTE* e o *undersampling* mexem nas quatro partes de treino de cada rodada, e a parte de validação mantém a proporção real de fatais. Na comparação, treinar sem balanceamento teve a maior AUPRC (0,3168) e ficou acima das outras três estratégias nos 5 *folds*. Por isso o modelo final não reamostra; o desbalanceamento é tratado pela AUPRC, pela estratificação dos *folds* e pelo limiar.

### 3.6. A seleção de variáveis também foi feita dentro dos *folds*?

**Responde:** @HeitorEmanuel. **Base:** [`DOCUMENTATION.md`](DOCUMENTATION.md), seção 2.4.

Não. Imputação, codificação e padronização são ajustadas no treino de cada *fold*, mas a seleção estatística foi feita uma vez sobre todo o treino, antes da validação cruzada. Isso pode deixar a AUPRC da validação otimista e está registrado como limitação. O teste não participou da seleção.

### 3.7. Como o limiar de decisão foi escolhido?

**Responde:** @julioalves01967302. **Base:** [ADR 0008](adr/0008-optimization-metric.md) e [ADR 0010](adr/0010-final-model-and-decision-threshold.md).

É o limiar de maior F2 nas previsões fora do *fold* do treino, 0,0883 (0,08834048), por um critério fixado no ADR 0008 antes de qualquer contato com o teste. O F2 dá mais peso à sensibilidade sem ignorar a precisão e equivale ao limiar de menor custo quando o falso negativo custa 10 vezes o falso positivo. Com 0,5, o modelo pegaria só 8,54% dos fatais do treino. No teste, o limiar 0,0883 pega 64,78% dos fatais e sinaliza 20,94% dos acidentes.

### 3.8. O teste foi usado para escolher alguma coisa?

**Responde:** @julioalves01967302. **Base:** [ADR 0010](adr/0010-final-model-and-decision-threshold.md) e [`DOCUMENTATION.md`](DOCUMENTATION.md), seção 2.6.

A seleção de variáveis, os hiperparâmetros, o modelo e o limiar saíram do treino. Há duas ressalvas registradas: o agrupamento dos valores raros de `tracado_via` foi identificado na base completa, e uma primeira versão abriu o teste com o limiar 0,0115, escolhido com custos não conferidos e depois substituído. A correção não usou aqueles números e seguiu o critério do ADR 0008 nas previsões fora do *fold* do treino. Por isso registramos que o teste não é totalmente inédito para a equipe.

### 3.9. Por que Regressão Logística, se o *Random Forest* teve AUPRC maior?

**Responde:** @IranClenes. **Base:** [ADR 0010](adr/0010-final-model-and-decision-threshold.md).

A diferença foi de 0,0053 (0,3221 contra 0,3168), menor que o desvio-padrão entre *folds* de cada um dos dois (0,0149 e 0,0099). A regra escolhe o mais simples entre os modelos a menos de um desvio-padrão da melhor média, e a Regressão Logística é mais fácil de explicar ao médico regulador e à banca do que 200 árvores. No teste, o *Random Forest* ficou 0,0019 acima, dentro da mesma variação.

### 3.10. Por que Pernambuco pela UF, e não pela regional da PRF?

**Responde:** @HeitorEmanuel. **Base:** [ADR 0003](adr/0003-pernambuco-scope.md).

`uf == "PE"` seleciona 3.013 acidentes, com 302 fatais (10,02%); `regional == "SPRF-PE"` selecionaria 3.108, incluindo 109 registros da Bahia e deixando de fora 14 de Pernambuco. A UF corresponde ao território do estudo. Nenhum dos dois critérios identifica a central de regulação que atende cada local.

### 3.11. Por que treinar com dados do país todo para atuar em Pernambuco?

**Responde:** @HeitorEmanuel. **Base:** [`estudo_caso_pe.json`](../models/results/estudo_caso_pe.json) e o verbete "Intervalo de confiança" do [glossário](GLOSSARY.md).

Pernambuco tem 243 fatais no treino, contra 4.168 no treino nacional, pouco para ajustar e validar um modelo próprio em 5 *folds*. O estudo aplica o modelo nacional, sem reajuste, aos 558 acidentes de PE do teste: sensibilidade de 54,24%, com intervalo de 41,7% a 66,3%. A diferença para o resto do país, de −11,2 pontos, tem intervalo de −24,1 a +1,3 pontos e não se distingue do acaso.

### 3.12. Os campos que o modelo usa existem mesmo no momento do chamado?

**Responde:** @julioalves01967302. **Base:** [ADR 0004](adr/0004-column-leakage-and-availability.md) e o verbete "Defasagem entre treino e uso" do [glossário](GLOSSARY.md).

Metade das 20 candidatas é só estimável: `pessoas`, `veiculos`, `tipo_acidente`, `km` e a localização vêm de quem liga, com erro. O modelo aprende com o valor apurado pela PRF e, no uso, receberia a estimativa; é a defasagem entre treino e uso, e por isso as métricas do teste tendem a ser otimistas. Como 80,92% dos acidentes têm até 2 veículos, o erro costuma ser pequeno, mas cresce num engavetamento.

### 3.13. Quanto custam os erros, e os custos entraram na escolha do limiar?

**Responde:** @JoaoVitorLuna. **Base:** [`DOCUMENTATION.md`](DOCUMENTATION.md), seção 4; [ADR 0008](adr/0008-optimization-metric.md) e [ADR 0010](adr/0010-final-model-and-decision-threshold.md).

Não como valores exatos. Os valores por saída de ambulância e o de R$ 120 mil citados no README original não foram confirmados nas fontes e foram removidos; o Ipea estima, para rodovias federais e em valores de dezembro de 2014, R$ 96.747,79 por acidente com vítimas e R$ 664.821,46 por acidente com fatalidade, custos sociais que não equivalem ao custo evitável por um despacho. O ADR 0008 usa só a ordem de grandeza: o falso negativo custa mais, mas o falso positivo não é gratuito. O F2 equivale a uma razão de 10 entre os dois erros; com custos conferidos, o limiar pode ser recalculado sem tocar no teste.

### 3.14. O sistema decide qual ambulância enviar?

**Responde:** @JoaoVitorLuna. **Base:** página Contexto e [`DOCUMENTATION.md`](DOCUMENTATION.md), seções 1 e 4.

Não. O modelo estima uma probabilidade, e a decisão é do médico regulador, como diz o aviso da interface, que cita a Lei nº 12.842/2013 e a Resolução CFM nº 2.110/2014; a regulação médica e os dois tipos de suporte estão na Portaria GM/MS nº 2.048/2002. O desfecho estudado é a morte registrada pela PRF, que não equivale a uma indicação clínica validada, e o sistema não passou por validação clínica ou operacional.

### 3.15. Uma probabilidade de 30% quer dizer 30% de chance de morte?

**Responde:** @IranClenes. **Base:** [ADR 0009](adr/0009-class-balancing-strategy.md) e [ADR 0010](adr/0010-final-model-and-decision-threshold.md).

Não dá para afirmar. Sem balanceamento, a probabilidade média fora do *fold* (0,0720) acompanha os 7,18% de fatais, mas não verificamos se cada faixa de probabilidade corresponde à frequência real. A probabilidade serve para ordenar os acidentes pelo risco, como diz "Limites dos resultados" na página de Resultados.

### 3.16. Os gráficos mostram que uma característica causa mortes?

**Responde:** @julioalves01967302. **Base:** página Análise gráfica e [`DOCUMENTATION.md`](DOCUMENTATION.md), seção 3.1.

Não. Eles comparam a taxa de fatais entre categorias ou distribuições nos registros do treino, sem controlar outras variáveis. Descrevem associações, e a própria página avisa isso.

## 4. Plano de contingência

Quem opera a contingência é o condutor que não está falando naquele momento.

### Antes de começar

- [ ] Dez minutos antes, abrir a [interface publicada](https://siater-ml.streamlit.app/) e passar pelas quatro páginas. Se o app estiver em pausa, clicar em *Yes, get this app back up!* e aguardar ([README](../README.md)).
- [ ] Abrir a Análise gráfica com "Tipo de acidente" no Brasil e em Pernambuco: na primeira vez, a página carrega a base da PRF, e a apresentação não deve esperar por isso.
- [ ] No computador da apresentação, deixar a interface rodando localmente em outra aba, com os comandos da seção 6 do [README](../README.md):

  ```bash
  python3 -m venv .venv
  source .venv/bin/activate
  pip install -r requirements.txt
  streamlit run app/app.py   # http://localhost:8501
  ```

- [ ] Tirar capturas de tela das quatro páginas, nas telas indicadas no roteiro, e deixá-las numa pasta aberta no computador.
- [ ] Deixar abertas as figuras de reserva abaixo e a [documentação](DOCUMENTATION.md) no GitHub, que mostra o fluxograma e as matrizes de confusão.
- [ ] Deixar um cronômetro à vista de quem está falando.

### Durante a apresentação

| Situação | O que fazer |
|---|---|
| App em pausa ao abrir | Clicar em *Yes, get this app back up!* e, enquanto reinicia, falar a parte 1 com os números do roteiro. |
| Link não abre em 1 minuto | Trocar para a aba local, `http://localhost:8501`. |
| Uma página dá erro | Seguir com a captura de tela ou a figura de reserva daquela página. |
| Sem internet e sem a versão local | Usar as capturas de tela e as figuras de `docs/figures/`, que estão no repositório clonado. |

### Figuras de reserva

| Página | Figura |
|---|---|
| Contexto | Sem figura; os números estão na parte 1 do roteiro. |
| Metodologia | [`fluxograma.png`](figures/fluxograma.png) |
| Análise gráfica | [`02c_taxa_fatais_tipo_acidente.png`](figures/02c_taxa_fatais_tipo_acidente.png) |
| Resultados, modelo final | [`05a_matriz_confusao_regressao_logistica_limiar_escolhido.png`](figures/05a_matriz_confusao_regressao_logistica_limiar_escolhido.png), [`05a_curvas_precisao_recall.png`](figures/05a_curvas_precisao_recall.png) e [`05a_f2_por_limiar.png`](figures/05a_f2_por_limiar.png) |
| Resultados, Pernambuco | [`05b_matriz_confusao_pe.png`](figures/05b_matriz_confusao_pe.png) |

As figuras dos notebooks 02c e 02d foram geradas com a base completa, e a página de Análise gráfica usa só o treino; os números delas diferem dos da tela. Mostrar a figura sem ler números dela.

## 5. Registro de ensaios

Ensaiar com a interface publicada, cronometrando a exposição e as perguntas separadamente. Preencher uma linha depois de cada ensaio e levar os ajustes para o roteiro.

**Status:** nenhum ensaio registrado até a abertura do PR deste roteiro.

| Data | Presentes | Duração | Ajustes definidos |
|---|---|---|---|
| | | | |
