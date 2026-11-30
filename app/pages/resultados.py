"""Parte 4 da interface: resultados dos modelos no teste (#19) e no estudo de caso de PE (#20).

Todos os números vêm de ``models/results/avaliacao_final.json`` (notebook 05a) e
de ``models/results/estudo_caso_pe.json`` (notebook 05b); a importância das
variáveis é a figura do notebook 04c (#17). A página não recalcula nada.
"""

import json

import altair as alt
import pandas as pd
import streamlit as st

from src.config import PASTA_FIGURAS, PASTA_RESULTADOS

CAMINHO_AVALIACAO = PASTA_RESULTADOS / "avaliacao_final.json"
CAMINHO_ESTUDO_PE = PASTA_RESULTADOS / "estudo_caso_pe.json"
CAMINHO_IMPORTANCIAS = PASTA_FIGURAS / "04c_random_forest_importancias.png"
# Versão do formato dos dois JSON que a página sabe ler.
VERSAO_ESQUEMA = 2

NOMES_MODELOS = {
    "baseline": "Baseline",
    "regressao_logistica": "Regressão Logística",
    "arvore_decisao": "Árvore de Decisão",
    "knn": "KNN",
    "random_forest": "Random Forest",
}
# Cada modelo tem cor fixa; o seletor destaca pela espessura, sem trocar a cor.
CORES_MODELOS = {
    "regressao_logistica": "#257de0",
    "arvore_decisao": "#f47230",
    "knn": "#00b894",
    "random_forest": "#f2a600",
}
COR_REFERENCIA = "#888888"

# Métricas na ordem da tabela: rótulo, formato ("percentual" ou "nota") e explicação.
METRICAS = {
    "auroc": (
        "AUROC",
        "nota",
        "Chance de um acidente fatal receber risco maior que um não fatal. Não depende do "
        "limiar; um sorteio vale 0,5.",
    ),
    "auprc": (
        "AUPRC",
        "nota",
        "Precisão média em cada nível de sensibilidade. Não depende do limiar; um sorteio "
        "vale a proporção de fatais.",
    ),
    "sensibilidade": (
        "Sensibilidade",
        "percentual",
        "Dos acidentes fatais, quantos receberam a indicação de suporte avançado.",
    ),
    "especificidade": (
        "Especificidade",
        "percentual",
        "Dos acidentes não fatais, quantos ficaram corretamente com o suporte básico.",
    ),
    "precisao": (
        "Precisão",
        "percentual",
        "Das indicações de suporte avançado, quantas eram de acidentes fatais.",
    ),
    "f1": ("F1", "nota", "Combina precisão e sensibilidade com o mesmo peso."),
    "f2": (
        "F2",
        "nota",
        "Combina precisão e sensibilidade com mais peso na sensibilidade. Escolheu o limiar "
        "do modelo final.",
    ),
    "acuracia": (
        "Acurácia",
        "percentual",
        "Acertos entre todos os acidentes. Engana quando os fatais são poucos.",
    ),
    "fracao_sinalizada": (
        "Acidentes sinalizados",
        "percentual",
        "Proporção dos acidentes com indicação de suporte avançado.",
    ),
}
METRICAS_PE = {
    "prevalencia": ("Proporção de fatais", "percentual", "Acidentes com vítima fatal no recorte."),
    **METRICAS,
}
# Rótulos dos eixos do Altair com vírgula decimal.
EXPRESSAO_DECIMAL = "replace(format(datum.value, '.1f'), '.', ',')"
ORDEM_CLASSES = ["Não fatal", "Fatal"]


@st.cache_data(show_spinner=False)
def ler_json(caminho, versao_arquivo):
    """Lê um JSON de models/results/; ``versao_arquivo`` renova o cache quando o arquivo muda."""
    with open(caminho, encoding="utf-8") as arquivo:
        return json.load(arquivo)


def carregar_resultado(caminho):
    """Devolve o JSON ou ``None`` se o arquivo faltar ou estiver em outro formato."""
    try:
        resultado = ler_json(str(caminho), caminho.stat().st_mtime_ns)
    except (FileNotFoundError, json.JSONDecodeError):
        return None
    if resultado.get("versao_esquema") != VERSAO_ESQUEMA:
        return None
    return resultado


def formatar_inteiro(valor):
    """Formata um inteiro com ponto como separador de milhar: 14506 vira 14.506."""
    return f"{valor:,}".replace(",", ".")


def formatar_decimal(valor, casas=4):
    """Formata um número com vírgula decimal: 0.3119 vira 0,3119."""
    return f"{valor:.{casas}f}".replace(".", ",")


def formatar_percentual(proporcao, casas=2):
    """Formata uma proporção de 0 a 1 como percentual: 0.0718 vira 7,18%."""
    return formatar_decimal(proporcao * 100, casas) + "%"


