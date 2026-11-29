"""Ponto de entrada da interface: configura a página e a navegação entre as quatro partes."""

import sys
from pathlib import Path

import streamlit as st

# `streamlit run app/app.py` coloca só a pasta app/ no sys.path; com a raiz,
# as páginas importam `from src...` como os notebooks.
RAIZ_PROJETO = Path(__file__).resolve().parent.parent
if str(RAIZ_PROJETO) not in sys.path:
    sys.path.insert(0, str(RAIZ_PROJETO))

st.set_page_config(page_icon=":material/emergency:", layout="centered")

# Ordem das quatro partes do item 11 da diretriz. Com st.navigation, o
# Streamlit não monta o menu a partir de pages/: toda página nova entra aqui.
# Os caminhos são relativos a este arquivo.
PAGINAS = [
    st.Page("pages/contexto.py", title="Contexto", icon=":material/info:", default=True),
    st.Page("pages/metodologia.py", title="Metodologia", icon=":material/account_tree:"),
    st.Page("pages/analise_grafica.py", title="Análise gráfica", icon=":material/bar_chart:"),
    st.Page("pages/resultados.py", title="Resultados", icon=":material/fact_check:"),
]

pagina_atual = st.navigation(PAGINAS)
pagina_atual.run()
