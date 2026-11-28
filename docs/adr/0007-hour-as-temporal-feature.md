# ADR 0007: `hora` como única *feature* temporal do modelo

- **Status:** Proposto
- **Data:** 2026-11-28
- **Issue:** #13
- **Responsáveis:** @GSoaresTech

## Contexto

Os itens 6 e 8 da diretriz pedem que a seleção de variáveis e as transformações sejam justificadas. O [ADR 0005](0005-statistical-feature-selection.md) descartou `horario`, `data_inversa` e `dia_semana`, avaliadas em representações provisórias: minutos desde a meia-noite, dias decorridos e dia da semana. O mesmo ADR deixou a transformação definitiva para a #12, que criou `hora` (0 a 23), `mes` (1 a 12) e `fim_de_semana` (0/1) em `criar_features_temporais()`. O teste de Mann–Whitney sobre minutos desde a meia-noite compara posições numa escala linear e não capta um risco que sobe à noite e cai de dia.

No mesmo treino da #9 (58.023 acidentes), o critério do ADR 0005 (p < 0,05 e V de Cramér ≥ 0,05, sem célula esperada menor que 5) foi reaplicado às colunas da #12 em `notebooks/03b_preprocessamento.ipynb`:

| Coluna | Categorias | Qui-quadrado | p-valor | V de Cramér | Atende |
|---|---:|---:|---:|---:|---|
| `hora` | 24 | 639,2 | 2,8 × 10⁻¹²⁰ | 0,1050 | sim |
| `mes` | 12 | 14,7 | 0,197 | 0,0159 | não |
| `fim_de_semana` | 2 | 65,0 | 7,6 × 10⁻¹⁶ | 0,0335 | não |

Pelo [ADR 0004](0004-column-leakage-and-availability.md), data e hora estão disponíveis no chamado.

## Opções Consideradas

1. **Nenhuma *feature* temporal.** Segue o ADR 0005 ao pé da letra, mas descarta `hora`, que atende ao critério quando representada como a #12 definiu.
2. **`hora` categórica.** São 24 colunas no *one-hot encoding*, cada uma com mais de 70 registros no treino. Não impõe forma à relação entre hora e risco.
3. **`hora` numérica (0 a 23).** É uma coluna só, mas impõe uma relação crescente ou decrescente, e 23h fica longe de 0h.
4. **`hora` com codificação cíclica (seno e cosseno).** São duas colunas e 23h fica perto de 0h, mas a relação passa a ter a forma de uma senoide.
5. **`hora`, `mes` e `fim_de_semana`.** Usa tudo o que a #12 criou, contrariando o critério da #9 para `mes` e `fim_de_semana`.

## Decisão

Opção 2: `hora` entra como categórica, e `mes` e `fim_de_semana` ficam fora do modelo. É o único resultado coerente com o critério do ADR 0005 aplicado à representação definitiva da #12. Este ADR complementa o 0005 sem editá-lo.

## Consequências

- `hora` acrescenta 24 colunas ao *one-hot encoding*. A redundância com `fase_dia`, apontada no ADR 0005, não foi medida; a regularização da Regressão Logística e as árvores lidam com ela, mas os coeficientes das duas devem ser lidos juntos.
- `criar_features_temporais()` valida `horario`, `data_inversa` e `dia_semana`. Por isso o modelo exportado exige as três colunas, embora só `hora` chegue ao modelo; `mes` e `fim_de_semana` são criadas e descartadas pelo `ColumnTransformer`.
- O corte segue exploratório e univariado, com as mesmas ressalvas do ADR 0005.
- **Issues afetadas:** #15 a #18 (modelagem), #19 (exportação) e #25 (campos do simulador, que deve enviar data e hora do chamado).