def formatar_limiar(valor):
    """Formata o limiar com até 4 casas, sem zeros à direita: 0,0883 e 0,5."""
    return f"{valor:.4f}".rstrip("0").rstrip(".").replace(".", ",")


def formatar_metrica(chave, valor):
    """Formata a métrica como percentual ou como nota de 0 a 1, conforme METRICAS_PE."""
    if METRICAS_PE[chave][1] == "percentual":
        return formatar_percentual(valor)
    return formatar_decimal(valor)


def formatar_diferenca(chave, valor):
    """Formata uma diferença com sinal; nas métricas em percentual, em pontos percentuais."""
    sinal = "+" if valor > 0 else "−" if valor < 0 else ""
    if METRICAS_PE[chave][1] == "percentual":
        return f"{sinal}{formatar_decimal(abs(valor) * 100, 2)} p.p."
    return f"{sinal}{formatar_decimal(abs(valor))}"


def formatar_lista(itens):
    """Junta itens em português: "a", "a e b", "a, b e c"."""
    itens = list(itens)
    if len(itens) <= 1:
        return "".join(itens)
    return ", ".join(itens[:-1]) + " e " + itens[-1]


def nomear_modelo(nome):
    """Converte o nome interno do modelo no nome exibido."""
    return NOMES_MODELOS.get(nome, nome)


def calcular_proporcao(parte, total):
    """Divide sem erro quando o total é zero."""
    return parte / total if total else 0.0


def normalizar_matriz(matriz):
    """Lê a matriz com as chaves da #19 (vn, vp) ou da #20 (tn, tp)."""
    return {
        "vn": matriz["vn"] if "vn" in matriz else matriz["tn"],
        "fp": matriz["fp"],
        "fn": matriz["fn"],
        "vp": matriz["vp"] if "vp" in matriz else matriz["tp"],
    }


def montar_avaliacoes(avaliacao):
    """Lista as avaliações do teste: o modelo final no limiar escolhido e cada modelo a 0,5.

    Segue a ordem da tabela do ADR 0010: o modelo final primeiro, nos dois
    limiares, e os demais pela AUPRC do teste, da maior para a menor.
    """
    final = avaliacao["modelo_final"]
    padrao = avaliacao["teste_limiar_padrao"]
    avaliacoes = [{
        "modelo": final["nome"],
        "limiar": final["limiar"],
        "final": True,
        "metricas": final["teste_no_limiar"]["metricas"],
        "matriz": normalizar_matriz(final["teste_no_limiar"]["matriz_confusao"]),
    }]
    outros = sorted(
        padrao["modelos"].items(),
        key=lambda item: (item[0] != final["nome"], -item[1]["metricas"]["auprc"]),
    )
    for nome, resultado in outros:
        avaliacoes.append({
            "modelo": nome,
            "limiar": padrao["limiar"],
            "final": False,
            "metricas": resultado["metricas"],
            "matriz": normalizar_matriz(resultado["matriz_confusao"]),
        })
    return avaliacoes


def rotular_avaliacao(avaliacao):
    """Nome do modelo com o limiar, como aparece no seletor."""
    rotulo = f"{nomear_modelo(avaliacao['modelo'])}, limiar {formatar_limiar(avaliacao['limiar'])}"
    return rotulo + (" (modelo final)" if avaliacao["final"] else "")


def montar_tabela_comparativa(avaliacoes):
    """Monta a tabela de métricas do teste, já formatada no padrão brasileiro."""
    linhas = []
    for avaliacao in avaliacoes:
        nome = nomear_modelo(avaliacao["modelo"])
        linha = {
            "Modelo": f"{nome} (modelo final)" if avaliacao["final"] else nome,
            "Limiar": formatar_limiar(avaliacao["limiar"]),
        }
        for chave, (rotulo, _, _) in METRICAS.items():
            linha[rotulo] = formatar_metrica(chave, avaliacao["metricas"][chave])
        linhas.append(linha)
    return pd.DataFrame(linhas)


def configurar_colunas_metricas(metricas):
    """Configura as colunas de métricas com a explicação de cada uma ao passar o mouse."""
    return {
        rotulo: st.column_config.TextColumn(rotulo, help=ajuda, alignment="right")
        for rotulo, _, ajuda in metricas.values()
    }


