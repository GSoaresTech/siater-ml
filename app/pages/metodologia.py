"""Parte 2 da interface: fluxograma da metodologia (#21) e uma explicação por etapa do item 11."""

import json

import streamlit as st

from src.avaliacao import MODELOS_ESPERADOS, carregar_resultado_modelo
from src.config import (
    CANDIDATAS_CATEGORICAS,
    CANDIDATAS_NUMERICAS,
    CANDIDATAS_TEMPORAIS,
    METRICA_OTIMIZACAO,
    NUMERO_FOLDS,
    PASTA_FIGURAS,
    PASTA_RESULTADOS,
    RAIZ_PROJETO,
    RANDOM_STATE,
)
from src.dados import carregar_datatran, criar_alvo, dividir_treino_teste
from src.pipeline import (
    COLUNA_MUNICIPIO,
    COLUNA_MUNICIPIO_UF,
    COLUNA_TRACADO,
    COLUNAS_BINARIAS,
    COLUNAS_CATEGORICAS,
    COLUNAS_CONTAGEM,
    COLUNAS_NUMERICAS,
    COLUNAS_TRACADO,
    MIN_FREQUENCIA_CATEGORIA,
    ROTULOS_AUSENTES,
    TRACADO_VALORES_COMUNS,
    TRACADO_VALORES_RAROS,
)

CAMINHO_FLUXOGRAMA = PASTA_FIGURAS / "fluxograma.png"
CAMINHO_AVALIACAO_FINAL = PASTA_RESULTADOS / "avaliacao_final.json"
PASTA_ADR = RAIZ_PROJETO / "docs" / "adr"
URL_ADRS = "https://github.com/GSoaresTech/siater-ml/blob/main/docs/adr/"

# Há dois ADRs 0005 e dois 0009 (PRs paralelos), então a página cita pelo nome do arquivo.
ADR_ALVO = "0002-target-variable.md"
ADR_PERNAMBUCO = "0003-pernambuco-scope.md"
ADR_VAZAMENTO = "0004-column-leakage-and-availability.md"
ADR_SELECAO = "0005-statistical-feature-selection.md"
ADR_TRACADO = "0005-valores-raros-tracado-via.md"
ADR_PREPROCESSAMENTO = "0006-preprocessing-strategies.md"
ADR_HORA = "0007-hour-as-temporal-feature.md"
ADR_METRICA = "0008-optimization-metric.md"
ADR_BALANCEAMENTO = "0009-class-balancing-strategy.md"
ADR_MODELO_FINAL = "0010-final-model-and-decision-threshold.md"
ADRS_CITADOS = (
    ADR_ALVO,
    ADR_PERNAMBUCO,
    ADR_VAZAMENTO,
    ADR_SELECAO,
    ADR_TRACADO,
    ADR_PREPROCESSAMENTO,
    ADR_HORA,
    ADR_METRICA,
    ADR_BALANCEAMENTO,
    ADR_MODELO_FINAL,
)

# As três colunas em que a #4 contou candidatos a outlier (ADR 0006), pela regra
# usual do intervalo interquartil: abaixo de Q1 − 1,5 × IQR ou acima de Q3 + 1,5 × IQR.
COLUNAS_OUTLIERS = [*COLUNAS_CONTAGEM, "km"]
FATOR_IQR = 1.5

NOMES_MODELOS = {
    "baseline": "*Baseline*",
    "regressao_logistica": "Regressão Logística",
    "arvore_decisao": "Árvore de Decisão",
    "knn": "KNN",
    "random_forest": "*Random Forest*",
}
DESCRICOES_MODELOS = {
    "baseline": (
        'responde sempre "não fatal". Não serve para uso: mostra o piso que um modelo '
        "útil precisa superar."
    ),
    "regressao_logistica": (
        "dá um peso a cada característica do acidente e converte a soma numa "
        "probabilidade. É o mais simples de explicar."
    ),
    "arvore_decisao": (
        "faz uma sequência de perguntas de sim ou não sobre o acidente, como o tipo de "
        "acidente ou de pista, até chegar a uma estimativa."
    ),
    "knn": (
        "estima o risco a partir dos acidentes do treino mais parecidos com o novo, os "
        "vizinhos mais próximos."
    ),
    "random_forest": (
        "combina muitas árvores de decisão, cada uma treinada com uma amostra diferente "
        "dos dados, e junta as respostas."
    ),
}
NOMES_METRICAS = {"average_precision": "AUPRC"}


def formatar_inteiro(valor):
    """Formata um inteiro com ponto como separador de milhar, sem depender do locale."""
    return f"{valor:,}".replace(",", ".")


