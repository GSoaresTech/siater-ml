"""Caminhos e constantes compartilhados por notebooks, pipeline e interface."""

from pathlib import Path

from sklearn.metrics import fbeta_score, make_scorer
from sklearn.model_selection import StratifiedKFold

RAIZ_PROJETO = Path(__file__).resolve().parent.parent

PASTA_DADOS_BRUTOS = RAIZ_PROJETO / "data" / "raw"
PASTA_DADOS_PROCESSADOS = RAIZ_PROJETO / "data" / "processed"
PASTA_MODELOS = RAIZ_PROJETO / "models"
PASTA_RESULTADOS = PASTA_MODELOS / "results"
PASTA_FIGURAS = RAIZ_PROJETO / "docs" / "figures"

CAMINHO_DATATRAN = PASTA_DADOS_BRUTOS / "datatran2025.csv"

# Semente única para toda aleatoriedade (divisão, validação cruzada, modelos)
RANDOM_STATE = 42

# Validação cruzada de toda a modelagem (ADR 0008). Com 5 folds, cada fold de
# validação tem cerca de 834 fatais; 10 deixariam cerca de 417 e dobrariam o
# custo do Grid Search do KNN e do Random Forest.
NUMERO_FOLDS = 5
# Com random_state fixo, toda chamada gera os mesmos folds: os notebooks da
# #15 à #18 comparam modelos nas mesmas partições do treino.
CV = StratifiedKFold(n_splits=NUMERO_FOLDS, shuffle=True, random_state=RANDOM_STATE)

# Métrica que escolhe os hiperparâmetros no Grid Search: AUPRC, que não depende
# do limiar e parte de 0,0718 (a proporção de fatais) num modelo sem informação.
# O limiar de decisão é escolhido depois, na #19, pelo maior F2 (ADR 0008).
METRICA_OTIMIZACAO = "average_precision"

# Métricas que todos reportam em cross_validate, para as tabelas serem comparáveis.
# Sensibilidade, precisão, F1 e F2 usam o limiar 0,5: só relatam, não escolhem.
METRICAS_AVALIACAO = {
    "sensibilidade": "recall",
    "precisao": "precision",
    "f1": "f1",
    "f2": make_scorer(fbeta_score, beta=2),
    "auroc": "roc_auc",
    "auprc": "average_precision",
}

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