def desenhar_matriz(matriz, titulo):
    """Desenha a matriz de confusão a partir das contagens salvas.

    A cor segue a proporção dentro de cada linha (desfecho real), que é o que
    se compara entre modelos; o texto traz a contagem e essa proporção.
    """
    celulas = {
        ("Não fatal", "Não fatal"): ("vn", "Verdadeiro negativo"),
        ("Não fatal", "Fatal"): ("fp", "Falso positivo: suporte avançado sem necessidade"),
        ("Fatal", "Não fatal"): ("fn", "Falso negativo: fatal com suporte básico"),
        ("Fatal", "Fatal"): ("vp", "Verdadeiro positivo"),
    }
    totais = {"Não fatal": matriz["vn"] + matriz["fp"], "Fatal": matriz["fn"] + matriz["vp"]}
    linhas = []
    for (real, previsto), (chave, descricao) in celulas.items():
        proporcao = calcular_proporcao(matriz[chave], totais[real])
        linhas.append({
            "real": real,
            "previsto": previsto,
            "celula": descricao,
            "contagem": formatar_inteiro(matriz[chave]),
            "proporcao": proporcao,
            "percentual": formatar_percentual(proporcao, 1),
            "rotulo": f"{formatar_inteiro(matriz[chave])}\n{formatar_percentual(proporcao, 1)}",
        })
    base = alt.Chart(pd.DataFrame(linhas)).encode(
        x=alt.X(
            "previsto:N",
            sort=ORDEM_CLASSES,
            title="Previsão do modelo",
            scale=alt.Scale(paddingInner=0.04),
            axis=alt.Axis(labelAngle=0, orient="top"),
        ),
        y=alt.Y(
            "real:N",
            sort=ORDEM_CLASSES,
            title="Desfecho real",
            scale=alt.Scale(paddingInner=0.04),
        ),
    )
    quadros = base.mark_rect(cornerRadius=4).encode(
        color=alt.Color("proporcao:Q", scale=alt.Scale(scheme="blues", domain=[0, 1]), legend=None),
        tooltip=[
            alt.Tooltip("celula:N", title="Célula"),
            alt.Tooltip("contagem:N", title="Acidentes"),
            alt.Tooltip("percentual:N", title="Da linha"),
        ],
    )
    textos = base.mark_text(lineBreak="\n", fontSize=16).encode(
        text="rotulo:N",
        color=alt.when(alt.datum.proporcao > 0.5)
        .then(alt.value("white"))
        .otherwise(alt.value("black")),
    )
    return (quadros + textos).properties(title=titulo, height=280)


def explicar_matriz(matriz):
    """Descreve as quatro células da matriz em linguagem simples."""
    fatais = matriz["vp"] + matriz["fn"]
    nao_fatais = matriz["vn"] + matriz["fp"]
    return "\n".join([
        f"- **{formatar_inteiro(matriz['vp'])}** dos {formatar_inteiro(fatais)} acidentes fatais "
        f"receberam a indicação de suporte avançado "
        f"({formatar_percentual(calcular_proporcao(matriz['vp'], fatais), 1)}): os "
        f"**verdadeiros positivos**.",
        f"- **{formatar_inteiro(matriz['fn'])}** fatais ficaram abaixo do limiar "
        f"({formatar_percentual(calcular_proporcao(matriz['fn'], fatais), 1)}): os "
        f"**falsos negativos**, vítimas graves que receberiam o suporte básico.",
        f"- **{formatar_inteiro(matriz['fp'])}** dos {formatar_inteiro(nao_fatais)} não fatais "
        f"receberam a indicação de suporte avançado "
        f"({formatar_percentual(calcular_proporcao(matriz['fp'], nao_fatais), 1)}): os "
        f"**falsos positivos**, ambulâncias avançadas enviadas sem necessidade.",
        f"- **{formatar_inteiro(matriz['vn'])}** não fatais ficaram corretamente com o suporte "
        f"básico ({formatar_percentual(calcular_proporcao(matriz['vn'], nao_fatais), 1)}): os "
        f"**verdadeiros negativos**.",
    ])


def montar_pontos_curvas(curvas):
    """Converte os pontos das curvas do JSON numa tabela longa, um modelo por bloco."""
    grade = curvas["grade"]
    linhas = []
    for nome, pontos in curvas.items():
        if not isinstance(pontos, dict):
            continue
        for x, roc, pr in zip(
            grade,
            pontos["roc_sensibilidade_por_taxa_falsos_positivos"],
            pontos["precisao_por_sensibilidade"],
        ):
            linhas.append({"modelo": nome, "x": x, "roc": roc, "pr": pr})
    return pd.DataFrame(linhas)