def formatar_percentual(valor, casas=2):
    """Formata um percentual com vírgula decimal, sem depender do locale."""
    return f"{valor:.{casas}f}".replace(".", ",") + "%"


def formatar_decimal(valor, casas=4):
    """Formata um número com vírgula decimal, como 0,3168."""
    return f"{valor:.{casas}f}".replace(".", ",")


def formatar_lista(itens):
    """Junta itens em português: "a", "a e b", "a, b e c"."""
    itens = list(itens)
    if len(itens) <= 1:
        return "".join(itens)
    return ", ".join(itens[:-1]) + " e " + itens[-1]


def formatar_colunas(colunas):
    """Junta nomes de colunas em formato de código, como `uf`, `br` e `km`."""
    return formatar_lista(f"`{coluna}`" for coluna in colunas)


def contar_outliers_iqr(serie):
    """Conta os valores fora de Q1 − 1,5 × IQR e Q3 + 1,5 × IQR."""
    q1, q3 = serie.quantile([0.25, 0.75])
    amplitude = q3 - q1
    fora = (serie < q1 - FATOR_IQR * amplitude) | (serie > q3 + FATOR_IQR * amplitude)
    return int(fora.sum())


@st.cache_data(show_spinner="Carregando a base da PRF...")
def calcular_numeros_base():
    """Calcula os números das etapas que vêm do datatran2025.csv.

    Devolve ``None`` se o arquivo não existir. A divisão usa
    ``dividir_treino_teste()``, a mesma dos notebooks (CONTRIBUTING, seção 7).
    """
    try:
        base = carregar_datatran()
    except FileNotFoundError:
        return None
    acidentes = criar_alvo(base)
    pernambuco = acidentes[acidentes["uf"] == "PE"]
    treino, teste = dividir_treino_teste(acidentes)
    nulos = base.isna().sum()
    rotulos_ausentes = []
    for rotulo in ROTULOS_AUSENTES:
        contagem = (base == rotulo).sum()
        rotulos_ausentes += [(rotulo, coluna, int(n)) for coluna, n in contagem.items() if n]
    return {
        "acidentes": len(acidentes),
        "colunas": list(base.columns),
        "fatais": int(acidentes["alvo_fatal"].sum()),
        "taxa_fatais": float(acidentes["alvo_fatal"].mean()),
        "nulos": {coluna: int(n) for coluna, n in nulos[nulos > 0].sort_values(ascending=False).items()},
        "rotulos_ausentes": rotulos_ausentes,
        "outliers": {coluna: contar_outliers_iqr(base[coluna]) for coluna in COLUNAS_OUTLIERS},
        "acidentes_pe": len(pernambuco),
        "taxa_fatais_pe": float(pernambuco["alvo_fatal"].mean()),
        "acidentes_treino": len(treino),
        "fatais_treino": int(treino["alvo_fatal"].sum()),
        "acidentes_teste": len(teste),
        "fatais_teste": int(teste["alvo_fatal"].sum()),
    }


@st.cache_data
def carregar_resultados_validacao():
    """Lê o resultado da validação cruzada de cada modelo em models/results/.

    ``carregar_resultado_modelo`` unifica os dois formatos de JSON da #15 à #17.
    Modelos sem arquivo ficam de fora do dicionário.
    """
    resultados = {}
    for nome in MODELOS_ESPERADOS:
        try:
            resultados[nome] = carregar_resultado_modelo(PASTA_RESULTADOS / f"{nome}.json")
        except FileNotFoundError:
            continue
    return resultados


@st.cache_data
def carregar_avaliacao_final():
    """Lê o avaliacao_final.json da #19; devolve ``None`` se ele ainda não existir."""
    try:
        with CAMINHO_AVALIACAO_FINAL.open(encoding="utf-8") as arquivo:
            return json.load(arquivo)
    except FileNotFoundError:
        return None


def listar_variaveis_modelo():
    """Lista as colunas de origem que chegam ao pré-processador, sem repetir.

    Desfaz as transformações da #12 e da #13: ``municipio_uf`` volta a
    ``municipio`` e os indicadores ``tracado_*`` voltam a ``tracado_via``.
    ``hora`` fica como está, porque não é coluna da base.
    """
    origem = {COLUNA_MUNICIPIO_UF: COLUNA_MUNICIPIO, **dict.fromkeys(COLUNAS_TRACADO, COLUNA_TRACADO)}
    variaveis = []
    for coluna in [*COLUNAS_NUMERICAS, *COLUNAS_CATEGORICAS, *COLUNAS_BINARIAS]:
        nome = origem.get(coluna, coluna)
        if nome not in variaveis:
            variaveis.append(nome)
    return variaveis


