"""Avaliação final dos modelos e normalização dos resultados do Grid Search."""

from pathlib import Path
import json
from typing import Any

import numpy as np
import pandas as pd
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, average_precision_score, confusion_matrix
from sklearn.metrics import f1_score, precision_score, recall_score, roc_auc_score
from sklearn.neighbors import KNeighborsClassifier
from sklearn.tree import DecisionTreeClassifier

from src.config import COLUNAS_DESFECHO, METRICA_OTIMIZACAO, NUMERO_FOLDS, PASTA_RESULTADOS, RANDOM_STATE
from src.pipeline import criar_pipeline


MODELOS_ESPERADOS = (
    "baseline",
    "regressao_logistica",
    "arvore_decisao",
    "knn",
    "random_forest",
)
ORDEM_COMPLEXIDADE = ("regressao_logistica", "arvore_decisao", "random_forest", "knn")


def separar_x_y(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.Series]:
    """Separa X e y removendo o alvo e todas as colunas de desfecho.

    Args:
        df: DataFrame completo contendo alvo_fatal e colunas de desfecho.

    Returns:
        Tupla com preditores brutos e alvo binário.

    Raises:
        TypeError: Se df não for um DataFrame.
        KeyError: Se alvo_fatal ou alguma coluna de desfecho estiver ausente.
    """
    if not isinstance(df, pd.DataFrame):
        raise TypeError("df deve ser um pandas.DataFrame.")
    faltantes = ["alvo_fatal", *COLUNAS_DESFECHO]
    faltantes = [coluna for coluna in faltantes if coluna not in df.columns]
    if faltantes:
        raise KeyError("Colunas obrigatórias ausentes: " + ", ".join(faltantes))
    x = df.drop(columns=["alvo_fatal", *COLUNAS_DESFECHO])
    y = df["alvo_fatal"]
    if set(y.unique()) != {0, 1}:
        raise ValueError("alvo_fatal deve conter exatamente as classes 0 e 1.")
    return x, y


def _normalizar_parametros(parametros: dict[str, Any], esquema: str) -> dict[str, Any]:
    normalizados: dict[str, Any] = {}
    for chave, valor in parametros.items():
        if chave in ("modelo__max_depth", "max_depth", "modelo__class_weight", "class_weight"):
            valor = None if valor is None else valor
        nome = chave if chave.startswith("modelo__") else "modelo__" + chave
        normalizados[nome] = valor
    return normalizados


def carregar_resultado_modelo(caminho: str | Path) -> dict[str, Any]:
    """Lê um JSON de modelo e o transforma em um formato normalizado."""
    caminho = Path(caminho)
    if not caminho.is_file():
        raise FileNotFoundError(f"Arquivo de resultado ausente: {caminho}")
    with caminho.open("r", encoding="utf-8") as arquivo:
        dados = json.load(arquivo)
    if "melhores_parametros" in dados and "metricas_cv" in dados:
        esquema = "comum"
        metricas = dados["metricas_cv"]
        media = metricas.get("auprc", {}).get("media")
        desvio = metricas.get("auprc", {}).get("desvio")
        n_dobras = dados["n_folds"]
    elif all(chave in dados for chave in ("melhores_parametros", "melhor_auprc_cv", "desvio_padrao_auprc_cv", "folds")):
        esquema = "random_forest"
        media = dados["melhor_auprc_cv"]
        desvio = dados["desvio_padrao_auprc_cv"]
        n_dobras = dados["folds"]
    else:
        raise ValueError("Esquema de JSON desconhecido: " + str(sorted(dados.keys())))
    if dados.get("metrica_otimizacao") is None:
        raise ValueError("metrica_otimizacao ausente no JSON.")
    parametros = _normalizar_parametros(dados["melhores_parametros"], esquema)
    return {
        "nome": dados["modelo"],
        "metrica_otimizacao": dados["metrica_otimizacao"],
        "n_dobras": n_dobras,
        "melhores_parametros": parametros,
        "metrica_cv_media": media,
        "metrica_cv_desvio": desvio,
        "tempo_grid_search_segundos": dados.get("tempo_grid_search_segundos"),
        "esquema_origem": esquema,
    }


