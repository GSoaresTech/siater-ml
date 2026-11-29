"""Parte 1 da interface: problema, contexto, objetivo, base de dados e variável-alvo."""

import pandas as pd
import streamlit as st

from src.dados import carregar_datatran, criar_alvo

URL_DADOS_ABERTOS_PRF = (
    "https://www.gov.br/prf/pt-br/acesso-a-informacao/dados-abertos/dados-abertos-da-prf"
)


@st.cache_data(show_spinner="Carregando a base da PRF...")
def calcular_indicadores():
    """Calcula os números da página a partir do datatran2025.csv.

    Pernambuco segue o critério ``uf == "PE"`` do ADR 0003, e o alvo, o
    ``mortos > 0`` do ADR 0002.
    """
    base = carregar_datatran()
    acidentes = criar_alvo(base)
    pernambuco = acidentes[acidentes["uf"] == "PE"]
    datas = pd.to_datetime(acidentes["data_inversa"], format="%Y-%m-%d")
    return {
        "acidentes": len(acidentes),
        "colunas": base.shape[1],
        "fatais": int(acidentes["alvo_fatal"].sum()),
        "nao_fatais": int((acidentes["alvo_fatal"] == 0).sum()),
        "percentual_fatais": float(acidentes["alvo_fatal"].mean() * 100),
        "acidentes_pe": len(pernambuco),
        "fatais_pe": int(pernambuco["alvo_fatal"].sum()),
        "percentual_fatais_pe": float(pernambuco["alvo_fatal"].mean() * 100),
        "data_inicial": datas.min().strftime("%d/%m/%Y"),
        "data_final": datas.max().strftime("%d/%m/%Y"),
    }


def formatar_inteiro(valor):
    """Formata um inteiro com ponto como separador de milhar, sem depender do locale."""
    return f"{valor:,}".replace(",", ".")


def formatar_percentual(valor):
    """Formata um percentual com duas casas e vírgula decimal, sem depender do locale."""
    return f"{valor:.2f}".replace(".", ",") + "%"


indicadores = calcular_indicadores()
total = formatar_inteiro(indicadores["acidentes"])
fatais = formatar_inteiro(indicadores["fatais"])
nao_fatais = formatar_inteiro(indicadores["nao_fatais"])
percentual_fatais = formatar_percentual(indicadores["percentual_fatais"])
percentual_nao_fatais = formatar_percentual(100 - indicadores["percentual_fatais"])
acidentes_pe = formatar_inteiro(indicadores["acidentes_pe"])
fatais_pe = formatar_inteiro(indicadores["fatais_pe"])
percentual_fatais_pe = formatar_percentual(indicadores["percentual_fatais_pe"])
fatais_em_cada_100 = round(indicadores["percentual_fatais"])

st.title("Apoio à triagem de acidentes em rodovias federais")
st.markdown(
    "O SIATER-ML estima a chance de um acidente em rodovia federal ter vítima fatal. "
    "A ideia é ajudar a central de regulação médica a escolher a ambulância certa "
    "logo depois do pedido de socorro."
)

st.warning(
    "A escolha da ambulância é decisão exclusiva do médico regulador, o médico da central "
    "que avalia cada chamado (Lei nº 12.842/2013 e Resolução nº 2.110/2014 do Conselho "
    "Federal de Medicina). O sistema apoia essa decisão e não a substitui.",
    title="O sistema apoia, não decide",
    icon=":material/medical_services:",
)

st.subheader("Em números")
coluna_total, coluna_fatais, coluna_pe, coluna_fatais_pe = st.columns(4)
coluna_total.metric(
    "Acidentes no Brasil",
    total,
    help="Acidentes registrados pela Polícia Rodoviária Federal nas rodovias federais.",
    border=True,
)
coluna_fatais.metric(
    "Com vítima fatal",
    percentual_fatais,
    help=f"{fatais} acidentes com pelo menos uma morte registrada.",
    border=True,
)
coluna_pe.metric(
    "Acidentes em PE",
    acidentes_pe,
    help="Acidentes registrados em rodovias federais de Pernambuco.",
    border=True,
)
coluna_fatais_pe.metric(
    "Com vítima fatal em PE",
    percentual_fatais_pe,
    help=f"{fatais_pe} acidentes em Pernambuco com pelo menos uma morte registrada.",
    border=True,
)
st.caption("Números calculados a partir do arquivo `datatran2025.csv` da PRF.")

