"""Leitura e preparação da base de acidentes da PRF."""

import pandas as pd

from src.config import CAMINHO_DATATRAN, RANDOM_STATE


def carregar_datatran(caminho=CAMINHO_DATATRAN):
    """Lê o datatran2025.csv no formato publicado pela PRF.

    O arquivo usa ``;`` como separador, codificação ISO-8859-1 e vírgula
    como separador decimal. Sem ``decimal=","``, as colunas ``km``,
    ``latitude`` e ``longitude`` são lidas como texto.
    """
    return pd.read_csv(caminho, sep=";", encoding="latin1", decimal=",")


def criar_alvo(df):
    """Retorna uma cópia com alvo fatal derivado da quantidade de mortos.

    Valores ausentes ou negativos não permitem definir o desfecho com segurança.
    """
    mortos = pd.to_numeric(df["mortos"], errors="raise")
    if mortos.isna().any() or (mortos < 0).any():
        raise ValueError("A coluna mortos não pode conter valores nulos ou negativos.")
    resultado = df.copy()
    resultado["alvo_fatal"] = (mortos > 0).astype(int)
    return resultado


def dividir_treino_teste(df):
    """Divide os registros em 80% de treino e 20% de teste, estratificando o alvo.

    Recebe o DataFrame com ``alvo_fatal`` e devolve dois DataFrames completos.
    O conjunto de teste deve permanecer reservado para a avaliação final.
    """
    from sklearn.model_selection import train_test_split

    return train_test_split(
        df, test_size=0.2, random_state=RANDOM_STATE, stratify=df["alvo_fatal"]
    )
