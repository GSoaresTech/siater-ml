"""Preparação dos dados e gráficos da página de análise gráfica."""

from io import BytesIO

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

from src.config import CAMINHO_DATATRAN
from src.dados import carregar_datatran, criar_alvo, dividir_treino_teste
from src.graficos import (
    agrupar_categorias_raras,
    calcular_taxa_fatais_por_categoria,
    calcular_taxa_geral,
    gerar_comentario_padrao,
    plotar_distribuicao_numerica_por_alvo,
    plotar_taxa_fatais_por_categoria,
)

# As 14 colunas de origem selecionadas na #9, ADR 0005.
VARIAVEIS = {
    "uf": "Estado (UF)",
    "br": "Rodovia (BR)",
    "municipio": "Município",
    "tipo_acidente": "Tipo de acidente",
    "fase_dia": "Fase do dia",
    "tipo_pista": "Tipo de pista",
    "tracado_via": "Traçado da via",
    "uso_solo": "Uso do solo",
    "delegacia": "Delegacia da PRF",
    "uop": "Unidade operacional da PRF",
    "km": "Quilômetro da rodovia",
    "pessoas": "Pessoas envolvidas",
    "veiculos": "Veículos envolvidos",
    "latitude": "Latitude",
}
NUMERICAS = frozenset({"km", "pessoas", "veiculos", "latitude"})


@st.cache_data(show_spinner="Carregando os dados da PRF...")
def carregar_treino(versao_arquivo):
    """Carrega e divide a base apenas quando o arquivo muda."""
    dados = criar_alvo(carregar_datatran())
    treino, _ = dividir_treino_teste(dados)
    return treino


def preparar_analise(dados, recorte, variavel):
    """Resume a variável e o alvo para o recorte solicitado."""
    if recorte not in ("Brasil", "Pernambuco"):
        raise ValueError("Recorte desconhecido.")
    if variavel not in VARIAVEIS:
        raise ValueError("Variável desconhecida.")
    dados = dados.loc[dados["uf"].eq("PE")] if recorte == "Pernambuco" else dados
    if dados.empty:
        raise ValueError("Não há acidentes no recorte selecionado.")
    resultado = {
        "total": len(dados),
        "fatais": int(dados["alvo_fatal"].sum()),
        "taxa": calcular_taxa_geral(dados),
    }
    if variavel in NUMERICAS:
        valores = pd.to_numeric(dados[variavel], errors="coerce")
        valido = dados.loc[valores.notna(), ["alvo_fatal"]].copy()
        valido[variavel] = valores.loc[valores.notna()]
        resultado["dados"] = valido
        resultado["medianas"] = valido.groupby("alvo_fatal")[variavel].median().to_dict()
    else:
        agrupado = agrupar_categorias_raras(dados, variavel)
        resultado["resumo"] = calcular_taxa_fatais_por_categoria(agrupado, variavel)
    return resultado


@st.cache_data(show_spinner="Preparando o gráfico...")
def gerar_analise(recorte, variavel, versao_arquivo):
    """Gera e guarda em cache a imagem e o comentário para cada seleção."""
    resultado = preparar_analise(carregar_treino(versao_arquivo), recorte, variavel)
    if variavel in NUMERICAS:
        fig, _ = plotar_distribuicao_numerica_por_alvo(resultado["dados"], variavel)
        medianas = resultado.pop("medianas")
        resultado.pop("dados")
        resultado["comentario"] = (
            f"A mediana de {VARIAVEIS[variavel].lower()} é {medianas[0]:.2f} "
            f"nos acidentes não fatais e {medianas[1]:.2f} nos fatais. "
            "Os pontos extremos estão ocultos para facilitar a leitura, mas não foram removidos dos dados."
        )
    else:
        resumo = resultado.pop("resumo")
        fig, _ = plotar_taxa_fatais_por_categoria(resumo, VARIAVEIS[variavel], resultado["taxa"])
        if len(resumo) == 1:
            resultado["comentario"] = (
                f"Há apenas uma categoria neste recorte: {resumo.iloc[0]['categoria']}. "
                "Não é possível comparar categorias entre si."
            )
        else:
            resultado["comentario"] = gerar_comentario_padrao(resumo, resultado["taxa"])
    imagem = BytesIO()
    try:
        fig.savefig(imagem, format="png", dpi=120, bbox_inches="tight")
        resultado["imagem"] = imagem.getvalue()
    finally:
        plt.close(fig)
    return resultado


def versao_da_base():
    """Invalida o cache quando a base é substituída."""
    return CAMINHO_DATATRAN.stat().st_mtime_ns