def ler_adr(arquivo):
    """Lê o título e o status de um ADR de docs/adr/; devolve ``None`` se ele não existir."""
    try:
        linhas = (PASTA_ADR / arquivo).read_text(encoding="utf-8").splitlines()
    except FileNotFoundError:
        return None
    titulo = linhas[0].removeprefix("# ").strip() if linhas else arquivo
    status = next(
        (linha.split("**Status:**", 1)[1].strip() for linha in linhas if "**Status:**" in linha),
        "sem status",
    )
    return {"titulo": titulo, "status": status}


def escapar_markdown(texto):
    """Escapa os sublinhados fora de `código`, para `tracado_via` não virar itálico num link."""
    partes = texto.split("`")
    return "`".join(
        parte if indice % 2 else parte.replace("_", "\\_") for indice, parte in enumerate(partes)
    )


def verificar_aceito(status):
    """Diz se o status do ADR é Aceito; os arquivos usam "Aceito" e "Aceita"."""
    return status.lower().startswith("aceit")


def descrever_status(status):
    """Converte o status do ADR num selo: decisão aceita, proposta ou outro status."""
    if verificar_aceito(status):
        return ":green-badge[Decisão aceita]"
    if status.lower().startswith("proposto"):
        return ":orange-badge[Decisão proposta]"
    return f":gray-badge[{status.split('[')[0].strip()}]"


def mostrar_adrs(*arquivos):
    """Mostra, no fim de um bloco, o status e o link de cada ADR de origem."""
    linhas = []
    for arquivo in arquivos:
        adr = ler_adr(arquivo)
        if adr is None:
            linhas.append(
                f"- :gray-badge[ADR não encontrado] o arquivo `docs/adr/{arquivo}` "
                f"não está no repositório."
            )
        else:
            linhas.append(
                f"- {descrever_status(adr['status'])} "
                f"[{escapar_markdown(adr['titulo'])}]({URL_ADRS}{arquivo})"
            )
    st.markdown("**Fonte da decisão**\n\n" + "\n".join(linhas))


def avisar_base_ausente():
    """Explica, dentro do bloco, por que os números da base não aparecem."""
    st.warning(
        "Os números desta etapa vêm do arquivo `data/raw/datatran2025.csv`, que não foi "
        "encontrado.",
        icon=":material/database_off:",
    )


# O fluxograma tem 1260 px de largura e letra de 13 a 15 px. No layout centrado
# da #22, ele cabe em 704 px numa tela de 1366 px e a letra cai para cerca de
# 8 px; a tela cheia do st.image piora, porque a figura é alta e encolhe para
# caber na altura. Só esta página usa o layout largo; app.py volta ao centrado
# nas demais, porque chama st.set_page_config a cada execução.
st.set_page_config(layout="wide")

numeros = calcular_numeros_base()
resultados = carregar_resultados_validacao()
avaliacao = carregar_avaliacao_final()

candidatas = [*CANDIDATAS_CATEGORICAS, *CANDIDATAS_NUMERICAS, *CANDIDATAS_TEMPORAIS]
variaveis_modelo = listar_variaveis_modelo()
selecionadas = [coluna for coluna in variaveis_modelo if coluna in candidatas]
derivadas = [coluna for coluna in variaveis_modelo if coluna not in candidatas]
descartadas = [
    coluna for coluna in [*CANDIDATAS_CATEGORICAS, *CANDIDATAS_NUMERICAS]
    if coluna not in variaveis_modelo
]
colunas_sem_contagem = [coluna for coluna in COLUNAS_NUMERICAS if coluna not in COLUNAS_CONTAGEM]
nome_metrica = NOMES_METRICAS.get(METRICA_OTIMIZACAO, METRICA_OTIMIZACAO)
modelos_comparados = [nome for nome in resultados if nome != "baseline"]

st.title("Metodologia")
st.markdown(
    "Esta página mostra como o modelo foi construído, dos dados brutos da Polícia "
    "Rodoviária Federal (PRF) até a avaliação final, nas etapas pedidas pelo item 11 da "
    "diretriz da disciplina. O fluxograma resume o caminho; abaixo dele, cada etapa tem um "
    "bloco que explica o que foi feito e por quê, com os números do projeto."
)

if CAMINHO_FLUXOGRAMA.is_file():
    st.image(
        str(CAMINHO_FLUXOGRAMA),
        width="stretch",
        caption="Fluxograma da metodologia, elaborado pela equipe no draw.io "
        "(docs/fluxograma.drawio). Para ver a figura maior, recolha o menu lateral.",
    )
