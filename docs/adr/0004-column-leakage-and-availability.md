# ADR 0004: Colunas excluídas por vazamento e por indisponibilidade no chamado

- **Status:** Proposto
- **Data:** 2026-11-23
- **Issue:** #8
- **Responsáveis:** @GSoaresTech

## Contexto

O item 6 da diretriz pede que a seleção de variáveis siga um critério metodológico e que a equipe justifique o que entra e o que sai. Antes da seleção estatística da #9, cada uma das 30 colunas de `datatran2025.csv` (72.529 registros) passa por dois filtros:

1. **Vazamento de dados (*data leakage*):** a coluna descreve o desfecho do acidente ou é derivada dele? O alvo é `mortos > 0` ([ADR 0002](0002-target-variable.md)).
2. **Disponibilidade no chamado:** a informação existe quando a central de regulação atende a ligação, antes de a PRF apurar o acidente? As respostas possíveis são sim, estimável (quem liga informa, mas com erro em relação ao valor apurado) e não.

A base é o registro final que a PRF faz da ocorrência no sistema BAT, com envolvidos, local, veículos e dinâmica do acidente, segundo a [página de dados abertos](https://www.gov.br/prf/pt-br/acesso-a-informacao/dados-abertos/dicionario-acidentes) e o dicionário de variáveis da PRF. Os números abaixo foram calculados em `notebooks/02a_vazamento_disponibilidade.ipynb`, sem cruzar nenhuma coluna com o alvo:

- `feridos` é igual a `feridos_leves + feridos_graves` nos 72.529 registros. `pessoas` é igual à soma de `mortos`, `feridos_leves`, `feridos_graves`, `ilesos` e `ignorados` em 68.706 registros (94,73%) e menor nos 3.823 restantes: as contagens por estado físico dividem os envolvidos, e `mortos` pode ser deduzida por subtração.
- `causa_acidente` tem 69 categorias. As duas mais frequentes, `Ausência de reação do condutor` e `Reação tardia ou ineficiente do condutor`, somam 22.268 registros (30,70%) e são julgamentos sobre o condutor. Outras dependem de apuração, como `Ingestão de álcool pelo condutor` (3.685), `Condutor Dormindo` (2.116) e `Suicídio (presumido)` (190).
- A sigla da `regional` é a própria `uf` em 71.348 dos 72.527 registros com regional (98,37%). Cada UOP pertence a uma única delegacia, e cada delegacia a uma única regional.
- 80,92% dos acidentes têm até 2 veículos, e 82,43% têm até 3 pessoas.

## Opções Consideradas

**`causa_acidente`** (a Issue tem a label `duvida-metodologica`):

1. **Manter.** O modelo ganha um sinal provavelmente forte, mas passa a depender de uma informação que a central não tem. As métricas do teste, calculadas com a causa apurada, deixam de representar o uso.
2. **Remover.** O modelo fica fiel ao momento do chamado, com desempenho provavelmente menor.
3. **Remover do modelo final e usar só numa análise de sensibilidade.** Um treino à parte mede quanto a informação indisponível acrescentaria, sem levá-la para a interface. Custa um treino a mais e exige separar bem os números das duas versões.

**Colunas estimáveis** (`pessoas`, `veiculos`, `tipo_acidente`, `km`, `latitude`, `longitude`, `sentido_via`, `tracado_via`, `delegacia`, `uop`):

1. **Manter como candidatas** e registrar a defasagem entre treino e uso: o modelo aprende com o valor da PRF e recebe a estimativa de quem liga.
2. **Remover.** Elimina a defasagem, mas o modelo perde a descrição mínima do chamado: o que aconteceu, onde, quantos veículos e quantas pessoas.

**Hierarquia administrativa da PRF** (`regional`, `delegacia`, `uop`):

1. **Manter as três** e deixar tudo para o teste de redundância da #9.
2. **Remover `regional` e manter `delegacia` e `uop`** como candidatas estimáveis.
3. **Remover as três** e representar a localização só por `uf`, `municipio`, `br`, `km`, `latitude` e `longitude`.

## Decisão

Saem 10 colunas, e 20 seguem para a seleção estatística da #9. A justificativa de cada coluna está na tabela completa do notebook.

| Colunas | Tipo | Vaza o desfecho | Disponível no chamado | Decisão |
|---|---|---|---|---|
| `mortos`, `feridos_leves`, `feridos_graves`, `feridos`, `ilesos`, `ignorados`, `classificacao_acidente` | desfecho | sim | não | sai |
| `id` | identificador | não | não | sai |
| `causa_acidente` | categórica | não | não | sai |
| `regional` | categórica | não | estimável | sai |
| `uf`, `br`, `municipio`, `fase_dia`, `condicao_metereologica`, `tipo_pista`, `uso_solo` | categórica | não | sim | entra |
| `tipo_acidente`, `sentido_via`, `tracado_via`, `delegacia`, `uop` | categórica | não | estimável | entra |
| `km`, `pessoas`, `veiculos`, `latitude`, `longitude` | numérica | não | estimável | entra |
| `data_inversa`, `horario` | data/hora em texto | não | sim | vira *feature* derivada |
| `dia_semana` | categórica | não | sim | vira *feature* derivada |

`causa_acidente` sai pela opção 2, por decisão da equipe. O README descreve um sistema que calcula a probabilidade "a partir dos dados iniciais do chamado", e a causa principal só existe depois da apuração da PRF. As colunas estimáveis seguem como candidatas, com a defasagem registrada como limitação. Na hierarquia vale a opção 2: `regional` sai, porque no chamado só repetiria a `uf` que a central já tem, e `delegacia` e `uop` seguem para o teste de redundância da #9.

## Consequências

- A #9 recebe 12 categóricas, 5 numéricas e 3 colunas de origem das *features* temporais, expostas em `src/config.py` como `CANDIDATAS_CATEGORICAS`, `CANDIDATAS_NUMERICAS` e `CANDIDATAS_TEMPORAIS`. `COLUNAS_DESFECHO` fica no mesmo arquivo. O notebook 02a confere por asserção que essas listas coincidem com a tabela.
- **Limitação a documentar:** 10 das 20 candidatas são estimáveis. O modelo aprende com o valor apurado pela PRF e, no uso, recebe a estimativa de quem liga, uma defasagem entre treino e uso (ver [glossário](../GLOSSARY.md)). Por isso, as métricas do teste tendem a ser otimistas em relação ao uso real. A documentação (#26) e o simulador da #25 devem dizer isso.
- Sem `causa_acidente`, o desempenho provavelmente fica menor. Em troca, a resposta à pergunta "o modelo usa informação que só existe depois do acidente?" é não. Uma análise de sensibilidade com a causa, em treino à parte, fica como sugestão para a modelagem (#15 a #17), sem compromisso.
- Se `delegacia` ou `uop` passarem pela #9, a #13 trata os ausentes (22 e 38) e a interface precisa de uma tabela de correspondência entre a localização e a unidade da PRF.
- **Issues afetadas:**
  - #9: seleção estatística, incluindo as redundâncias entre `delegacia`, `uop`, `municipio` e `br` e entre `fase_dia` e a hora.
  - #10 e #11: um gráfico por candidata.
  - #12: *features* temporais e `tracado_via`.
  - #13: pré-processamento das candidatas.
  - #25: campos do simulador.
  - #26: limitações na documentação.
