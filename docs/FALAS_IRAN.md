# Roteiro de fala — Iran

Material de apoio para apresentação. As falas estão escritas em linguagem simples; ajuste as palavras para que soem naturais para você. A divisão oficial de falas ainda deve ser confirmada com a equipe.

## Resumo das contribuições

| Issue | Entrega | Situação consultada |
|---|---|---|
| #4 | Descrição das cinco colunas numéricas, histogramas e boxplots, candidatos IQR, checagem das coordenadas e proposta de tratamento | PR #35 integrada |
| #6 | Conversão de datas e horas, contagens por período, consistência dos campos e ideias de recursos temporais | PR #34 integrada |
| #11 | Gráficos das variáveis numéricas e temporais comparados com o desfecho | PR #41 integrada |
| #25 | Página de resultados da interface e estudo de Pernambuco | Issue fechada; versão final integrada pela PR #60, que substituiu a PR #52 |
| #29 | Roteiro da apresentação e estas notas pessoais de fala | PR #42 ainda aguarda confirmação das falas e ensaio da equipe |

## Fala principal — análise dos dados (aprox. 6 minutos)

### 1. Abertura

“Na minha parte, vou mostrar como analisamos os dados numéricos e temporais dos acidentes. O objetivo desta etapa é entender os registros, encontrar padrões e verificar possíveis problemas de qualidade. Esses gráficos ajudam a descrever os dados; sozinhos, não provam que uma característica cause um acidente fatal.”

### 2. Valores numéricos e outliers

“Começamos com cinco colunas numéricas: quilômetro da rodovia, quantidade de pessoas, quantidade de veículos, latitude e longitude. Para resumir os valores, usamos `describe()`, que mostra medidas como média, quartis e mínimo e máximo. Depois, fizemos histogramas e boxplots para observar a distribuição.

“Também usamos o intervalo interquartil, ou IQR, para sinalizar valores muito distantes do centro da distribuição. Esse critério encontrou candidatos a outlier em algumas colunas, como pessoas, veículos e quilômetro. Mas ser um outlier não significa automaticamente que o dado esteja errado.

“Um exemplo é um registro com 82 veículos. O contexto descreve um incêndio em Padre Bernardo, em Goiás, com duas pessoas e sem mortos ou feridos. É um caso incomum que merece conferência na fonte, mas não temos evidência para apagá-lo automaticamente. Por isso, a proposta foi preservar os registros e investigar casos extremos com contexto.”

### 3. Análise temporal

“Na análise temporal, convertemos `data_inversa` para data e extraímos a hora inteira de `horario`. A base tem 72.529 acidentes, cobre de primeiro de janeiro a 31 de dezembro de 2025, e não encontramos datas ou horários inválidos na conversão.

“Contamos os acidentes por mês, dia da semana e hora. Dezembro teve a maior contagem mensal, com 6.788 acidentes; fevereiro teve a menor, com 5.287. Sábado teve a maior contagem por dia da semana, com 11.554; terça-feira teve a menor, com 9.062. Às 18 horas houve mais registros, 5.398, e às 2 horas houve menos, 1.160.

“É importante separar contagem de taxa. A contagem diz quantos acidentes foram registrados naquele período. A taxa de fatalidade divide os acidentes fatais pelo total de acidentes do período. Um horário pode ter muitos acidentes registrados sem ter a maior taxa de fatalidade.”

### 4. Consistência e padrões por desfecho

“Conferimos o dia da semana informado pela PRF comparando com o dia calculado a partir da data. Nos 72.529 registros comparáveis, não encontramos divergências.

“Também cruzamos a fase do dia com a hora. A documentação da PRF não define limites fixos de horário para cada fase, então não classificamos automaticamente combinações como erro. Encontramos 103 registros marcados como ‘pleno dia’ entre meia-noite e 3h59; eles são um sinal para revisão, não uma prova de erro.

“Nos gráficos que comparam períodos com o desfecho, a taxa geral de fatalidade na base é 7,18%. Na análise completa, as taxas foram maiores às 3 horas, 13,70%, e menores às 7 horas, 3,80%. Domingo teve 8,87%, contra 6,36% na quarta-feira. Maio teve 8,27%, contra 6,49% em janeiro. São diferenças descritivas desta base; não demonstram causa e efeito.”

### 5. Fechamento

“A principal conclusão é que os gráficos ajudam a encontrar padrões e pontos para investigar, mas precisam ser lidos com cuidado. Preservamos valores extremos sem prova de erro, verificamos a consistência do dia da semana e deixamos possíveis recursos temporais — como fim de semana, feriados e codificação cíclica de hora e mês — para avaliação posterior. A análise não substitui validação do modelo nem uma decisão clínica.”

## Bloco opcional — página de resultados dos modelos (aprox. 2 minutos)

Use este trecho se a equipe combinar que você também vai apresentar a página de resultados da Issue #25. A proposta atual deixa essa página para outro integrante, então confirme antes de alterar a ordem das falas. A versão final foi integrada pela equipe na PR #60.

“Também contribuí para a página de resultados da interface, integrada na PR #60. Ela reúne a comparação dos modelos no conjunto de teste, as matrizes de confusão, as curvas de avaliação, a importância das variáveis e o estudo de Pernambuco. Os números vêm dos arquivos de resultados do projeto, para que a página apresente os resultados registrados em vez de valores digitados manualmente no código.