else:
    st.warning(
        "O fluxograma ainda não está disponível: o arquivo `docs/figures/fluxograma.png` "
        "não foi encontrado. As etapas estão descritas abaixo.",
        icon=":material/image_not_supported:",
    )

st.header("Etapas")
st.markdown(
    "Cada escolha da equipe está registrada num ADR (*Architecture Decision Record*, "
    "registro de decisão), um documento curto com o problema, as opções avaliadas e a "
    "decisão. O fim de cada bloco traz o link para o ADR, para quem quiser a versão técnica."
)
adrs_propostos = [
    arquivo for arquivo in ADRS_CITADOS
    if (adr := ler_adr(arquivo)) is not None and not verificar_aceito(adr["status"])
]
if adrs_propostos:
    st.info(
        f"{len(adrs_propostos)} dos {len(ADRS_CITADOS)} ADRs citados nesta página ainda não "
        f"foram aceitos. As decisões marcadas como **proposta** seguem em revisão pela "
        f"equipe e podem mudar.",
        icon=":material/rate_review:",
    )

with st.expander("1. Base de dados", icon=":material/database:"):
    if numeros is None:
        avisar_base_ausente()
    else:
        coluna_registros, coluna_atributos, coluna_fatais = st.columns(3)
        coluna_registros.metric(
            "Registros",
            formatar_inteiro(numeros["acidentes"]),
            help="Acidentes em rodovias federais, um por linha.",
            border=True,
        )
        coluna_atributos.metric(
            "Atributos",
            formatar_inteiro(len(numeros["colunas"])),
            help="Colunas do arquivo, incluindo as que descrevem o desfecho.",
            border=True,
        )
        coluna_fatais.metric(
            "Com vítima fatal",
            formatar_percentual(numeros["taxa_fatais"] * 100),
            help=f"{formatar_inteiro(numeros['fatais'])} acidentes com pelo menos uma morte.",
            border=True,
        )
    st.markdown(
        "A base é o arquivo `datatran2025.csv`, publicado pela PRF no Portal de Dados "
        "Abertos. Cada linha é um acidente em rodovia federal registrado em 2025, e cada "
        "atributo (coluna) é uma informação sobre ele, como local, horário, tipo de acidente "
        "e número de pessoas e veículos envolvidos.\n\n"
        "A variável que o modelo aprende a prever, a variável-alvo, é `alvo_fatal`: vale 1 "
        "quando a PRF registrou pelo menos uma morte no acidente e 0 quando não registrou "
        "nenhuma. A equipe usou a contagem de mortos, e não a coluna que classifica o "
        "acidente, porque a contagem está preenchida em todos os registros, e a "
        "classificação, não. Onde as duas existem, elas concordam."
    )
    mostrar_adrs(ADR_ALVO)

with st.expander("2. Análise dos dados", icon=":material/query_stats:"):
    st.markdown(
        "Antes de qualquer modelo, a equipe examinou a qualidade dos dados: valores vazios, "
        "rótulos que a PRF usa no lugar de um valor vazio e valores muito acima do comum "
        "(*outliers*). O que essa análise encontrou orienta o pré-processamento (etapa 4)."
    )
    if numeros is None:
        avisar_base_ausente()
    else:
        nulos = formatar_lista(
            f"`{coluna}` ({formatar_inteiro(n)})" for coluna, n in numeros["nulos"].items()
        )
        rotulos = formatar_lista(
            f'"{rotulo}" em `{coluna}` ({formatar_inteiro(n)})'
            for rotulo, coluna, n in numeros["rotulos_ausentes"]
        )
        outliers = formatar_lista(
            f"`{coluna}` ({formatar_inteiro(n)})" for coluna, n in numeros["outliers"].items()
        )
        st.markdown(
            f"- **Valores vazios:** {nulos}.\n"
            f"- **Rótulos no lugar de um valor vazio:** {rotulos}.\n"
            f"- **Candidatos a *outlier*** pelo critério do intervalo interquartil: {outliers}. "
            f"A equipe não os removeu: engavetamentos e ônibus com muitas pessoas são "
            f"ocorrências reais."
        )
    st.markdown(
        "**Recorte de Pernambuco.** O estudo de caso usa os acidentes com `uf` igual a PE. A "
        "equipe preferiu o estado à regional da PRF porque a regional de Pernambuco também "
        "registra acidentes da Bahia e deixa de fora alguns acidentes pernambucanos. A base "
        "não informa qual central de regulação atendeu cada acidente, então o recorte não "
        "afirma que todos foram regulados por centrais de Pernambuco."
    )
    if numeros is not None:
        coluna_pe, coluna_fatais_pe = st.columns(2)
        coluna_pe.metric(
            "Acidentes em PE", formatar_inteiro(numeros["acidentes_pe"]), border=True
        )
        coluna_fatais_pe.metric(
            "Com vítima fatal em PE",
            formatar_percentual(numeros["taxa_fatais_pe"] * 100),
            border=True,
        )
    mostrar_adrs(ADR_ALVO, ADR_PERNAMBUCO)

