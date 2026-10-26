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