def carregar_resultados_modelos(pasta: str | Path = PASTA_RESULTADOS) -> list[dict[str, Any]]:
    """Carrega e valida os cinco resultados existentes."""
    pasta = Path(pasta)
    resultados = []
    for nome in MODELOS_ESPERADOS:
        caminho = pasta / f"{nome}.json"
        if not caminho.is_file():
            raise FileNotFoundError(f"Resultado obrigatório ausente: {caminho}")
        resultados.append(carregar_resultado_modelo(caminho))
    metricas = {item["metrica_otimizacao"] for item in resultados}
    dobras = {item["n_dobras"] for item in resultados}
    if len(metricas) != 1 or next(iter(metricas)) != METRICA_OTIMIZACAO:
        raise ValueError("Os JSONs têm métrica de otimização diferente da configuração.")
    if len(dobras) != 1 or next(iter(dobras)) != NUMERO_FOLDS:
        raise ValueError("Os JSONs têm número de dobras diferente da configuração.")
    return resultados


def escolher_modelo_final(resultados: list[dict[str, Any]]) -> dict[str, Any]:
    """Escolhe o melhor candidato elegível usando exclusivamente métricas de CV."""
    candidatos = [item for item in resultados if item["nome"] != "baseline"]
    if not candidatos:
        raise ValueError("Não há modelos elegíveis além do baseline.")
    melhor_media = max(float(item["metrica_cv_media"]) for item in candidatos)
    melhor = next(item for item in candidatos if float(item["metrica_cv_media"]) == melhor_media)
    dentro = [item for item in candidatos if float(item["metrica_cv_media"]) >= melhor_media - float(melhor["metrica_cv_desvio"])]
    complexo = {nome: pos for pos, nome in enumerate(ORDEM_COMPLEXIDADE)}
    dentro.sort(key=lambda item: (complexo.get(item["nome"], len(complexo)), -float(item["metrica_cv_media"]), item["nome"]))
    return dentro[0]


def montar_estimador_base(nome: str):
    """Monta o estimador fixo usado no notebook de origem."""
    if nome == "baseline":
        return DummyClassifier(strategy="most_frequent")
    if nome == "regressao_logistica":
        return LogisticRegression(max_iter=1000, solver="lbfgs", random_state=RANDOM_STATE)
    if nome == "arvore_decisao":
        return DecisionTreeClassifier(random_state=RANDOM_STATE)
    if nome == "knn":
        return KNeighborsClassifier()
    if nome == "random_forest":
        return RandomForestClassifier(random_state=RANDOM_STATE)
    raise ValueError(f"Modelo desconhecido: {nome}")


def reajustar_modelo(nome: str, melhores_parametros: dict[str, Any], x_treino: pd.DataFrame, y_treino: pd.Series):
    """Cria o Pipeline completo e o ajusta uma vez no treino completo."""
    pipeline = criar_pipeline(montar_estimador_base(nome))
    try:
        pipeline.set_params(**melhores_parametros)
    except ValueError as erro:
        raise ValueError("Parâmetro inexistente no Pipeline: " + str(erro)) from erro
    pipeline.fit(x_treino, y_treino)
    return pipeline


def calcular_metricas(y_verdadeiro, probabilidades, limiar: float) -> dict[str, Any]:
    """Calcula métricas no limiar informado e retorna uma matriz conhecida."""
    y = np.asarray(y_verdadeiro)
    p = np.asarray(probabilidades, dtype=float)
    if y.ndim != 1 or p.ndim != 1:
        raise ValueError("y_verdadeiro e probabilidades devem ser vetores unidimensionais.")
    if len(y) != len(p):
        raise ValueError("y_verdadeiro e probabilidades devem ter o mesmo tamanho.")
    if len(y) == 0:
        raise ValueError("As entradas não podem estar vazias.")
    if not np.isfinite(p).all() or np.any((p < 0) | (p > 1)):
        raise ValueError("Probabilidades devem estar no intervalo [0, 1].")
    if not 0 <= limiar <= 1:
        raise ValueError("limiar deve estar no intervalo [0, 1].")
    if set(np.unique(y)) != {0, 1}:
        raise ValueError("y_verdadeiro deve conter as duas classes 0 e 1.")
    classes = np.array([0, 1])
    y_pred = (p >= limiar).astype(int)
    tn, fp, fn, tp = confusion_matrix(y, y_pred, labels=classes).ravel()
    sensibilidade = recall_score(y, y_pred, pos_label=1, zero_division=0)
    especificidade = tn / (tn + fp) if (tn + fp) else 0.0
    return {
        "auroc": float(roc_auc_score(y, p)),
        "auprc": float(average_precision_score(y, p)),
        "f1": float(f1_score(y, y_pred, pos_label=1, zero_division=0)),
        "sensibilidade": float(sensibilidade),
        "especificidade": float(especificidade),
        "precisao": float(precision_score(y, y_pred, pos_label=1, zero_division=0)),
        "acuracia": float(accuracy_score(y, y_pred)),
        "matriz": (int(tn), int(fp), int(fn), int(tp)),
    }