with st.expander("3. Seleção de variáveis", icon=":material/filter_alt:"):
    coluna_candidatas, coluna_selecionadas, coluna_modelo = st.columns(3)
    coluna_candidatas.metric(
        "Candidatas",
        formatar_inteiro(len(candidatas)),
        help=None if numeros is None else (
            f"Das {formatar_inteiro(len(numeros['colunas']))} colunas da base, "
            f"{formatar_inteiro(len(numeros['colunas']) - len(candidatas))} saíram no filtro 1."
        ),
        border=True,
    )
    coluna_selecionadas.metric(
        "Selecionadas pelo teste",
        formatar_inteiro(len(selecionadas)),
        help=f"Descartadas: {formatar_colunas(descartadas)} e as colunas de data e hora "
        f"no formato testado.",
        border=True,
    )
    coluna_modelo.metric(
        "Variáveis no modelo",
        formatar_inteiro(len(variaveis_modelo)),
        help=f"As {formatar_inteiro(len(selecionadas))} selecionadas mais "
        f"{formatar_colunas(derivadas)}.",
        border=True,
    )
    st.markdown(
        "A seleção passou por dois filtros, nesta ordem.\n\n"
        "**Filtro 1: o que se sabe na hora do chamado** (ADR 0004). Saíram as colunas que "
        "descrevem o desfecho do acidente, como número de mortos e de feridos, porque "
        "entregariam a resposta ao modelo (vazamento de dados); o identificador do registro; "
        "a causa do acidente, que a PRF só define depois de apurar o caso; e a regional da "
        "PRF, que no chamado só repetiria o estado. Algumas das candidatas que ficaram, como "
        "o número de pessoas e de veículos, são apenas estimadas por quem liga: o modelo "
        "aprende com o valor apurado pela PRF e, no uso, recebe a estimativa do chamado. Por "
        "isso, os resultados do teste tendem a ser melhores do que os do uso real.\n\n"
        "**Filtro 2: teste estatístico** (ADR 0005, seleção estatística). Usando só os "
        "acidentes de treino, a equipe testou cada candidata. Ficaram as que têm uma "
        "associação com o alvo ao mesmo tempo estatisticamente significativa e grande o "
        f"bastante para importar. Saíram {formatar_colunas(descartadas)}. A seleção do município é "
        "provisória: muitos municípios têm poucos acidentes, o que enfraquece o teste. O "
        "teste olha uma variável de cada vez e não mede se duas carregam a mesma informação."
        "\n\n"
        "**A hora do acidente** (ADR 0007). Data, dia da semana e horário não passaram no "
        "formato em que foram testados: o horário, por exemplo, foi medido em minutos desde "
        "a meia-noite, uma escala que não capta um risco que sobe à noite e cai de dia. "
        "Representada como hora do dia, de 0 a 23, e tratada como categoria, a hora passou "
        "no mesmo critério e entrou no modelo. O mês e o fim de semana não passaram."
    )
    st.caption(f"Variáveis do modelo: {formatar_colunas(variaveis_modelo)}.")
    if numeros is not None:
        excluidas = [coluna for coluna in numeros["colunas"] if coluna not in candidatas]
        st.caption(f"Excluídas no filtro 1: {formatar_colunas(excluidas)}.")
    mostrar_adrs(ADR_VAZAMENTO, ADR_SELECAO, ADR_HORA)

