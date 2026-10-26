"""Leitura e preparação da base de acidentes da PRF."""

import pandas as pd

from src.config import CAMINHO_DATATRAN


def carregar_datatran(caminho=CAMINHO_DATATRAN):
    """Lê o datatran2025.csv no formato publicado pela PRF.

    O arquivo usa ``;`` como separador, codificação ISO-8859-1 e vírgula
    como separador decimal. Sem ``decimal=","``, as colunas ``km``,
    ``latitude`` e ``longitude`` são lidas como texto.
    """
    return pd.read_csv(caminho, sep=";", encoding="latin1", decimal=",")
