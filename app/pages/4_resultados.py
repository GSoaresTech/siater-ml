"""Página de resultados dos modelos para a navegação do Streamlit (#25)."""

import json
import sys
from pathlib import Path

import pandas as pd
import streamlit as st

RAIZ_PROJETO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ_PROJETO))

from src.config import PASTA_FIGURAS, PASTA_RESULTADOS


ROTULOS_MODELOS = {
    "baseline": "Baseline",
    "regressao_logistica": "Regressão Logística",
    "arvore_decisao": "Árvore de Decisão",
    "knn": "KNN",
    "random_forest": "Random Forest",
}
ROTULOS_METRICAS = {
    "prevalencia": "Prevalência",
    "auroc": "AUROC",
    "auprc": "AUPRC",
    "f1": "F1",
    "sensibilidade": "Sensibilidade",
    "especificidade": "Especificidade",
    "precisao": "Precisão",
    "acuracia": "Acurácia",
}


@st.cache_data(show_spinner=False)
def carregar_json(caminho: str) -> dict:
    """Carrega um JSON versionado do projeto e mantém o resultado em cache."""
    with Path(caminho).open("r", encoding="utf-8") as arquivo:
        return json.load(arquivo)


def formatar_metricas(metricas: dict, colunas: list[str]) -> pd.DataFrame:
    """Prepara uma tabela com valores percentuais lidos do JSON."""
    linhas = []
    for nome, valores in metricas.items():
        linha = {"Recorte": nome}
        for metrica in colunas:
            valor = valores.get(metrica)
            linha[ROTULOS_METRICAS.get(metrica, metrica)] = (
                None if valor is None else float(valor) * 100
            )
        linhas.append(linha)
    return pd.DataFrame(linhas)


def exibir_figura(caminho: Path, legenda: str) -> None:
    """Mostra uma figura existente ou informa ao visitante que falta gerá-la."""
    if caminho.is_file():
        st.image(str(caminho), caption=legenda, use_container_width=True)
    else:
        st.info(f"Figura ainda não disponível: {caminho.name}")


def exibir_comparacao_modelos(avaliacao: dict) -> None:
    st.subheader("Comparação dos modelos")
    teste = avaliacao["teste"]
    st.caption(
        f"Conjunto de teste: {teste['n_linhas']:,} acidentes; "
        f"{teste['n_positivos']:,} fatais ({teste['taxa_fatais']:.2%}). "
        "As métricas abaixo usam limiar 0,5 para permitir a comparação."
    )

    linhas = []
    for nome, resultado in avaliacao["modelos"].items():
        linha = {"Modelo": ROTULOS_MODELOS.get(nome, nome)}
        linha.update(
            {
                ROTULOS_METRICAS.get(metrica, metrica): (
                    float(valor) * 100 if valor is not None else None
                )
                for metrica, valor in resultado["metricas"].items()
            }
        )
        linhas.append(linha)

    tabela = pd.DataFrame(linhas)
    colunas = [
        "Modelo",
        *[rotulo for rotulo in ROTULOS_METRICAS.values() if rotulo in tabela.columns],
    ]
    st.dataframe(
        tabela[colunas].style.format(
            {coluna: "{:.2f}%" for coluna in colunas if coluna != "Modelo"},
            na_rep="—",
        ),
        hide_index=True,
        use_container_width=True,
    )

    modelo_final = avaliacao["modelo_final"]
    st.info(
        f"Modelo final selecionado: **{ROTULOS_MODELOS.get(modelo_final['nome'], modelo_final['nome'])}**. "
        f"Limiar escolhido no treino: **{modelo_final['limiar']:.4f}**. "
        "O limiar foi escolhido sem usar o conjunto de teste."
    )