“A tabela compara o baseline e os quatro modelos no conjunto de teste. A Regressão Logística aparece no limiar escolhido, 0,08834; os demais aparecem no limiar padrão, 0,5. Por isso, medidas como sensibilidade e precisão devem ser lidas sabendo que os limiares diferem. A AUPRC e a AUROC avaliam a ordenação dos casos e não dependem de um único limiar.

“A Regressão Logística foi escolhida como modelo final pela regra registrada no projeto: entre os modelos próximos do melhor resultado, escolhe-se o mais simples. O limiar 0,08834 foi escolhido pelo F2 nas previsões fora de fold do treino. O conjunto de teste não foi usado para escolher esse limiar.

“No teste nacional, que tem 14.506 acidentes e 1.042 fatais, o modelo alcançou AUPRC de 0,3119. Com o limiar escolhido, identificou 64,78% dos casos fatais; a precisão foi 22,23%, e 20,94% dos acidentes foram sinalizados. Isso mostra que ainda há falsos positivos e falsos negativos. A página também mostra o recorte de Pernambuco, com 558 casos no teste, incluindo 59 fatais. Esses resultados ajudam a avaliar o modelo; não significam que ele esteja pronto para uso operacional.”

## Números para consulta rápida

| Assunto | Número | Como explicar |
|---|---:|---|
| Base PRF de 2025 | 72.529 acidentes | Total de registros analisados |
| Taxa fatal geral | 7,18% | Proporção de acidentes com ao menos uma morte registrada |
| Candidatos IQR em `km` | 691 acima de 913,5 km | Extremos estatísticos para investigar |
| Candidatos IQR em `pessoas` | 6.360 acima de 4,5 | Valores a partir de 5 pessoas, sem remoção automática |
| Candidatos IQR em `veiculos` | 5.219 acima de 3,5 | Valores a partir de 4 veículos, sem remoção automática |
| Candidatos IQR em longitude | 1.316 abaixo de −61,86 | Todos ainda dentro da caixa dos extremos geográficos do Brasil |
| Candidatos IQR em latitude | 0 | Não foram sinalizados valores por esse critério |
| Códigos distintos em `br` | 115 | Identificadores de rodovias; avaliar como categoria, não quantidade |
| Período da base | 01/01/2025 a 31/12/2025 | Primeira e última datas válidas |
| Divergência no dia da semana | 0 em 72.529 | Dia informado bate com o calculado a partir da data |
| Fase “pleno dia” de 0h a 3h59 | 103 registros | Casos para revisar, sem regra horária oficial para declarar erro |
| Maior taxa temporal citada | 13,70% às 03h | Taxa descritiva calculada na base completa |
| Limiar do modelo final | 0,08834 | Escolhido por F2 nas previsões fora de fold do treino |
| Teste nacional sinalizado | 20,94% | Proporção classificada como positiva no limiar escolhido |

## Cuidados durante a apresentação

- A última verificação encontrou falha ao abrir a página **Análise gráfica** pela navegação: `ModuleNotFoundError: No module named 'app.analise_dados'; 'app' is not a package`. Se ainda ocorrer na apresentação, use os gráficos salvos em `docs/figures/02d_distribuicao_por_alvo_*.png` e `docs/figures/02d_taxa_fatais_por_*.png`, ou mostre o notebook `notebooks/02d_graficos_numericas_temporais.ipynb`. A página **Resultados** abriu sem exceções na verificação.
- Os valores 13,70%, 3,80%, 8,87%, 6,36%, 8,27% e 6,49% vêm dos gráficos exploratórios da base completa. A página interativa da Issue #24 informa que seus gráficos são calculados com o treino; os valores podem diferir. Se estiver mostrando a página, leia os números exibidos nela.
- “Taxa de fatalidade” aqui significa a proporção de acidentes registrados com `mortos > 0`; não é risco por quilômetro percorrido ou por volume de tráfego.
- Outlier quer dizer valor extremo em relação à distribuição. Não quer dizer erro confirmado.
- AUPRC avalia como o modelo ordena os casos ao longo dos limiares; não confirma que cada probabilidade esteja calibrada.
- Diga “contribuí para” ou “nossa equipe fez” quando falar do projeto em grupo. A divisão de falas deste documento ainda é uma proposta.

## Perguntas prováveis

**O que significa IQR?**

É a distância entre o primeiro e o terceiro quartil. O critério usado sinaliza valores abaixo de `Q1 − 1,5 × IQR` ou acima de `Q3 + 1,5 × IQR`. Ele ajuda a encontrar valores extremos, mas não determina se são erros.

**Por que `br` deve ser tratada como categoria?**

O número identifica uma rodovia. A diferença entre BR-101 e BR-116 não representa uma quantidade; por isso, não faz sentido o modelo tratar o código como uma escala numérica comum.

**Por que não apagamos os 82 veículos?**

Porque o IQR e a aparência incomum não provam erro. O contexto aponta para um incêndio; o registro deve ser conferido na fonte original antes de qualquer remoção.

**Por que usamos taxas além das contagens?**

Contagens dependem do número de acidentes em cada período. A taxa permite comparar a proporção de fatais dentro de cada grupo, mas ainda não corrige pelo volume de tráfego.

**O modelo decide qual ambulância enviar?**

Não. O modelo estima padrões nos registros e serve como apoio à avaliação. A decisão cabe ao médico regulador.

**O que é F2?**

É uma medida que combina sensibilidade e precisão, dando mais peso à sensibilidade. Neste projeto, foi usada nas previsões de validação do treino para escolher o limiar, sem consultar o conjunto de teste.
