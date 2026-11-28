# ADR 0005: Valores raros de tracado_via e tratamento de ausentes

- **Status:** Aceita
- **Data:** 2026-11-28
- **Issue:** #12
- **Responsáveis:** @GSoaresTech

## Contexto

A análise da Issue #5 mostrou 605 combinações distintas em `tracado_via`, mas 12 valores individuais. A análise da Issue #6 confirmou que essa coluna deve ser transformada em indicadores binários em vez de continuar como texto composto. Este ADR atende ao item 8 da diretriz e registra a política de rarefação, valores nunca vistos e ausentes para as funções de `src/pipeline.py`.

A base real contém 72.529 linhas. O separador observado é `;`, sem espaços ao redor dos componentes. Não há nulos reais em `tracado_via`. A investigação encontrou exatamente 12 valores individuais. Os valores aparecem na seguinte quantidade de linhas (uma linha pode contar em mais de um valor):

| Valor individual | Linhas | Percentual das 72.529 linhas | Decisão |
|---|---:|---:|---|
| Reta | 53.014 | 73,09% | coluna própria |
| Curva | 13.140 | 18,12% | coluna própria |
| Declive | 7.912 | 10,91% | coluna própria |
| Aclive | 6.057 | 8,35% | coluna própria |
| Interseção de Vias | 5.323 | 7,34% | coluna própria |
| Em Obras | 1.732 | 2,39% | coluna própria |
| Rotatória | 1.929 | 2,66% | coluna própria |
| Retorno Regulamentado | 1.894 | 2,61% | coluna própria |
| Viaduto | 1.263 | 1,74% | coluna própria |
| Ponte | 820 | 1,13% | coluna própria |
| Desvio Temporário | 379 | 0,52% | `tracado_outros` |
| Túnel | 42 | 0,06% | `tracado_outros` |

A análise da #5 usa `raridade_percentual = 0.01` sobre categorias de uma série. Neste caso, a unidade foi o **valor individual** obtido por `split(";") + strip`, e o denominador foi o total de linhas da base, 72.529. O operador é estrito: `freq / n_linhas < 0.01`. Assim, `Desvio Temporário` (379 / 72.529 = 0,5226%) e `Túnel` (42 / 72.529 = 0,0579%) são raros.

Na base real, `tracado_outros` soma 420 linhas. Uma linha contém simultaneamente `Desvio Temporário` e `Túnel`, por isso a soma bruta é ajustada pela união: `379 + 42 - 1 = 420`.

## Opções Consideradas

1. **Manter as 12 colunas individuais.** Produz 12 indicadores próprios. É simples e interpretável, mas mantém categorias com frequência muito baixa e pode aumentar esparsidade e instabilidade em amostras menores.
2. **Agrupar raros em `tracado_outros`.** Produz 10 indicadores para os valores comuns mais 1 indicador `tracado_outros`, totalizando 11 colunas. Reduz esparsidade e estabiliza a representação sem aprender estatísticas no treino ou no teste. É menos detalhada para os dois raros, mas mantém o sinal binário agregado.
3. **Agrupar por regras semânticas adicionais.** Combinar obras ou infraestrutura em grupos maiores poderia melhorar a estabilidade, mas não foi definido pela análise #5 e introduziria uma taxonomia não exigida. A opção não é adotada.

## Decisão

Adota-se a opção 2. Os valores raros `Desvio Temporário` e `Túnel` serão agrupados em `tracado_outros`, por terem frequência menor que 1% na base real. A lista fixa usada pelo código foi decidida offline e não será recalculada a partir de dados novos.

As funções em `src/pipeline.py` usam o vocabulário fixo de 12 valores e produzem 11 colunas no total: 10 colunas para os valores comuns e `tracado_outros`.

A linha com `tracado_via` ausente terá todos os indicadores iguais a zero e emitirá `LOGGER.warning`, pois não há nulos reais na base atual. Valores nunca vistos terão `tracado_outros = 1` e emitirão `LOGGER.warning`. Valores raros conhecidos terão `tracado_outros = 1`.

Os formatos temporais foram definidos explicitamente como `horario` em `%H:%M:%S` e `data_inversa` em `%Y-%m-%d`. Não há nulos, formatos inválidos ou divergências entre `dia_semana` e `data_inversa` na base investigada.

## Consequências

- A representação final será compacta e terá o mesmo vocabulário e a mesma ordem em treino, teste e aplicação.
- A transformação não usa o alvo e não calcula estatísticas da base; não introduz vazamento por vocabulário ou rarefação aprendida.
- `tracado_outros` preserva raro conhecido e valor novo sem remover a informação da linha.
- Ausência real é representada por zeros em todas as colunas, pois não há evidência atual de que outro rótulo represente melhor o desconhecido.
- Os detalhes de `Desvio Temporário` e `Túnel` deixam de ser separados, com pequena perda de interpretabilidade em favor da estabilidade.
- Esta decisão afeta a Issue #12 e será usada no notebook `notebooks/03_preprocessamento.ipynb`.