def desenhar_curva(pontos, coluna, metrica, eixos, referencia, metricas_modelos, avaliacao):
    """Desenha a curva ROC (``coluna="roc"``) ou a de precisão e sensibilidade (``"pr"``).

    O modelo do seletor fica em destaque, e o ponto marca o limiar escolhido no
    seletor, quando o modelo indica suporte avançado para algum acidente.
    """
    titulo_x, titulo_y = eixos
    if coluna == "pr":
        # Com sensibilidade 0 nenhum fatal foi encontrado e a precisão não tem
        # definição; na grade do JSON esse ponto vale 0 ou 1 e desenha um pico.
        pontos = pontos[pontos["x"] > 0]
    modelos = list(dict.fromkeys(pontos["modelo"]))
    rotulos = {
        nome: f"{nomear_modelo(nome)} ({METRICAS[metrica][0]} "
        f"{formatar_decimal(metricas_modelos[nome][metrica])})"
        for nome in modelos
    }
    selecionado = avaliacao["modelo"] if avaliacao["modelo"] in modelos else None
    dados = pontos.assign(
        serie=pontos["modelo"].map(rotulos),
        destaque=pontos["modelo"].map(lambda nome: "sim" if nome == selecionado else "não"),
        texto_x=pontos["x"].map(lambda valor: formatar_percentual(valor, 0)),
        texto_y=pontos[coluna].map(lambda valor: formatar_percentual(valor, 1)),
    )
    escala_x = alt.Scale(domain=[0, 1], nice=False)
    escala_y = alt.Scale(domain=[0, 1], nice=False)
    eixo_x = alt.X("x:Q", title=titulo_x, scale=escala_x, axis=alt.Axis(labelExpr=EXPRESSAO_DECIMAL))
    eixo_y = alt.Y(
        f"{coluna}:Q", title=titulo_y, scale=escala_y, axis=alt.Axis(labelExpr=EXPRESSAO_DECIMAL)
    )
    cor = alt.Color(
        "serie:N",
        scale=alt.Scale(
            domain=[rotulos[nome] for nome in modelos],
            range=[CORES_MODELOS.get(nome, COR_REFERENCIA) for nome in modelos],
        ),
        legend=alt.Legend(title=None, orient="bottom", columns=1, labelLimit=400),
    )
    linha_referencia = alt.Chart(referencia).mark_line(
        color=COR_REFERENCIA, strokeDash=[6, 4], strokeWidth=1.5
    ).encode(x=alt.X("x:Q", scale=escala_x), y=alt.Y("y:Q", scale=escala_y))
    linhas = alt.Chart(dados).mark_line().encode(
        x=eixo_x,
        y=eixo_y,
        color=cor,
        strokeWidth=alt.StrokeWidth(
            "destaque:N", scale=alt.Scale(domain=["sim", "não"], range=[3.5, 1.8]), legend=None
        ),
        opacity=alt.Opacity(
            "destaque:N",
            scale=alt.Scale(domain=["sim", "não"], range=[1, 0.45 if selecionado else 1]),
            legend=None,
        ),
    )
    alvos = alt.Chart(dados).mark_circle(size=90, opacity=0).encode(
        x=eixo_x,
        y=eixo_y,
        tooltip=[
            alt.Tooltip("serie:N", title="Modelo"),
            alt.Tooltip("texto_x:N", title=titulo_x),
            alt.Tooltip("texto_y:N", title=titulo_y),
        ],
    )
    camadas = [linha_referencia, linhas, alvos]
    metricas = avaliacao["metricas"]
    if selecionado and metricas["fracao_sinalizada"] > 0:
        if coluna == "roc":
            x, y = 1 - metricas["especificidade"], metricas["sensibilidade"]
        else:
            x, y = metricas["sensibilidade"], metricas["precisao"]
        ponto = pd.DataFrame([{
            "x": x,
            coluna: y,
            "limiar": formatar_limiar(avaliacao["limiar"]),
            "texto_x": formatar_percentual(x, 1),
            "texto_y": formatar_percentual(y, 1),
        }])
        camadas.append(
            alt.Chart(ponto).mark_point(
                filled=True, size=140, color=CORES_MODELOS.get(selecionado, COR_REFERENCIA),
                stroke="white", strokeWidth=1.5, opacity=1,
            ).encode(
                x=eixo_x,
                y=eixo_y,
                tooltip=[
                    alt.Tooltip("limiar:N", title="Limiar"),
                    alt.Tooltip("texto_x:N", title=titulo_x),
                    alt.Tooltip("texto_y:N", title=titulo_y),
                ],
            )
        )
    return alt.layer(*camadas).properties(height=380)


def montar_tabela_pe(estudo):
    """Monta a tabela de PE contra o teste nacional, com os intervalos de confiança do 05b."""
    intervalos = estudo["intervalos_confianca"]["metricas"]
    linhas = []
    for chave, (rotulo, _, _) in METRICAS_PE.items():
        if chave not in intervalos:
            continue
        ic = intervalos[chave]
        linhas.append({
            "Métrica": rotulo,
            "Pernambuco": f"{formatar_metrica(chave, ic['pe'])} "
            f"({formatar_metrica(chave, ic['pe_inferior'])} a "
            f"{formatar_metrica(chave, ic['pe_superior'])})",
            "Brasil (teste)": f"{formatar_metrica(chave, ic['nacional'])} "
            f"({formatar_metrica(chave, ic['nacional_inferior'])} a "
            f"{formatar_metrica(chave, ic['nacional_superior'])})",
            "Diferença PE − resto do país": f"{formatar_diferenca(chave, ic['diferenca_pe_sem_pe'])} "
            f"({formatar_diferenca(chave, ic['diferenca_inferior'])} a "
            f"{formatar_diferenca(chave, ic['diferenca_superior'])})",
            "Diferença além do acaso?": "Sim" if ic["distingue_do_acaso"] else "Não",
        })
    return pd.DataFrame(linhas)


