"""Parte 4 da interface: resultados da avaliação dos modelos (#25)."""

import json
import sys
from pathlib import Path

import pandas as pd
import streamlit as st

RAIZ_PROJETO = Path(__file__).resolve().parents[2]
if str(RAIZ_PROJETO) not in sys.path:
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
    "auroc": "AUROC",
    "auprc": "AUPRC",
    "f1": "F1",
    "f2": "F2",
    "sensibilidade": "Sensibilidade",
    "especificidade": "Especificidade",
    "precisao": "Precisão",
    "acuracia": "Acurácia",
    "prevalencia": "Taxa de fatais",
    "fracao_sinalizada": "Casos sinalizados",
}


@st.cache_data(show_spinner=False)
def carregar_json(caminho: str) -> dict:
    """Lê um arquivo de resultados versionado no repositório."""
    with Path(caminho).open("r", encoding="utf-8") as arquivo:
        return json.load(arquivo)


def formatar_inteiro(valor: int) -> str:
    return f"{valor:,}".replace(",", ".")


def exibir_figura(caminho: Path, legenda: str) -> None:
    if caminho.is_file():
        st.image(str(caminho), caption=legenda, use_container_width=True)
    else:
        st.info(f"Figura ainda não disponível: {caminho.name}")


def exibir_validacao_cruzada(avaliacao: dict) -> None:
    st.subheader("Comparação na validação cruzada")
    cv = avaliacao["validacao_cruzada"]
    linhas = []
    for nome, resultado in cv["modelos"].items():
        linhas.append(
            {
                "Modelo": ROTULOS_MODELOS.get(nome, nome),
                "AUPRC média": resultado["auprc_media"],
                "Desvio-padrão": resultado["auprc_desvio"],
            }
        )
    tabela = pd.DataFrame(linhas)
    st.dataframe(
        tabela.style.format(
            {"AUPRC média": "{:.4f}", "Desvio-padrão": "{:.4f}"}
        ),
        hide_index=True,
        use_container_width=True,
    )
    st.caption(
        f"Métrica: {cv['metrica']}; {cv['n_folds']} folds estratificados. "
        "A regra de escolha está descrita no ADR 0010."
    )


def exibir_avaliacao_final(avaliacao: dict) -> None:
    modelo = avaliacao["modelo_final"]
    teste = avaliacao["amostras"]["teste"]
    resultado = modelo["teste_no_limiar"]
    metricas = resultado["metricas"]

    st.subheader("Modelo final no conjunto de teste")
    st.caption(
        f"{formatar_inteiro(teste['acidentes'])} acidentes; "
        f"{formatar_inteiro(teste['fatais'])} fatais "
        f"({teste['prevalencia']:.2%}). O teste foi reservado para a avaliação final."
    )
    st.info(
        f"Modelo escolhido: **{ROTULOS_MODELOS.get(modelo['nome'], modelo['nome'])}**. "
        f"Limiar: **{modelo['limiar']:.4f}**. Critério: {modelo['criterio_limiar']}."
    )

    colunas = st.columns(4)
    chaves = ["auprc", "sensibilidade", "especificidade", "precisao"]
    for coluna, chave in zip(colunas, chaves):
        coluna.metric(ROTULOS_METRICAS[chave], f"{metricas[chave]:.2%}")
    st.metric(
        "Casos sinalizados",
        f"{metricas['fracao_sinalizada']:.2%}",
        help="Proporção do conjunto de teste classificada pelo modelo como caso fatal.",
    )

    matriz = resultado["matriz_confusao"]
    st.caption(
        "Matriz de confusão no limiar escolhido — "
        f"verdadeiros negativos: {formatar_inteiro(matriz['vn'])}; "
        f"falsos positivos: {formatar_inteiro(matriz['fp'])}; "
        f"falsos negativos: {formatar_inteiro(matriz['fn'])}; "
        f"verdadeiros positivos: {formatar_inteiro(matriz['vp'])}."
    )
    exibir_figura(
        PASTA_FIGURAS / "05a_matriz_confusao_regressao_logistica_limiar_escolhido.png",
        f"Regressão Logística no limiar escolhido ({modelo['limiar']:.4f})",
    )

    with st.expander("Ver comparação no limiar padrão 0,5"):
        padrao = modelo["teste_no_limiar_padrao"]["metricas"]
        st.write(
            f"No limiar 0,5, a sensibilidade foi {padrao['sensibilidade']:.2%} "
            f"e a precisão foi {padrao['precisao']:.2%}. A AUROC e a AUPRC não "
            "mudam com o limiar, pois avaliam a ordenação das probabilidades."
        )
        nomes = list(avaliacao["validacao_cruzada"]["modelos"])
        nome = st.selectbox(
            "Matriz de confusão por modelo (limiar 0,5)",
            nomes,
            format_func=lambda item: ROTULOS_MODELOS.get(item, item),
        )
        exibir_figura(
            PASTA_FIGURAS / f"05a_matriz_confusao_{nome}.png",
            f"{ROTULOS_MODELOS.get(nome, nome)} — limiar 0,5",
        )

    col_roc, col_pr = st.columns(2)
    with col_roc:
        exibir_figura(PASTA_FIGURAS / "05a_curvas_roc.png", "Curvas ROC no teste")
    with col_pr:
        exibir_figura(
            PASTA_FIGURAS / "05a_curvas_precisao_recall.png",
            "Curvas precisão-recall no teste",
        )

    with st.expander("Importância das variáveis"):
        st.caption("Importâncias do Random Forest, usadas para interpretação exploratória.")
        exibir_figura(
            PASTA_FIGURAS / "04c_random_forest_importancias.png",
            "Importância das variáveis no Random Forest",
        )


