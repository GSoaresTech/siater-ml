"""Caminhos e constantes compartilhados por notebooks, pipeline e interface."""

from pathlib import Path

RAIZ_PROJETO = Path(__file__).resolve().parent.parent

PASTA_DADOS_BRUTOS = RAIZ_PROJETO / "data" / "raw"
PASTA_DADOS_PROCESSADOS = RAIZ_PROJETO / "data" / "processed"
PASTA_MODELOS = RAIZ_PROJETO / "models"
PASTA_RESULTADOS = PASTA_MODELOS / "results"
PASTA_FIGURAS = RAIZ_PROJETO / "docs" / "figures"

CAMINHO_DATATRAN = PASTA_DADOS_BRUTOS / "datatran2025.csv"

# Semente única para toda aleatoriedade (divisão, validação cruzada, modelos)
RANDOM_STATE = 42

# Colunas que descrevem o desfecho do acidente. Nunca entram como preditoras,
# porque revelam o resultado (CONTRIBUTING, seção 7, e ADR 0004).
COLUNAS_DESFECHO = [
    "mortos",
    "feridos_leves",
    "feridos_graves",
    "feridos",
    "ilesos",
    "ignorados",
    "classificacao_acidente",
]

# Colunas aprovadas no filtro de vazamento e disponibilidade no chamado (ADR 0004).
# São a entrada da seleção estatística da #9, não a lista final do modelo.
CANDIDATAS_CATEGORICAS = [
    "uf",
    "br",
    "municipio",
    "tipo_acidente",
    "fase_dia",
    "sentido_via",
    "condicao_metereologica",
    "tipo_pista",
    "tracado_via",
    "uso_solo",
    "delegacia",
    "uop",
]
CANDIDATAS_NUMERICAS = ["km", "pessoas", "veiculos", "latitude", "longitude"]

# Colunas de origem das features temporais, criadas na #12; não entram no formato original
CANDIDATAS_TEMPORAIS = ["data_inversa", "dia_semana", "horario"]