def exibir_estudo_pe(estudo):
    """Seção do estudo de caso de Pernambuco, com o aviso sobre o tamanho da amostra."""
    matrizes = {nome: normalizar_matriz(matriz) for nome, matriz in estudo["matriz_confusao"].items()}
    matriz_pe = matrizes["pernambuco"]
    acidentes_pe = sum(matriz_pe.values())
    fatais_pe = matriz_pe["fn"] + matriz_pe["vp"]
    acidentes_sem_pe = sum(matrizes["teste_sem_pe"].values())
    base_pe = estudo["amostras"]["PE na base"]
    base_nacional = estudo["amostras"]["Base nacional"]
    metricas = estudo["metricas"]
    intervalos = estudo["intervalos_confianca"]
    razoes = [ic["razao_larguras"] for ic in intervalos["metricas"].values()]

    st.markdown(
        f"Pernambuco é o estudo de caso do projeto (ADR 0003). Na base, são "
        f"{formatar_inteiro(base_pe['acidentes'])} acidentes em rodovias federais do estado, "
        f"com {formatar_decimal(base_pe['taxa_fatais_pct'], 2)}% de fatais, contra "
        f"{formatar_decimal(base_nacional['taxa_fatais_pct'], 2)}% no Brasil. O modelo aprendeu "
        f"com o país inteiro; aqui, o mesmo modelo e o mesmo limiar "
        f"({formatar_limiar(estudo['modelo']['limiar'])}) são avaliados só nos acidentes de PE "
        f"que ficaram no teste."
    )
    st.warning(
        f"O teste tem só {formatar_inteiro(acidentes_pe)} acidentes de PE, "
        f"{formatar_inteiro(fatais_pe)} deles fatais. Cada fatal a mais ou a menos muda a "
        f"sensibilidade em {formatar_decimal(100 / fatais_pe, 1)} pontos percentuais, e os "
        f"intervalos de confiança de PE são de {formatar_decimal(min(razoes), 1)} a "
        f"{formatar_decimal(max(razoes), 1)} vezes mais largos que os nacionais. Compare as "
        f"faixas entre parênteses, não só os valores.",
        title="Amostra pequena",
        icon=":material/warning:",
    )

    coluna_acidentes, coluna_fatais, coluna_proporcao = st.columns(3)
    coluna_acidentes.metric("Acidentes de PE no teste", formatar_inteiro(acidentes_pe), border=True)
    coluna_fatais.metric("Fatais", formatar_inteiro(fatais_pe), border=True)
    coluna_proporcao.metric(
        "Proporção de fatais",
        formatar_percentual(metricas["pernambuco"]["prevalencia"]),
        help=f"No teste nacional: {formatar_percentual(metricas['nacional']['prevalencia'])}.",
        border=True,
    )

    st.dataframe(
        montar_tabela_pe(estudo),
        hide_index=True,
        width="stretch",
        column_config={
            "Métrica": st.column_config.TextColumn("Métrica", pinned=True),
            "Diferença PE − resto do país": st.column_config.TextColumn(
                "Diferença PE − resto do país",
                help=f"PE contra os {formatar_inteiro(acidentes_sem_pe)} acidentes do teste de "
                f"fora de PE, porque o teste nacional inclui os de PE.",
            ),
            "Diferença além do acaso?": st.column_config.TextColumn(
                "Diferença além do acaso?",
                help="Sim quando o intervalo da diferença não contém o zero.",
            ),
        },
    )
    st.caption(
        f"Entre parênteses, o intervalo de confiança de "
        f"{formatar_percentual(intervalos['nivel'], 0)}: a faixa em que o valor provavelmente "
        f"está. Proporções pelo intervalo de Wilson e diferenças pelo método de Newcombe; "
        f"AUROC, AUPRC e F1 por *bootstrap*, com "
        f"{formatar_inteiro(intervalos['n_reamostragens'])} reamostragens. Fonte: "
        f"`models/results/estudo_caso_pe.json`, gerado pelo notebook 05b (#20)."
    )

    st.markdown(
        f"**A AUPRC parte da proporção de fatais**, que é maior em PE. Em PE, ela é "
        f"{formatar_decimal(metricas['pernambuco']['auprc_sobre_prevalencia'], 2)} vezes a "
        f"proporção de fatais do estado; no Brasil, "
        f"{formatar_decimal(metricas['nacional']['auprc_sobre_prevalencia'], 2)} vezes.\n\n"
        f"**A precisão também depende dessa proporção.** Só por ela, mantidas a sensibilidade e "
        f"a especificidade nacionais, a precisão em PE seria de "
        f"{formatar_percentual(estudo['precisao_pe_com_sensibilidade_especificidade_nacionais'])}. "
        f"A observada foi {formatar_percentual(metricas['pernambuco']['precisao'])}."
    )

    coluna_pe, coluna_nacional = st.columns(2)
    coluna_pe.altair_chart(
        desenhar_matriz(matriz_pe, "Pernambuco (teste)"), width="stretch"
    )
    coluna_nacional.altair_chart(
        desenhar_matriz(matrizes["nacional"], "Brasil (teste)"), width="stretch"
    )