def exibir_estudo_pernambuco(estudo: dict) -> None:
    st.header("Estudo de caso: Pernambuco")
    st.caption(
        f"Recorte {estudo['recorte']['criterio']}; avaliação apenas nos casos de PE "
        "que pertencem ao conjunto de teste."
    )
    amostras = pd.DataFrame.from_dict(estudo["amostras"], orient="index")
    amostras.index.name = "Amostra"
    st.dataframe(amostras, use_container_width=True)

    recortes = {
        "Pernambuco (teste)": estudo["metricas"]["pernambuco"],
        "Teste nacional": estudo["metricas"]["nacional"],
        "Teste sem PE": estudo["metricas"]["teste_sem_pe"],
    }
    linhas = []
    for recorte, valores in recortes.items():
        linha = {"Recorte": recorte}
        for chave in ["auprc", "sensibilidade", "especificidade", "precisao", "acuracia"]:
            linha[ROTULOS_METRICAS[chave]] = valores[chave]
        linhas.append(linha)
    st.dataframe(
        pd.DataFrame(linhas).style.format(
            {nome: "{:.2%}" for nome in ROTULOS_METRICAS.values() if nome != "Casos sinalizados"}
        ),
        hide_index=True,
        use_container_width=True,
    )
    st.caption(
        f"Limiar: {estudo['modelo']['limiar']:.4f}. A amostra pernambucana é menor; "
        "as métricas têm maior incerteza. O recorte por UF não identifica, por si só, "
        "qual central atendeu cada ocorrência."
    )
    exibir_figura(RAIZ_PROJETO / estudo["figura"], "Matriz de confusão de Pernambuco")


def main() -> None:
    st.title("Resultados dos modelos")
    st.write(
        "Compare os modelos na validação cruzada e consulte a avaliação final "
        "no conjunto de teste e no estudo de Pernambuco."
    )

    caminho_avaliacao = PASTA_RESULTADOS / "avaliacao_final.json"
    caminho_pe = PASTA_RESULTADOS / "estudo_caso_pe.json"
    if caminho_avaliacao.is_file():
        avaliacao = carregar_json(str(caminho_avaliacao))
        exibir_validacao_cruzada(avaliacao)
        exibir_avaliacao_final(avaliacao)
    else:
        st.warning("Os resultados consolidados da avaliação final ainda não estão disponíveis.")

    if caminho_pe.is_file():
        exibir_estudo_pernambuco(carregar_json(str(caminho_pe)))
    else:
        st.info("Os resultados de Pernambuco ainda não estão disponíveis.")


main()
