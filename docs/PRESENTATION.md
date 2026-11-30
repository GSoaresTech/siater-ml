# Roteiro da apresentação

Roteiro para a equipe ensaiar a apresentação de 30/11/2026 (Issue #29). Não é material para o público: na apresentação, a tela mostra a [interface publicada](https://siater-ml.streamlit.app/), e as falas seguem as quatro páginas dela. Pelo item 13 da [diretriz](project-guidelines.pdf), toda a equipe está presente e responde aos questionamentos.

Todo número citado vem dos ADRs, de [`DOCUMENTATION.md`](DOCUMENTATION.md) ou dos arquivos de resultado [`avaliacao_final.json`](../models/results/avaliacao_final.json) e [`estudo_caso_pe.json`](../models/results/estudo_caso_pe.json). O limiar aparece como 0,0883, como na página de Resultados e no [ADR 0010](adr/0010-final-model-and-decision-threshold.md); o valor exato é 0,08834048.

## 1. Formato

- **Duração:** 6 minutos, com 5 min 30 s de exposição e 30 s de margem para a navegação. O limite é 7 minutos.
- **Condução:** @julioalves01967302 e @GSoaresTech, sorteados pela equipe, fazem toda a exposição, com uma única troca, no meio. Enquanto um fala, o outro navega a interface.
- **Perguntas:** cada pergunta da seção 3 tem um integrante que responde primeiro, e os demais completam. As perguntas são a parte de fala de @HeitorEmanuel, @IranClenes e @JoaoVitorLuna, que respondem primeiro à maioria delas.
- **Pergunta fora da lista:** responde quem souber. Se a resposta depender de um número que não está aqui, dizer em que ADR ou notebook ele está, sem estimar.

| Integrante | Parte da fala |
|---|---|
| @julioalves01967302 | Exposição das páginas 1 e 2 (2 min 30 s); perguntas 3.13 e 3.14 |
| @GSoaresTech | Exposição das páginas 3 e 4 e encerramento (3 min); perguntas 3.1 a 3.3 |
| @HeitorEmanuel | Perguntas 3.5, 3.6, 3.10 e 3.11 |
| @IranClenes | Perguntas 3.4, 3.9 e 3.15 |
| @JoaoVitorLuna | Perguntas 3.7, 3.8, 3.12 e 3.16 |

## 2. Roteiro

| Parte | Tempo | Responsável | Página e o que aparece na tela |
|---|---|---|---|
| 1. Problema, base e alvo | 00:00–01:00 (1 min) | @julioalves01967302 | Contexto: aviso "O sistema apoia, não decide" e bloco "Em números" |
| 2. Metodologia | 01:00–02:30 (1 min 30 s) | @julioalves01967302 | Metodologia: fluxograma e, se sobrar tempo, uma etapa aberta |
| 3. Análise gráfica | 02:30–03:15 (45 s) | @GSoaresTech | Análise gráfica: "Tipo de acidente" no Brasil e em Pernambuco |
| 4. Modelos e limiar | 03:15–04:45 (1 min 30 s) | @GSoaresTech | Resultados: "O modelo final no teste", comparação e matriz de confusão |
| 5. Pernambuco, limites e encerramento | 04:45–05:30 (45 s) | @GSoaresTech | Resultados: "Estudo de caso: Pernambuco" e "Limites dos resultados" |
| Margem | 05:30–06:00 (30 s) | — | Atrasos da navegação |

Os pontos abaixo são lembretes em frases curtas, não um texto para ler. Cada parte indica a fonte dos números.

### Parte 1. Problema, base e alvo — @julioalves01967302, 1 min

**Na tela:** página Contexto. Apontar o aviso "O sistema apoia, não decide" e os quatro números de "Em números".

- Problema: logo após o chamado, a central de regulação escolhe entre suporte básico e avançado com pouca informação.
- Objetivo: estimar a probabilidade de o acidente ter vítima fatal com o que se sabe ou se estima no chamado.
- O sistema apoia; quem decide é o médico regulador.
- Base: PRF, `datatran2025.csv`, 72.529 acidentes de 2025 e 30 atributos.
- Alvo: `alvo_fatal = 1` quando `mortos > 0`, com 5.210 fatais (7,18%). A classe rara orienta as escolhas seguintes.
- Estudo de caso: Pernambuco, `uf == "PE"`, com 3.013 acidentes e 10,02% de fatais.

**Fontes:** [ADR 0002](adr/0002-target-variable.md), [ADR 0003](adr/0003-pernambuco-scope.md) e [`DOCUMENTATION.md`](DOCUMENTATION.md), seção 1.

### Parte 2. Metodologia — @julioalves01967302, 1 min 30 s

**Na tela:** página Metodologia, no fluxograma. Abrir uma etapa só se sobrar tempo, de preferência "7. Avaliação".

- Divisão estratificada 80/20: 58.023 acidentes no treino e 14.506 no teste. O teste só entra no fim.
- Vazamento de dados (*data leak*): saem as 7 colunas de desfecho, `id`, `regional` e `causa_acidente`, que só existe depois da apuração da PRF. Ficam 20 candidatas.
- Seleção estatística no treino: p-valor menor que 0,05 e tamanho de efeito de pelo menos 0,05. Ficam 14 colunas de origem, mais `hora`.
- *Pipeline*: imputação, *one-hot encoding*, `log1p` e padronização, ajustados no treino de cada *fold*.
- Balanceamento: 4 estratégias comparadas; venceu treinar sem balancear.
- *Baseline*, Regressão Logística, Árvore de Decisão, KNN e *Random Forest*, com *Grid Search* em 5 *folds* estratificados e AUPRC como métrica.
- Passagem: anunciar a página 3 e passar a palavra a @GSoaresTech.

**Fontes:** [`DOCUMENTATION.md`](DOCUMENTATION.md), seções 2.3 a 2.5; [ADR 0004](adr/0004-column-leakage-and-availability.md), [ADR 0005](adr/0005-statistical-feature-selection.md), [ADR 0006](adr/0006-preprocessing-strategies.md), [ADR 0007](adr/0007-hour-as-temporal-feature.md), [ADR 0008](adr/0008-optimization-metric.md) e [ADR 0009](adr/0009-class-balancing-strategy.md).

### Parte 3. Análise gráfica — @GSoaresTech, 45 s

**Na tela:** página Análise gráfica, com o recorte "Brasil" e a variável "Tipo de acidente"; depois, trocar o recorte para "Pernambuco".

- A página mostra as 14 variáveis selecionadas, calculadas só no treino: 58.023 acidentes no Brasil e 2.455 em Pernambuco, não os 3.013 da base inteira.
- A linha tracejada é a taxa de fatais do recorte; as barras acima dela são os tipos de acidente com mais fatais que a média.
- Em Pernambuco, a mesma variável tem outra taxa de referência.
- São associações, não causas.

**Fontes:** [`DOCUMENTATION.md`](DOCUMENTATION.md), seção 2.2, e [`estudo_caso_pe.json`](../models/results/estudo_caso_pe.json), amostra "PE no treino".

### Parte 4. Modelos e limiar — @GSoaresTech, 1 min 30 s

**Na tela:** página Resultados, em "O modelo final no teste", "Comparação entre os modelos" e na matriz de confusão do modelo final.

- AUPRC na validação cruzada: *Random Forest* 0,3221, Regressão Logística 0,3168 e *baseline* 0,0718.
- A diferença de 0,0053 é menor que a variação entre *folds*: fica a Regressão Logística, mais simples de explicar.
- Limiar 0,0883: o de maior F2 nas previsões fora do *fold* do treino, sem olhar o teste. Com 0,5, o modelo pegaria só 7,87% dos fatais do teste.
- Teste nacional: 14.506 acidentes e 1.042 fatais. O modelo identificou 675 e deixou passar 367.
- Sensibilidade de 64,78%, especificidade de 82,46% e precisão de 22,23%.
- O preço: 2.362 falsos positivos, cerca de 3,5 ambulâncias avançadas sem necessidade para cada fatal identificado.

**Fontes:** [ADR 0010](adr/0010-final-model-and-decision-threshold.md) e [`avaliacao_final.json`](../models/results/avaliacao_final.json).

### Parte 5. Pernambuco, limites e encerramento — @GSoaresTech, 45 s

**Na tela:** página Resultados, em "Estudo de caso: Pernambuco" e depois em "Limites dos resultados".

- Mesmo modelo e mesmo limiar, sem reajuste, nos 558 acidentes de PE do teste, com 59 fatais. Não são os 3.013 da base inteira.
- O modelo identificou 32 dos 59: sensibilidade de 54,24%, com intervalo de confiança de 95% de 41,7% a 66,3%.
- A diferença para o resto do país não se distingue do acaso, porque a amostra é pequena.
- Limites: campos estimáveis no chamado, um ano de dados, uma única divisão e probabilidade não conferida contra a frequência real.
- Fecho: o sistema apoia a triagem, e a decisão é do médico regulador. Abrir para perguntas.

**Fontes:** [`estudo_caso_pe.json`](../models/results/estudo_caso_pe.json), [`DOCUMENTATION.md`](DOCUMENTATION.md), seção 3.4, e o verbete "Intervalo de confiança" do [glossário](GLOSSARY.md).