# O layout largo dá espaço à tabela de nove métricas e às curvas lado a lado;
# app.py volta ao centrado nas demais páginas a cada execução.
st.set_page_config(layout="wide")

st.title("Resultados")

avaliacao = carregar_resultado(CAMINHO_AVALIACAO)
if avaliacao is None:
    st.error(
        "Os resultados da avaliação não estão disponíveis: o arquivo "
        "`models/results/avaliacao_final.json` não foi encontrado ou não está no formato "
        "esperado. Ele é gerado pelo notebook 05a (#19).",
        icon=":material/error:",
    )
    st.stop()

amostras = avaliacao["amostras"]
teste = amostras["teste"]
total_base = amostras["treino"]["acidentes"] + teste["acidentes"]
final = avaliacao["modelo_final"]
metricas_final = final["teste_no_limiar"]["metricas"]
matriz_final = normalizar_matriz(final["teste_no_limiar"]["matriz_confusao"])
modelos_padrao = avaliacao["teste_limiar_padrao"]["modelos"]
avaliacoes = montar_avaliacoes(avaliacao)

st.markdown(
    f"Esta página mostra como cada modelo se saiu no **teste**: "
    f"{formatar_inteiro(teste['acidentes'])} acidentes "
    f"({formatar_percentual(teste['acidentes'] / total_base, 0)} da base) que ficaram guardados "
    f"e não participaram de nenhuma escolha. Deles, {formatar_inteiro(teste['fatais'])} tiveram "
    f"vítima fatal ({formatar_percentual(teste['prevalencia'])})."
)

st.header("O modelo final no teste")
st.markdown(
    f"O modelo escolhido foi a **{nomear_modelo(final['nome'])}**, com limiar de decisão "
    f"{formatar_limiar(final['limiar'])}: quando a probabilidade estimada de vítima fatal chega "
    f"a esse valor, o sistema indica a ambulância de suporte avançado."
)
coluna_sensibilidade, coluna_precisao, coluna_sinalizados, coluna_auprc = st.columns(4)
coluna_sensibilidade.metric(
    "Fatais identificados",
    formatar_percentual(metricas_final["sensibilidade"]),
    help=f"Sensibilidade: {formatar_inteiro(matriz_final['vp'])} dos "
    f"{formatar_inteiro(teste['fatais'])} acidentes fatais do teste.",
    border=True,
)
coluna_precisao.metric(
    "Indicações corretas",
    formatar_percentual(metricas_final["precisao"]),
    help=f"Precisão: {formatar_inteiro(matriz_final['vp'])} das "
    f"{formatar_inteiro(matriz_final['vp'] + matriz_final['fp'])} indicações de suporte "
    f"avançado eram de acidentes fatais.",
    border=True,
)
coluna_sinalizados.metric(
    "Acidentes sinalizados",
    formatar_percentual(metricas_final["fracao_sinalizada"]),
    help="Proporção dos acidentes do teste com indicação de suporte avançado.",
    border=True,
)
coluna_auprc.metric(
    "AUPRC",
    formatar_decimal(metricas_final["auprc"]),
    help=f"{formatar_decimal(metricas_final['auprc'] / teste['prevalencia'], 1)} vezes a de um "
    f"sorteio, que é a proporção de fatais ({formatar_decimal(teste['prevalencia'])}).",
    border=True,
)
st.markdown(
    f"Para cada acidente fatal identificado, o modelo indica cerca de "
    f"{formatar_decimal(matriz_final['fp'] / matriz_final['vp'], 1)} ambulâncias avançadas sem "
    f"necessidade. E {formatar_inteiro(matriz_final['fn'])} dos "
    f"{formatar_inteiro(teste['fatais'])} fatais "
    f"({formatar_percentual(matriz_final['fn'] / teste['fatais'], 1)}) ficam abaixo do limiar e "
    f"receberiam a indicação de suporte básico. Baixar o limiar encontraria mais fatais, mas "
    f"sinalizaria mais acidentes sem necessidade; o limiar escolhido equilibra os dois lados "
    f"(ADR 0010)."
)

