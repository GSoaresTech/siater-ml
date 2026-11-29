"""Escolha do limiar de decisão nas previsões fora do *fold* do treino.

O critério do projeto é o maior F2 (ADR 0008): prioriza a sensibilidade sem
ignorar a precisão e depende só da ordem das probabilidades, não de uma razão
de custos exata nem de probabilidades calibradas. As funções de custo ficam
como análise de sensibilidade: mostram qual limiar cada razão entre o custo do
falso negativo e o do falso positivo escolheria, mas não decidem.
"""

import numpy as np
import pandas as pd
from sklearn.metrics import precision_recall_curve
from sklearn.model_selection import cross_val_predict

from src.config import CV

# Peso da sensibilidade no F-beta que escolhe o limiar (ADR 0008).
BETA_LIMIAR = 2

# Estimativas do README sem fonte conferida (Issue #27). Entram só na análise
# de sensibilidade, nunca na escolha do limiar.
CUSTO_FP_BRL = 1150.0
CUSTO_FN_BRL = 120000.0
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
    """Obtém uma probabilidade por linha do treino com ``cross_val_predict``.

    Cada acidente recebe a probabilidade de um modelo ajustado nos outros
    *folds* do ``CV``, que não o viu. É a única base legítima para escolher o
    limiar: o teste fica reservado para a avaliação (CONTRIBUTING, regra 2).
    """
    if not isinstance(x, pd.DataFrame):
        raise TypeError("x deve ser um pandas.DataFrame.")
    return cross_val_predict(pipeline, x, y, cv=CV, method="predict_proba", n_jobs=-1)[:, 1]


def calcular_f2_por_limiar(y, probabilidades) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Calcula F2, sensibilidade e precisão em cada limiar candidato.

    Os candidatos são as próprias probabilidades, que é onde a classe prevista
    de algum acidente muda. Classificar como fatal quem tem probabilidade
    maior ou igual ao limiar é a mesma regra de ``prever_com_limiar``.

    Returns:
        Limiares em ordem crescente e, para cada um, F2, sensibilidade e precisão.
    """
    y_array, p_array = _validar_previsoes(y, probabilidades)
    precisao, sensibilidade, limiares = precision_recall_curve(y_array, p_array)
    # O último ponto da curva (precisão 1, sensibilidade 0) não tem limiar.
    precisao, sensibilidade = precisao[:-1], sensibilidade[:-1]
    peso = BETA_LIMIAR ** 2
    denominador = peso * precisao + sensibilidade
    f2 = np.divide(
        (1 + peso) * precisao * sensibilidade,
        denominador,
        out=np.zeros_like(denominador),
        where=denominador > 0,
    )
    return limiares, f2, sensibilidade, precisao


def escolher_limiar_f2(y, probabilidades) -> float:
    """Escolhe o limiar de maior F2; em empate, o maior limiar.

    Entre limiares com o mesmo F2, o maior gera menos envios desnecessários
    de ambulância avançada.
    """
    limiares, f2, _, _ = calcular_f2_por_limiar(y, probabilidades)
    # Tolerância para empates que o arredondamento separaria por 1e-16.
    empatados = np.isclose(f2, f2.max(), rtol=0, atol=1e-12)
    return float(limiares[empatados].max())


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
    """Devolve a grade derivada das probabilidades e seu custo empírico.

    Conta os erros de todos os limiares de uma vez, por busca nas
    probabilidades ordenadas de cada classe: com os cerca de 58 mil limiares
    do treino, chamar ``custo_total`` em cada um levaria minutos.
    """
    y_array, p_array = _validar_previsoes(y, probabilidades)
    if custo_fp < 0 or custo_fn < 0:
        raise ValueError("Os custos não podem ser negativos.")
    limiares = np.unique(np.concatenate(([0.0], p_array, [1.0])))
    negativos = np.sort(p_array[y_array == 0])
    positivos = np.sort(p_array[y_array == 1])
    # Falso positivo: não fatal com probabilidade >= limiar.
    falsos_positivos = len(negativos) - np.searchsorted(negativos, limiares, side="left")
    # Falso negativo: fatal com probabilidade < limiar.
    falsos_negativos = np.searchsorted(positivos, limiares, side="left")
    custos = falsos_negativos * float(custo_fn) + falsos_positivos * float(custo_fp)
    return limiares, custos


def escolher_limiar_custo(y, probabilidades, custo_fp: float = CUSTO_FP_BRL, custo_fn: float = CUSTO_FN_BRL) -> float:
    """Escolhe o limiar de menor custo empírico; em empate, o maior limiar.

    Não é o critério do projeto: depende de uma razão de custos que a #27
    ainda vai conferir. Serve à análise de sensibilidade.
    """
    limiares, custos = curva_custo_por_limiar(y, probabilidades, custo_fp, custo_fn)
    custo_minimo = custos.min()
    empatados = limiares[custos == custo_minimo]
    return float(empatados.max())


def analise_sensibilidade(y, probabilidades) -> list[dict[str, float]]:
    """Mostra o limiar de menor custo em diferentes razões FN/FP.

    Permite ler o limiar do F2 em termos de custo: qual razão entre os dois
    erros levaria a um limiar parecido.
    """
    y_array, p_array = _validar_previsoes(y, probabilidades)
    resultados = []
    for razao in RAZOES_CUSTO_PADRAO:
        custo_fn = CUSTO_FP_BRL * razao
        limiar = escolher_limiar_custo(y_array, p_array, CUSTO_FP_BRL, custo_fn)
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