def exibir_matriz_modelo(avaliacao: dict) -> None:
    st.subheader("Matriz de confusão")
    nomes = list(avaliacao["modelos"])
    nome = st.selectbox(
        "Selecione um modelo",
        nomes,
        format_func=lambda item: ROTULOS_MODELOS.get(item, item),
    )
    exibir_figura(
        PASTA_FIGURAS / f"05a_matriz_confusao_{nome}.png",
        f"{ROTULOS_MODELOS.get(nome, nome)} — limiar 0,5",
    )

    modelo_final = avaliacao["modelo_final"]
    if nome == modelo_final["nome"]:
        st.markdown("**Modelo final no limiar escolhido**")
        exibir_figura(
            PASTA_FIGURAS / f"05a_matriz_confusao_{nome}_limiar_escolhido.png",
            f"{ROTULOS_MODELOS.get(nome, nome)} — limiar {modelo_final['limiar']:.4f}",
        )


def exibir_curvas_e_importancia() -> None:
    st.subheader("Curvas de avaliação")
    coluna_roc, coluna_pr = st.columns(2)
    with coluna_roc:
        exibir_figura(PASTA_FIGURAS / "05a_curvas_roc.png", "Curvas ROC no teste")
    with coluna_pr:
        exibir_figura(
            PASTA_FIGURAS / "05a_curvas_precisao_recall.png",
            "Curvas precisão-recall no teste",
        )

    st.subheader("Importância das variáveis")
    st.caption("Importâncias do Random Forest, conforme a Issue #17.")
    exibir_figura(
        PASTA_FIGURAS / "04c_random_forest_importancias.png",
        "Importância das variáveis no Random Forest",
    )


def exibir_estudo_pernambuco(estudo: dict) -> None:
    st.header("Estudo de caso: Pernambuco")
    criterio = estudo["recorte"]["criterio"]
    st.caption(
        f"Recorte: `{criterio}`. As métricas são calculadas no subconjunto de teste; "
        "os acidentes de PE que ficaram no treino não entram nesta avaliação."
    )

    amostras = pd.DataFrame.from_dict(estudo["amostras"], orient="index")
    amostras.index.name = "Amostra"
    st.dataframe(amostras, use_container_width=True)

    metricas = {
        "Pernambuco (teste)": estudo["metricas"]["pernambuco"],
        "Teste nacional": estudo["metricas"]["nacional"],
        "Teste sem PE": estudo["metricas"]["teste_sem_pe"],
    }
    tabela = formatar_metricas(
        metricas,
        ["prevalencia", "auroc", "auprc", "sensibilidade", "especificidade", "precisao", "acuracia"],
    )
    st.dataframe(
        tabela.style.format(
            {coluna: "{:.2f}%" for coluna in tabela.columns if coluna != "Recorte"},
            na_rep="—",
        ),
        hide_index=True,
        use_container_width=True,
    )
    st.caption(
        f"Modelo: {ROTULOS_MODELOS.get(estudo['modelo']['nome'], estudo['modelo']['nome'])}; "
        f"limiar: {estudo['modelo']['limiar']:.4f}. "
        "O recorte estadual não identifica, por si só, a central que atende cada ocorrência."
    )
    exibir_figura(
        RAIZ_PROJETO / estudo["figura"],
        "Matriz de confusão do estudo de Pernambuco",
    )


def main() -> None:
    st.title("Resultados dos modelos")
    st.write(
        "Compare o desempenho no conjunto de teste, consulte matrizes de confusão "
        "e veja os resultados do estudo de caso em Pernambuco."
    )

    caminho_avaliacao = PASTA_RESULTADOS / "avaliacao_final.json"
    caminho_pe = PASTA_RESULTADOS / "estudo_caso_pe.json"
    if not caminho_avaliacao.is_file():
        st.warning(
            "A avaliação nacional consolidada ainda não está disponível. "
            "Execute a etapa final da Issue #19 para gerar "
            "`models/results/avaliacao_final.json`."
        )
        avaliacao = None
    else:
        avaliacao = carregar_json(str(caminho_avaliacao))

    if avaliacao is not None:
        exibir_comparacao_modelos(avaliacao)
        exibir_matriz_modelo(avaliacao)
        exibir_curvas_e_importancia()

    if caminho_pe.is_file():
        exibir_estudo_pernambuco(carregar_json(str(caminho_pe)))
    else:
        st.info("Resultados de Pernambuco ainda não estão disponíveis.")


main()