st.header("Comparação entre os modelos")
st.markdown(
    "A tabela traz todos os modelos testados e o *baseline*, um modelo de referência que "
    "responde sempre \"não fatal\". Passe o mouse sobre o nome de cada coluna para ver o que "
    "ela mede."
)
st.dataframe(
    montar_tabela_comparativa(avaliacoes),
    hide_index=True,
    width="stretch",
    column_config={
        "Modelo": st.column_config.TextColumn("Modelo", pinned=True),
        "Limiar": st.column_config.TextColumn(
            "Limiar",
            help="Probabilidade a partir da qual o modelo indica suporte avançado.",
            alignment="right",
        ),
        **configurar_colunas_metricas(METRICAS),
    },
)
auprc_modelos = [
    resultado["metricas"]["auprc"] for nome, resultado in modelos_padrao.items()
    if nome != "baseline"
]
sem_indicacao = [
    nomear_modelo(nome) for nome, resultado in modelos_padrao.items()
    if nome != "baseline" and resultado["metricas"]["fracao_sinalizada"] == 0
]
limiar_padrao = formatar_limiar(avaliacao["teste_limiar_padrao"]["limiar"])
explicacao_limiar = (
    f"No limiar padrão, {limiar_padrao}, {formatar_lista(sem_indicacao)} não indicam suporte "
    f"avançado para nenhum acidente: com {formatar_percentual(teste['prevalencia'])} de fatais, "
    f"quase nenhuma probabilidade chega a {limiar_padrao}. "
    if sem_indicacao else ""
)
linhas_explicacao = [
    f"- **AUROC e AUPRC não dependem do limiar.** Medem se o modelo coloca os acidentes "
    f"fatais no topo da lista de risco. A AUPRC dos modelos vai de "
    f"{formatar_decimal(min(auprc_modelos))} a {formatar_decimal(max(auprc_modelos))}.",
    f"- **As outras métricas dependem do limiar.** {explicacao_limiar}Por isso o modelo final "
    f"usa um limiar próprio, escolhido só com o treino; os demais modelos aparecem no limiar "
    f"padrão (ADR 0010).",
]
if "baseline" in modelos_padrao:
    baseline = modelos_padrao["baseline"]["metricas"]
    linhas_explicacao[0] += (
        f" O *baseline* fica em {formatar_decimal(baseline['auprc'])}, a proporção de fatais."
    )
    linhas_explicacao.append(
        f"- **A acurácia engana:** o *baseline* acerta "
        f"{formatar_percentual(baseline['acuracia'])} sem encontrar nenhum acidente fatal."
    )
linhas_explicacao.append(
    "- **O modelo final foi escolhido antes do teste**, pela validação cruzada no treino. A "
    "página Metodologia explica o critério."
)
st.markdown("\n".join(linhas_explicacao))
st.caption(
    "Sensibilidade, especificidade, precisão, acurácia e acidentes sinalizados em percentual; "
    "AUROC, AUPRC, F1 e F2 de 0 a 1. Fonte: `models/results/avaliacao_final.json`, gerado "
    "pelo notebook 05a (#19)."
)

st.header("Matriz de confusão e curvas de cada modelo")
opcoes = {rotular_avaliacao(item): item for item in avaliacoes}
rotulo_escolhido = st.selectbox("Escolha o modelo e o limiar", list(opcoes))
selecionada = opcoes[rotulo_escolhido]

st.subheader("Matriz de confusão")
coluna_matriz, coluna_explicacao = st.columns([2, 3])
coluna_matriz.altair_chart(
    desenhar_matriz(selecionada["matriz"], rotulo_escolhido), width="stretch"
)
with coluna_explicacao:
    st.markdown(
        "A matriz cruza o desfecho real de cada acidente do teste com a previsão do modelo. "
        "Prever \"fatal\" significa indicar a ambulância de suporte avançado. A cor mostra a "
        "proporção dentro de cada linha."
    )
    st.markdown(explicar_matriz(selecionada["matriz"]))
    if selecionada["metricas"]["fracao_sinalizada"] == 0:
        st.info(
            "Neste limiar, o modelo não indica suporte avançado para nenhum acidente. A "
            "precisão fica sem definição e aparece como 0 na tabela.",
            icon=":material/info:",
        )

