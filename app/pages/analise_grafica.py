"""Parte 3 da interface: análise gráfica das variáveis selecionadas."""

import streamlit as st

from app.analise_dados import VARIAVEIS, gerar_analise, versao_da_base

st.title("Análise gráfica")
st.markdown(
    "Explore como as características dos acidentes se relacionam com o desfecho fatal. "
    "As comparações descrevem os registros e não demonstram causa e efeito."
)
st.caption(
    "Fonte: PRF, acidentes de 2025. Gráficos calculados com o conjunto de treino "
    "(80% da base); o conjunto de teste fica reservado para a avaliação final. "
    "Pernambuco corresponde aos acidentes com UF igual a PE."
)

recorte = st.selectbox("Recorte geográfico", ["Brasil", "Pernambuco"])
variavel = st.selectbox("Variável", list(VARIAVEIS), format_func=VARIAVEIS.get)

try:
    resultado = gerar_analise(recorte, variavel, versao_da_base())
except (FileNotFoundError, OSError):
    st.error("Não foi possível carregar a base de acidentes. Verifique se o arquivo datatran2025.csv está disponível.")
    st.stop()

col_total, col_fatais, col_taxa = st.columns(3)
col_total.metric("Acidentes", f"{resultado['total']:,}".replace(",", "."))
col_fatais.metric("Com vítima fatal", f"{resultado['fatais']:,}".replace(",", "."))
col_taxa.metric("Taxa de fatais", f"{resultado['taxa']:.2f}%".replace(".", ","))
st.image(resultado["imagem"], width="stretch")
st.markdown(resultado["comentario"])
st.caption(
    "Nas variáveis categóricas, a linha tracejada representa a taxa de fatais do recorte. "
    "Categorias raras ou menos frequentes são agrupadas em Outros; valores não informados são identificados."
)