with st.expander("4. Pré-processamento", icon=":material/tune:"):
    if numeros is None:
        avisar_base_ausente()
    else:
        coluna_treino, coluna_teste, coluna_proporcao = st.columns(3)
        coluna_treino.metric(
            "Treino",
            formatar_inteiro(numeros["acidentes_treino"]),
            help=f"{formatar_percentual(numeros['acidentes_treino'] / numeros['acidentes'] * 100, 0)}"
            f" dos acidentes, {formatar_inteiro(numeros['fatais_treino'])} fatais.",
            border=True,
        )
        coluna_teste.metric(
            "Teste",
            formatar_inteiro(numeros["acidentes_teste"]),
            help=f"{formatar_percentual(numeros['acidentes_teste'] / numeros['acidentes'] * 100, 0)}"
            f" dos acidentes, {formatar_inteiro(numeros['fatais_teste'])} fatais.",
            border=True,
        )
        coluna_proporcao.metric(
            "Fatais no treino e no teste",
            f"{formatar_percentual(numeros['fatais_treino'] / numeros['acidentes_treino'] * 100)}"
            f" e {formatar_percentual(numeros['fatais_teste'] / numeros['acidentes_teste'] * 100)}",
            help="O sorteio estratificado mantém a proporção de fatais nas duas partes.",
            border=True,
        )
    fatais_esperados = (
        "" if numeros is None
        else f" Com {formatar_inteiro(MIN_FREQUENCIA_CATEGORIA)} acidentes, espera-se cerca de "
        f"{round(MIN_FREQUENCIA_CATEGORIA * numeros['taxa_fatais'])} fatais."
    )
    st.markdown(
        "O pré-processamento deixa os dados no formato que os modelos usam. Tudo o que "
        "aprende com os dados, como a mediana usada para preencher um valor vazio, é "
        "calculado só com o treino e fica guardado dentro do modelo, numa sequência de passos "
        "chamada *pipeline* (ADR 0006). Assim nenhuma informação do teste chega ao treino, e "
        "a interface aplica exatamente as mesmas transformações a um chamado novo.\n\n"
        '**4.1 Limpeza dos dados.** Os rótulos "Ignorado" e "Não Informado" passam a contar '
        "como valor vazio. No traçado da via, que pode juntar vários valores num mesmo "
        "acidente (por exemplo, curva e declive), os valores raros "
        f"({formatar_lista(TRACADO_VALORES_RAROS)}) e qualquer valor nunca visto são "
        "agrupados como `tracado_outros` (ADR 0005, valores raros de `tracado_via`).\n\n"
        "**4.2 Dados ausentes.** Um número vazio recebe a mediana do treino, um valor típico "
        "que não é puxado pelos casos extremos. Uma categoria vazia recebe o rótulo "
        '"ausente", em vez da categoria mais comum, para não inventar, por exemplo, a '
        "unidade da PRF que atendeu o acidente. Um indicador de sim ou não vazio recebe o "
        "valor mais frequente. Na base há poucos vazios, mas na interface qualquer campo "
        "pode chegar vazio.\n\n"
        "**4.3 *Outliers*.** Nenhum acidente foi removido nem teve valor cortado. Para que "
        f"os casos extremos não dominem a escala, {formatar_colunas(COLUNAS_CONTAGEM)} passam "
        "por uma transformação logarítmica, que aproxima os valores grandes sem mudar a "
        f"ordem entre eles. {formatar_colunas(colunas_sem_contagem)} ficam como estão.\n\n"
        "**4.4 Transformações.** A hora sai do horário do acidente e entra como categoria "
        "(ADR 0007). O município passa a ser identificado junto com o estado "
        f"(`{COLUNA_MUNICIPIO_UF}`), porque há cidades com o mesmo nome em estados "
        f"diferentes. O traçado da via vira {formatar_inteiro(len(COLUNAS_TRACADO))} "
        f"indicadores de sim ou não: {formatar_inteiro(len(TRACADO_VALORES_COMUNS))} para os "
        "valores comuns e um para `tracado_outros`.\n\n"
        "**4.5 Codificação.** Os modelos só trabalham com números, então cada categoria vira "
        "uma coluna de 0 ou 1 (*one-hot encoding*). Categorias com menos de "
        f"{formatar_inteiro(MIN_FREQUENCIA_CATEGORIA)} acidentes no treino vão para uma "
        "coluna única de categorias raras, porque com menos casos a taxa de fatais de cada "
        f"uma dependeria de um ou dois acidentes.{fatais_esperados} Uma categoria que o "
        "modelo nunca viu, como um município que não está no treino, vai para o mesmo "
        "grupo.\n\n"
        f"**4.6 Padronização.** As {formatar_inteiro(len(COLUNAS_NUMERICAS))} variáveis "
        f"numéricas ({formatar_colunas(COLUNAS_NUMERICAS)}) são colocadas na mesma escala, "
        "com média 0 e desvio-padrão 1 calculados no treino. Sem isso, o km da rodovia, com "
        "valores muito maiores que os das outras, pesaria mais na Regressão Logística e no "
        "KNN. As árvores não dependem da escala.\n\n"
        "**4.7 Balanceamento das classes.** Como os acidentes fatais são minoria, a equipe "
        "testou, com a Regressão Logística, três formas de equilibrar as classes no treino: "
        "dar mais peso aos fatais, criar fatais sintéticos (*SMOTE*) e descartar parte dos "
        "não fatais (*undersampling*). Nenhuma superou o treino com a proporção real; o SMOTE "
        "chegou perto, praticamente empatado. O modelo final é treinado sem balanceamento: as "
        "probabilidades ficam na escala real de fatais, e o treino não inclui acidentes "
        "impossíveis, que o SMOTE cria ao misturar categorias (ADR 0009, balanceamento). O "
        "desbalanceamento continua tratado na métrica de otimização, na divisão dos *folds* "
        "e na escolha do limiar (etapas 6 e 7).\n\n"
        "**4.8 Divisão em treino e teste.** Antes da seleção de variáveis, os acidentes são "
        "sorteados em duas partes, treino e teste (ADR 0005, seleção estatística). O sorteio "
        f"usa uma semente fixa ({RANDOM_STATE}), para dar sempre o mesmo resultado, e é "
        "estratificado: as duas partes mantêm a mesma proporção de fatais. Todas as escolhas "
        "usam só o treino; o teste fica guardado para a avaliação final."
    )
    mostrar_adrs(ADR_PREPROCESSAMENTO, ADR_TRACADO, ADR_HORA, ADR_BALANCEAMENTO, ADR_SELECAO)

