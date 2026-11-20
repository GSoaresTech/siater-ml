# ADR 0003: Critério geográfico do estudo de caso de Pernambuco

- **Status:** Proposto
- **Data:** 2026-11-15
- **Issue:** #7
- **Responsáveis:** @HeitorEmanuel

## Contexto

O projeto pretende estudar os acidentes em Pernambuco e apoiar a análise das centrais de regulação médica. Na base PRF de 2025, `uf == "PE"` seleciona 3.013 acidentes, dos quais 302 registram ao menos uma morte (10,02%); `regional == "SPRF-PE"` seleciona 3.108 acidentes, dos quais 308 são fatais (9,91%). Os conjuntos não são equivalentes: há 109 registros da Bahia na regional SPRF-PE e 14 de Pernambuco em outras regionais. Os números foram calculados no notebook `01e_recorte_pe.ipynb`, usando `mortos > 0` para definir fatalidade.

## Opções consideradas

1. **UF de Pernambuco (`uf == "PE"`):** delimita as ocorrências no estado, independentemente da regional da PRF; não identifica a central de saúde responsável por cada atendimento.
2. **Regional da PRF (`regional == "SPRF-PE"`):** representa a regional registrada pela PRF, mas inclui ocorrências da Bahia e exclui ocorrências pernambucanas de outras regionais; não representa necessariamente a área de uma central médica.

## Decisão

Propõe-se `uf == "PE"` como critério do estudo de caso estadual, pois corresponde ao território anunciado e inclui os acidentes pernambucanos registrados por qualquer regional da PRF. A escolha não afirma que todas as ocorrências foram reguladas por centrais pernambucanas.

## Consequências

O README e a avaliação do estudo de caso devem usar o mesmo recorte e os 3.013 registros da base de 2025. Os 109 registros da Bahia na SPRF-PE ficam fora do recorte; os 14 registros de PE em outras regionais permanecem. A base não identifica a central de regulação responsável por cada ocorrência, e pactuações podem atravessar fronteiras estaduais; qualquer conclusão operacional sobre centrais exige dados de cobertura e fluxos de atendimento. A [Secretaria Estadual de Saúde de Pernambuco](https://esppe.saude.pe.gov.br/pluginfile.php/139926/mod_folder/content/0/04%20-%20IV%20Regional%20de%20Sa%C3%BAde/Mapa%20da%20Sa%C3%BAde%20IV%20GERES%20Atualizado%2018.08.23.pdf?forcedownload=1) descreve, por exemplo, uma central do SAMU de Caruaru que regula municípios da II Macrorregião de Saúde, uma delimitação de saúde distinta da regional da PRF. A Issue #20 deve aplicar este critério; a definição de fatalidade segue o [ADR 0002](0002-target-variable.md), integrado pela Issue #3.
