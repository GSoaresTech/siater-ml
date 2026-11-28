# ADR 0005: Critério estatístico de seleção de variáveis

- **Status:** Proposto
- **Data:** 2026-11-25
- **Issue:** #9
- **Responsáveis:** @HeitorEmanuel

## Contexto

O item 6 da diretriz pede um critério metodológico para justificar a seleção de variáveis. O [ADR 0004](0004-column-leakage-and-availability.md) definiu 20 colunas de origem candidatas, após excluir vazamento e informações indisponíveis. O conjunto de teste fica reservado para a avaliação final.

## Opções Consideradas

1. **Usar apenas p-valor:** simples, mas diferenças triviais podem ser significativas em bases grandes.
2. **Combinar significância e tamanho de efeito:** torna explícitos o sinal estatístico e sua magnitude, mas limiares são escolhas metodológicas.
3. **Selecionar pelo ranking de informação mútua:** detecta dependências não lineares, mas pode favorecer variáveis com muitas categorias e não define sozinho um corte justificável.

## Decisão

Propõe-se a opção 2: divisão estratificada 80/20 com `RANDOM_STATE=42`; no treino, manter cada coluna com p < 0,05 e efeito ≥ 0,05. Para categóricas usam-se qui-quadrado e V de Cramér; para numéricas, Mann–Whitney e valor absoluto da correlação bisserial por postos. Informação mútua complementa a ordenação, sem alterar o corte. As três colunas temporais são avaliadas por representações provisórias no notebook; a transformação definitiva pertence à #12.

No treino há 58.023 registros (4.168 fatais e 53.855 não fatais). O notebook aplicou o critério definido antes dos testes e produziu:

- **Selecionadas:** `uf`, `br`, `municipio`, `tipo_acidente`, `fase_dia`, `tipo_pista`, `tracado_via`, `uso_solo`, `delegacia`, `uop`, `km`, `pessoas`, `veiculos` e `latitude`. Cada uma atingiu tanto o limite de significância quanto o de tamanho de efeito. A seleção de `municipio` é provisória: mais de 20% das frequências esperadas são inferiores a 5, enfraquecendo a aproximação do qui-quadrado.
- **Descartadas:** `sentido_via`, `condicao_metereologica`, `dia_semana`, `longitude`, `data_inversa` e `horario`. Cada uma deixou de atingir pelo menos um dos limites; o notebook apresenta os p-valores e tamanhos de efeito individuais.

Essas escolhas são propostas para revisão. A seleção de uma coluna de origem temporal não implica usar seu valor bruto no modelo, e a associação isolada não garante utilidade preditiva.

## Consequências

- O corte é exploratório, não corrige testes múltiplos e não mede redundância entre candidatas; p-valores e efeitos devem ser interpretados com cautela, especialmente com células esperadas pequenas e variáveis de alta cardinalidade.
- Seleção e pré-processamentos que aprendem com os dados precisam ser repetidos em cada fold de validação cruzada para evitar avaliações otimistas; o teste permanece reservado.
- **Issues afetadas:** #12 (variáveis temporais), #13 (pré-processamento), #14 (validação e ajuste) e #19/#20 (avaliação final).