with st.expander("5. Modelagem", icon=":material/model_training:"):
    if not resultados:
        st.warning(
            "Os resultados dos modelos ainda não estão em `models/results/`.",
            icon=":material/hourglass_empty:",
        )
    else:
        st.metric(
            "Modelos comparados",
            formatar_inteiro(len(modelos_comparados)),
            help="Sem contar o baseline, que serve de referência.",
            border=True,
            width="content",
        )
    st.markdown(
        "A equipe comparou os modelos de classificação vistos na disciplina. Todos recebem os "
        "mesmos dados, com o mesmo pré-processamento, o que mantém a comparação justa "
        "(ADR 0006)."
    )
    st.markdown("\n".join(
        f"- **{NOMES_MODELOS.get(nome, nome)}:** "
        + (DESCRICOES_MODELOS.get(nome, "") if nome in resultados else "resultado ainda não "
           f"disponível em `models/results/{nome}.json`.")
        for nome in MODELOS_ESPERADOS
    ))
    mostrar_adrs(ADR_PREPROCESSAMENTO)

with st.expander("6. Otimização dos modelos", icon=":material/manage_search:"):
    coluna_metrica, coluna_folds = st.columns(2)
    coluna_metrica.metric(
        "Métrica de otimização",
        nome_metrica,
        help=f"`{METRICA_OTIMIZACAO}` no scikit-learn.",
        border=True,
    )
    coluna_folds.metric(
        "Validação cruzada",
        f"{formatar_inteiro(NUMERO_FOLDS)} folds",
        help="Estratificados: cada parte mantém a proporção de fatais.",
        border=True,
    )
    fatais_por_fold = (
        "" if numeros is None
        else f" Com {formatar_inteiro(NUMERO_FOLDS)} partes, cada uma tem cerca de "
        f"{formatar_inteiro(round(numeros['fatais_treino'] / NUMERO_FOLDS))} fatais, o "
        f"bastante para a nota não depender de poucos casos."
    )
    st.markdown(
        "Cada modelo tem ajustes que a equipe define antes do treino, os hiperparâmetros: "
        "por exemplo, quantos vizinhos o KNN consulta ou a profundidade máxima da árvore. O "
        "*Grid Search* testa todas as combinações de uma lista de valores e dá uma nota a "
        "cada uma.\n\n"
        f"A nota vem da validação cruzada: o treino é dividido em "
        f"{formatar_inteiro(NUMERO_FOLDS)} partes (*folds*) com a mesma proporção de fatais; "
        f"o modelo treina em {formatar_inteiro(NUMERO_FOLDS - 1)} delas e é avaliado na que "
        f"ficou de fora, até cada parte ser avaliada uma vez. O teste não participa."
        f"{fatais_por_fold}\n\n"
        f"A nota usada é a {nome_metrica} (área sob a curva de precisão e sensibilidade), "
        "que mede se o modelo coloca os acidentes fatais no topo da lista de risco e cai a "
        "cada alarme falso (ADR 0008). A equipe descartou a acurácia, que fica alta mesmo "
        "num modelo que nunca aponta um acidente fatal; a sensibilidade sozinha, que chega "
        "ao máximo se o modelo apontar todo acidente como fatal; e a AUROC, que quase não "
        "percebe os alarmes falsos quando os não fatais são a grande maioria. Um modelo sem "
        f"nenhuma informação tem {nome_metrica} igual à proporção de fatais: é o valor do "
        "*baseline* na tabela."
    )
    if resultados:
        linhas_tabela = [
            f"| {NOMES_MODELOS.get(nome, nome)} | "
            f"{formatar_decimal(resultado['metrica_cv_media'])} | "
            f"{formatar_decimal(resultado['metrica_cv_desvio'])} |"
            for nome, resultado in resultados.items()
        ]
        st.markdown(
            f"| Modelo | {nome_metrica} média | Desvio-padrão entre os folds |\n"
            "|---|---|---|\n" + "\n".join(linhas_tabela)
        )
        st.caption(
            f"Melhor combinação de cada modelo no Grid Search, avaliada nos "
            f"{formatar_inteiro(NUMERO_FOLDS)} folds do treino. Fonte: `models/results/`."
        )
    mostrar_adrs(ADR_METRICA)