st.header("Problema")
st.markdown(
    "Quando alguém pede socorro para um acidente na rodovia, a central de regulação médica "
    "precisa decidir em poucos minutos qual ambulância enviar. Nesse momento, sabe-se pouco: "
    "o local, o horário e o que quem ligou consegue descrever.\n\n"
    "O projeto investiga se dá para estimar, só com as informações do chamado, a chance "
    "de o acidente ter vítima fatal."
)

st.header("Contexto")
st.markdown(
    "A Portaria nº 2.048/2002 do Ministério da Saúde define dois tipos principais de "
    "ambulância:\n\n"
    "- **Suporte básico:** condutor socorrista e técnico de enfermagem, para vítimas sem "
    "risco imediato de morte.\n"
    "- **Suporte avançado:** a UTI móvel, com médico, enfermeiro e condutor socorrista, "
    "equipada para estabilizar quem corre risco de morte.\n\n"
    "A ambulância avançada é um recurso escasso, e cada erro na escolha tem um custo. "
    "Enviá-la sem necessidade deixa a região sem esse atendimento se outra emergência "
    "grave acontecer. Deixar de enviá-la a um acidente grave atrasa o atendimento médico "
    "justamente quando ele mais faz diferença."
)
st.markdown(
    f"O modelo aprende com os acidentes de todo o país, e Pernambuco é o estudo de caso. "
    f"No estado, foram {acidentes_pe} acidentes em rodovias federais no período, e "
    f"{percentual_fatais_pe} deles tiveram vítima fatal, contra {percentual_fatais} no Brasil."
)

st.header("Objetivo")
st.markdown(
    "Construir um modelo de classificação, um programa que aprende com exemplos de "
    "acidentes já registrados, para estimar a probabilidade de vítima fatal a partir de "
    "informações disponíveis no momento do chamado. A estimativa sai em segundos e serve "
    "de apoio para o médico regulador decidir se envia a ambulância avançada.\n\n"
    "As próximas páginas mostram como o modelo foi construído, o que os dados revelam e "
    "como cada modelo se saiu."
)

st.header("Base de dados")
st.markdown(
    f"Os dados são públicos e vêm da Polícia Rodoviária Federal (PRF), que publica os "
    f"acidentes das rodovias federais no [Portal de Dados Abertos da PRF]"
    f"({URL_DADOS_ABERTOS_PRF}). O projeto usa o arquivo `datatran2025.csv`, na versão "
    f"agrupada por ocorrência: cada linha é um acidente.\n\n"
    f"- **{total} acidentes**, de {indicadores['data_inicial']} a "
    f"{indicadores['data_final']};\n"
    f"- **{indicadores['colunas']} colunas** por acidente, como data, horário, estado, "
    f"rodovia, quilômetro, tipo de acidente, condição do tempo e número de pessoas, "
    f"veículos, feridos e mortos."
)

st.header("Variável-alvo")
st.markdown(
    f"A variável-alvo é o que o modelo aprende a prever. No projeto, ela se chama "
    f"`alvo_fatal`:\n\n"
    f"- **1 (fatal):** a PRF registrou pelo menos uma morte no acidente;\n"
    f"- **0 (não fatal):** nenhuma morte registrada.\n\n"
    f"Na base, {fatais} acidentes são fatais ({percentual_fatais}), cerca de "
    f"{fatais_em_cada_100} em cada 100, e {nao_fatais} não são ({percentual_nao_fatais}). "
    f"Essa diferença de tamanho entre os dois grupos se chama desbalanceamento de classes. "
    f"Um modelo que respondesse sempre \"não fatal\" acertaria {percentual_nao_fatais} dos "
    f"casos e nunca encontraria um acidente fatal. Por isso, o projeto avalia os modelos "
    f"pela capacidade de encontrar os acidentes fatais, e não só pelo total de acertos.\n\n"
    f"O número de mortos e as demais informações que só se conhecem depois do atendimento "
    f"não entram como dados de entrada do modelo: elas entregariam a resposta."
)