st.subheader("Curva ROC e curva de precisão e sensibilidade")
st.markdown(
    "Cada ponto das curvas é um limiar diferente. O modelo escolhido no seletor aparece em "
    "destaque, e o ponto marca o limiar dele.\n\n"
    "- **Curva ROC:** quantos fatais o modelo encontra (sensibilidade) para cada proporção de "
    "não fatais apontados por engano. Quanto mais perto do canto superior esquerdo, melhor; "
    "a diagonal tracejada é um sorteio.\n"
    "- **Curva de precisão e sensibilidade** (*precision-recall*): para cada proporção de "
    "fatais encontrados, quantas indicações de suporte avançado estavam certas. A linha "
    f"tracejada é o que um sorteio acertaria, a proporção de fatais "
    f"({formatar_percentual(avaliacao['curvas_teste']['prevalencia_teste'])})."
)
pontos_curvas = montar_pontos_curvas(avaliacao["curvas_teste"])
metricas_padrao = {nome: resultado["metricas"] for nome, resultado in modelos_padrao.items()}
prevalencia = avaliacao["curvas_teste"]["prevalencia_teste"]
coluna_roc, coluna_pr = st.columns(2)
coluna_roc.altair_chart(
    desenhar_curva(
        pontos_curvas,
        "roc",
        "auroc",
        ("Taxa de falsos positivos", "Sensibilidade"),
        pd.DataFrame({"x": [0, 1], "y": [0, 1]}),
        metricas_padrao,
        selecionada,
    ).properties(title="Curva ROC"),
    width="stretch",
)
coluna_pr.altair_chart(
    desenhar_curva(
        pontos_curvas,
        "pr",
        "auprc",
        ("Sensibilidade", "Precisão"),
        pd.DataFrame({"x": [0, 1], "y": [prevalencia, prevalencia]}),
        metricas_padrao,
        selecionada,
    ).properties(title="Curva de precisão e sensibilidade"),
    width="stretch",
)
st.caption(
    f"Curvas do teste guardadas em {formatar_inteiro(len(avaliacao['curvas_teste']['grade']))} "
    "pontos por modelo; a AUROC e a AUPRC da legenda vêm das métricas, não da área desses "
    "pontos. A curva de precisão e sensibilidade começa depois do zero, onde a precisão não "
    "tem definição. O *baseline* não tem curva própria: é a linha tracejada."
)

st.header("Importância das variáveis")
coluna_figura, coluna_leitura = st.columns([3, 2])
if CAMINHO_IMPORTANCIAS.is_file():
    coluna_figura.image(str(CAMINHO_IMPORTANCIAS), width="stretch")
else:
    coluna_figura.info(
        "A figura `docs/figures/04c_random_forest_importancias.png` não foi encontrada. Ela é "
        "gerada pelo notebook 04c (#17).",
        icon=":material/image_not_supported:",
    )
coluna_leitura.markdown(
    "A figura vem do *Random Forest* da #17, um conjunto de muitas árvores de decisão, e não "
    "do modelo final. Cada barra mostra quanto uma coluna ajudou as árvores a separar os "
    "acidentes fatais dos não fatais, somando todas as divisões em que ela foi usada.\n\n"
    "**Como ler os nomes.** Depois do pré-processamento, cada categoria vira uma coluna "
    "própria: `categoricas__tipo_acidente_<valor>` é o tipo de acidente com aquele valor, "
    "`numericas__` marca as colunas numéricas, como pessoas e veículos, e "
    "`infrequent_sklearn` reúne as categorias raras.\n\n"
    "**Cuidados.** A importância mostra o que o modelo usou, não o que causa a morte no "
    "acidente. E essa medida tende a favorecer as colunas numéricas, que têm muitos valores "
    "possíveis."
)

st.header("Estudo de caso: Pernambuco")
estudo = carregar_resultado(CAMINHO_ESTUDO_PE)
if estudo is None:
    st.info(
        "Os resultados de Pernambuco não estão disponíveis: o arquivo "
        "`models/results/estudo_caso_pe.json` não foi encontrado ou não está no formato "
        "esperado. Ele é gerado pelo notebook 05b (#20).",
        icon=":material/hourglass_empty:",
    )
else:
    exibir_estudo_pe(estudo)

st.header("Limites dos resultados")
st.markdown(
    "- Os números do teste usam os dados apurados pela PRF. No chamado, parte deles, como o "
    "número de pessoas e de veículos, é uma estimativa de quem liga, e o desempenho no uso "
    "real tende a ser menor (ADR 0004).\n"
    "- A probabilidade do modelo serve para ordenar os acidentes pelo risco. Ainda não se "
    "verificou se, entre os acidentes com probabilidade de 30%, cerca de 30% são de fato "
    "fatais (ADR 0010).\n"
    "- São um ano de dados e uma única divisão entre treino e teste."
)
st.warning(
    "A escolha da ambulância é decisão exclusiva do médico regulador (Lei nº 12.842/2013). O "
    "sistema apoia essa decisão e não a substitui.",
    title="O sistema apoia, não decide",
    icon=":material/medical_services:",
)