with st.expander("7. Avaliação", icon=":material/fact_check:"):
    if avaliacao is None:
        st.warning(
            "A avaliação final ainda não está disponível: o arquivo "
            "`models/results/avaliacao_final.json` não foi encontrado.",
            icon=":material/hourglass_empty:",
        )
    else:
        coluna_limiar, coluna_teste = st.columns(2)
        coluna_limiar.metric(
            "Limiar de decisão",
            formatar_decimal(avaliacao["modelo_final"]["limiar"]),
            help="Probabilidade a partir da qual o sistema indica o suporte avançado.",
            border=True,
        )
        coluna_teste.metric(
            "Acidentes no teste",
            formatar_inteiro(avaliacao["amostras"]["teste"]["acidentes"]),
            help=f"{formatar_inteiro(avaliacao['amostras']['teste']['fatais'])} fatais.",
            border=True,
        )
    st.markdown(
        f"**Escolha do modelo final** (ADR 0010). Vence a maior {nome_metrica} média na "
        "validação cruzada, mas, entre os modelos a menos de um desvio-padrão do melhor, "
        "fica o mais simples de explicar: uma diferença menor que a variação entre os *folds* "
        "não mostra que um modelo é melhor."
    )
    if avaliacao is not None:
        final = avaliacao["modelo_final"]["nome"]
        linha_final = f"- Modelo final: **{NOMES_MODELOS.get(final, final)}**"
        if final in resultados and modelos_comparados:
            melhor = max(modelos_comparados, key=lambda nome: resultados[nome]["metrica_cv_media"])
            media_final = formatar_decimal(resultados[final]["metrica_cv_media"])
            if melhor == final:
                linha_final += f", com a maior {nome_metrica} média ({media_final})."
            else:
                linha_final = (
                    f"- Maior {nome_metrica} média: **{NOMES_MODELOS.get(melhor, melhor)}** "
                    f"({formatar_decimal(resultados[melhor]['metrica_cv_media'])}).\n"
                    f"{linha_final} ({media_final}), a menos de um desvio-padrão e mais "
                    f"simples de explicar."
                )
        else:
            linha_final += "."
        st.markdown(linha_final)
    st.markdown(
        "**Limiar de decisão** (ADR 0008 e ADR 0010). O modelo devolve uma probabilidade, e "
        "o limiar é o valor a partir do qual o sistema indica a ambulância de suporte "
        "avançado. O limiar padrão, 0,5, não serve: como os fatais são poucos, quase nenhum "
        "acidente chega a essa probabilidade. A equipe escolheu o limiar que maximiza o F2, "
        "uma nota que combina sensibilidade (fatais encontrados) e precisão (alertas "
        "corretos), com mais peso para encontrar os fatais. O cálculo usou só o treino, com "
        "as previsões da validação cruzada. O peso maior para a sensibilidade é uma "
        "convenção, não um valor calculado a partir dos custos de cada erro.\n\n"
        "**Teste** (ADR 0010). Só depois dessas escolhas, todos os modelos foram avaliados "
        "uma única vez nos acidentes do teste, que nenhum deles tinha visto, com AUROC, "
        f"{nome_metrica}, sensibilidade, especificidade (não fatais corretamente "
        "descartados), precisão, F1, acurácia e matriz de confusão. Os acidentes de "
        "Pernambuco do teste foram avaliados à parte, com o mesmo modelo e o mesmo limiar "
        "(ADR 0003). Os resultados estão na página Resultados.\n\n"
        "**Limitações.** É um ano de dados com uma única divisão em treino e teste, e ainda "
        "não se verificou se as probabilidades correspondem às frequências reais de fatais. "
        "A decisão continua com o médico regulador: o sistema só apoia."
    )
    mostrar_adrs(ADR_MODELO_FINAL, ADR_METRICA, ADR_PERNAMBUCO)
