"""Escolha empírica do limiar de decisão pelo custo dos erros."""

import numpy as np
import pandas as pd
from sklearn.model_selection import cross_val_predict

from src.config import CV

# Estimativa sem fonte conferida (Issue #27).
CUSTO_FP_BRL = 1150.0
CUSTO_FN_BRL = 120000.0
CUSTO_FP_FAIXA_BRL = (650.0, 1150.0)
CUSTO_FN_OBITO_BRL = 660000.0
RAZOES_CUSTO_PADRAO = (10.0, 30.0, 100.0, 300.0, 1000.0)


def _validar_previsoes(y, probabilidades) -> tuple[np.ndarray, np.ndarray]:
    y_array = np.asarray(y)
    p_array = np.asarray(probabilidades, dtype=float)
    if y_array.ndim != 1 or p_array.ndim != 1:
        raise ValueError("y e probabilidades devem ser vetores unidimensionais.")
    if len(y_array) != len(p_array):
        raise ValueError("y e probabilidades devem ter o mesmo tamanho.")
    if set(np.unique(y_array)) != {0, 1}:
        raise ValueError("y deve conter as duas classes 0 e 1.")
    if not np.isfinite(p_array).all() or np.any((p_array < 0) | (p_array > 1)):
        raise ValueError("Probabilidades devem estar no intervalo [0, 1].")
    return y_array, p_array


def prever_probabilidades_fora_da_dobra(pipeline, x: pd.DataFrame, y) -> np.ndarray:
    """Obtém uma probabilidade por linha por previsão fora da dobra no treino."""
    if not isinstance(x, pd.DataFrame):
        raise TypeError("x deve ser um pandas.DataFrame.")
    return cross_val_predict(pipeline, x, y, cv=CV, method="predict_proba", n_jobs=-1)[:, 1]


def custo_total(y, probabilidades, limiar: float, custo_fp: float, custo_fn: float) -> float:
    """Calcula o custo empírico do limiar informado."""
    y_array, p_array = _validar_previsoes(y, probabilidades)
    if not 0 <= limiar <= 1:
        raise ValueError("limiar deve estar no intervalo [0, 1].")
    if custo_fp < 0 or custo_fn < 0:
        raise ValueError("Os custos não podem ser negativos.")
    pred = (p_array >= limiar).astype(int)
    fn = int(((y_array == 1) & (pred == 0)).sum())
    fp = int(((y_array == 0) & (pred == 1)).sum())
    return float(fn * custo_fn + fp * custo_fp)


def curva_custo_por_limiar(y, probabilidades, custo_fp: float, custo_fn: float) -> tuple[np.ndarray, np.ndarray]:
    """Devolve a grade derivada das probabilidades e seu custo empírico."""
    y_array, p_array = _validar_previsoes(y, probabilidades)
    limiares = np.unique(np.concatenate(([0.0], p_array, [1.0])))
    custos = np.array([custo_total(y_array, p_array, limiar, custo_fp, custo_fn) for limiar in limiares])
    return limiares, custos


def escolher_limiar(y, probabilidades, custo_fp: float = CUSTO_FP_BRL, custo_fn: float = CUSTO_FN_BRL) -> float:
    """Escolhe o menor custo; em empate, usa o maior limiar."""
    limiares, custos = curva_custo_por_limiar(y, probabilidades, custo_fp, custo_fn)
    custo_minimo = custos.min()
    empatados = limiares[custos == custo_minimo]
    return float(empatados.max())


def analise_sensibilidade(y, probabilidades) -> list[dict[str, float]]:
    """Avalia o limiar conservador em diferentes razões FN/FP."""
    y_array, p_array = _validar_previsoes(y, probabilidades)
    resultados = []
    for razao in RAZOES_CUSTO_PADRAO:
        custo_fn = CUSTO_FP_BRL * razao
        limiar = escolher_limiar(y_array, p_array, CUSTO_FP_BRL, custo_fn)
        pred = (p_array >= limiar).astype(int)
        positivos = int(pred.sum())
        tp = int(((y_array == 1) & (pred == 1)).sum())
        fn = int(((y_array == 1) & (pred == 0)).sum())
        fp = int(((y_array == 0) & (pred == 1)).sum())
        tn = int(((y_array == 0) & (pred == 0)).sum())
        sensibilidade = tp / (tp + fn) if (tp + fn) else 0.0
        especificidade = tn / (tn + fp) if (tn + fp) else 0.0
        precisao = tp / (tp + fp) if (tp + fp) else 0.0
        resultados.append({
            "razao": float(razao),
            "limiar": limiar,
            "fracao_sinalizada": positivos / len(y_array),
            "sensibilidade": sensibilidade,
            "especificidade": especificidade,
            "precisao": precisao,
            "custo": custo_total(y_array, p_array, limiar, CUSTO_FP_BRL, custo_fn),
        })
    return resultados
