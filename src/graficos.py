"""Funções reutilizáveis para gráficos categóricos contra o alvo fatal."""

import logging
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

from src.config import PASTA_FIGURAS

LOGGER = logging.getLogger(__name__)

LIMIAR_CATEGORIA_RARA = 0.01
MAX_CATEGORIAS_EXIBIDAS = 10
TOTAL_MINIMO_COMENTARIO = 100
DPI_FIGURA = 150
ROTULO_NAO_INFORMADO = "Não informado"
ROTULO_OUTROS = "Outros"
ROTULOS_AUSENTES_DISFARCADOS = frozenset({"Ignorado", "Não Informado"})
COLUNA_ALVO = "alvo_fatal"


def formatar_milhar(valor: float | int) -> str:
    """Formata uma contagem com separador brasileiro de milhares."""
    return f"{valor:,.0f}".replace(",", ".")


def _validar_dados(
    df: pd.DataFrame,
    coluna: str,
    coluna_alvo: str = COLUNA_ALVO,
) -> None:
    """Valida entrada comum para agrupamento, cálculo e plotagem."""
    if df.empty:
        raise ValueError("O DataFrame não pode estar vazio.")
    if coluna not in df.columns:
        raise KeyError(f"Coluna inexistente no DataFrame: {coluna}")
    if coluna_alvo not in df.columns:
        raise KeyError(f"Coluna inexistente no DataFrame: {coluna_alvo}")

    alvo = pd.to_numeric(df[coluna_alvo], errors="coerce")
    if alvo.isna().any():
        raise ValueError(f"A coluna {coluna_alvo} não pode conter valores nulos.")
    if not alvo.isin([0, 1]).all():
        raise ValueError(f"A coluna {coluna_alvo} deve conter apenas 0 e 1.")


def agrupar_categorias_raras(
    df: pd.DataFrame,
    coluna: str,
    limiar_raras: float = LIMIAR_CATEGORIA_RARA,
    max_categorias: int = MAX_CATEGORIAS_EXIBIDAS,
    coluna_alvo: str = COLUNA_ALVO,
) -> pd.DataFrame:
    """Retorna cópia com nulos, raras e excesso de cardinalidade agrupados."""
    _validar_dados(df, coluna, coluna_alvo)
    if limiar_raras < 0 or limiar_raras > 1:
        raise ValueError("O limiar de categorias raras deve estar entre 0 e 1.")
    if max_categorias < 1:
        raise ValueError("O máximo de categorias exibidas deve ser positivo.")

    resultado = df.copy()
    categoria = resultado[coluna].astype("string")
    categoria_normalizada = categoria.str.strip().str.casefold()
    categoria = categoria.mask(categoria.isna(), ROTULO_NAO_INFORMADO)
    categoria = categoria.mask(
        categoria_normalizada.isin(
            {rotulo.strip().casefold() for rotulo in ROTULOS_AUSENTES_DISFARCADOS}
        ),
        ROTULO_NAO_INFORMADO,
    )

    contagens = categoria.value_counts(dropna=False)
    categorias_raras = contagens[
        (contagens / len(resultado) < limiar_raras)
        & ~contagens.index.isin([ROTULO_NAO_INFORMADO])
    ].index

    categorias_comuns = contagens.index.difference(
        categorias_raras,
        sort=False,
    ).difference([ROTULO_NAO_INFORMADO], sort=False)

    existe_nao_informado = ROTULO_NAO_INFORMADO in contagens.index
    vagas_comuns = max_categorias - 1
    if existe_nao_informado:
        vagas_comuns -= 1
    vagas_comuns = max(vagas_comuns, 0)
    categorias_comuns = list(
        contagens.reindex(categorias_comuns).nlargest(vagas_comuns).index
    )

    manter = set(categorias_comuns) | {ROTULO_NAO_INFORMADO}
    categoria = categoria.where(categoria.isin(manter), ROTULO_OUTROS)
    resultado[coluna] = categoria.astype("object")
    return resultado


def calcular_taxa_fatais_por_categoria(
    df: pd.DataFrame,
    coluna: str,
    coluna_alvo: str = COLUNA_ALVO,
) -> pd.DataFrame:
    """Calcula total, fatais e taxa percentual por categoria."""
    _validar_dados(df, coluna, coluna_alvo)

    alvo = pd.to_numeric(df[coluna_alvo], errors="raise")
    base = pd.DataFrame(
        {
            "categoria": df[coluna].fillna(ROTULO_NAO_INFORMADO).astype("object"),
            "alvo_fatal": alvo,
        }
    )
    resumo = (
        base.groupby("categoria", observed=True, dropna=False)["alvo_fatal"]
        .agg(total="size", fatais="sum")
        .reset_index()
    )
    resumo["taxa_percentual"] = 100 * resumo["fatais"] / resumo["total"]

    outros = resumo["categoria"].eq(ROTULO_OUTROS)
    resumo = pd.concat(
        [resumo.loc[~outros].sort_values("taxa_percentual", ascending=False),
         resumo.loc[outros]],
        ignore_index=True,
    )
    return resumo


def calcular_taxa_geral(df: pd.DataFrame, coluna_alvo: str = COLUNA_ALVO) -> float:
    """Calcula a taxa geral de fatais a partir dos dados."""
    if df.empty:
        raise ValueError("O DataFrame não pode estar vazio.")
    if coluna_alvo not in df.columns:
        raise KeyError(f"Coluna inexistente no DataFrame: {coluna_alvo}")

    alvo = pd.to_numeric(df[coluna_alvo], errors="coerce")
    if alvo.isna().any():
        raise ValueError(f"A coluna {coluna_alvo} não pode conter valores nulos.")
    if not alvo.isin([0, 1]).all():
        raise ValueError(f"A coluna {coluna_alvo} deve conter apenas 0 e 1.")
    return 100 * float(alvo.mean())


def plotar_taxa_fatais_por_categoria(
    resumo: pd.DataFrame,
    coluna: str,
    taxa_geral: float,
    ax=None,
):
    """Plota o resumo da taxa fatal e retorna a Figure e os Axes."""
    if resumo.empty:
        raise ValueError("O resumo não pode estar vazio.")

    if ax is None:
        fig, ax = plt.subplots(figsize=(11, 6))
    else:
        fig = ax.figure

    posicoes = range(len(resumo))
    barras = ax.bar(posicoes, resumo["taxa_percentual"], color="#4C78A8")
    referencia = ax.axhline(
        taxa_geral,
        color="#D62728",
        linestyle="--",
        linewidth=1.5,
        label=f"Taxa geral: {taxa_geral:.2f}%",
    )

    ax.set_xticks(list(posicoes), resumo["categoria"].astype(str), rotation=35, ha="right")
    ax.set_ylabel("Taxa de acidentes fatais (%)")
    ax.set_xlabel(coluna)
    ax.set_title(f"Taxa de fatais por categoria — {coluna}")
    ax.yaxis.set_major_formatter(lambda valor, _: f"{valor:.0f}%")
    ax.grid(axis="y", alpha=0.22)
    ax.legend(handles=[referencia], loc="upper right")

    altura_maxima = max(resumo["taxa_percentual"].max(), taxa_geral)
    ax.set_ylim(0, altura_maxima * 1.22 + 1)

    for barra, (_, linha) in zip(barras, resumo.iterrows()):
        ax.text(
            barra.get_x() + barra.get_width() / 2,
            barra.get_height(),
            f'n={formatar_milhar(int(linha["total"]))}'
            + f'\n{linha["taxa_percentual"]:.2f}%',
            ha="center",
            va="bottom",
            fontsize=9,
        )

    fig.tight_layout()
    return fig, ax


def gerar_nome_figura(coluna: str) -> str:
    """Gera o nome padronizado da figura para uma variável categórica."""
    nome_seguro = (
        coluna.strip().lower()
        .replace(" ", "_")
        .replace("-", "_")
    )
    return f"02c_taxa_fatais_{nome_seguro}.png"


def salvar_figura(
    fig,
    coluna: str,
    pasta: Path = PASTA_FIGURAS,
    dpi: int = DPI_FIGURA,
) -> Path:
    """Cria o diretório, salva a figura e fecha para liberar memória."""
    pasta.mkdir(parents=True, exist_ok=True)
    caminho = pasta / gerar_nome_figura(coluna)
    fig.savefig(caminho, dpi=dpi, bbox_inches="tight")
    LOGGER.info("Figura salva em %s", caminho)
    plt.close(fig)
    return caminho


def gerar_comentario_padrao(
    resumo: pd.DataFrame,
    taxa_geral: float,
    total_minimo: int = TOTAL_MINIMO_COMENTARIO,
) -> str:
    """Gera comentário curto sobre maior, menor, nulos e demais categorias."""
    if resumo.empty:
        return "Não há categorias suficientes para comparar padrões." 

    requisitos = {"categoria", "total", "fatais", "taxa_percentual"}
    if not requisitos.issubset(resumo.columns):
        raise ValueError("O resumo não contém as colunas esperadas.")
    if taxa_geral <= 0:
        raise ValueError("A taxa geral deve ser positiva.")

    excluidos = {ROTULO_NAO_INFORMADO, ROTULO_OUTROS}
    elegiveis = resumo.loc[
        ~resumo["categoria"].astype(str).isin(excluidos)
        & resumo["total"].ge(total_minimo)
    ]

    partes: list[str] = []
    if elegiveis.empty:
        partes.append(
            f"Não há categorias explícitas com pelo menos "
            f"{formatar_milhar(total_minimo)} acidentes."
        )
    else:
        maior = elegiveis.loc[elegiveis["taxa_percentual"].idxmax()] 
        menor = elegiveis.loc[elegiveis["taxa_percentual"].idxmin()] 
        razao_maior = maior["taxa_percentual"] / taxa_geral
        razao_menor = menor["taxa_percentual"] / taxa_geral
        partes.append(
            f"Maior taxa: `{maior['categoria']}`, {maior['taxa_percentual']:.2f}% "
            f"({formatar_milhar(maior['total'])} acidentes), "
            f"{razao_maior:.2f} vezes a taxa geral."
        )
        partes.append(
            f"Menor taxa: `{menor['categoria']}`, {menor['taxa_percentual']:.2f}% "
            f"({formatar_milhar(menor['total'])} acidentes), "
            f"{razao_menor:.2f} vezes a taxa geral."
        )

    nao_informado = resumo.loc[
        resumo["categoria"].astype(str).eq(ROTULO_NAO_INFORMADO)
    ]
    if not nao_informado.empty:
        linha = nao_informado.iloc[0]
        partes.append(
            f"`Não informado` reúne {formatar_milhar(linha['total'])} acidentes "
            f"e apresenta {linha['taxa_percentual']:.2f}%."
        )

    outros = resumo.loc[resumo["categoria"].astype(str).eq(ROTULO_OUTROS)]
    if not outros.empty:
        linha = outros.iloc[0]
        partes.append(
            f"`Outros` reúne {formatar_milhar(linha['total'])} acidentes "
            f"e apresenta {linha['taxa_percentual']:.2f}%."
        )

    criterio = (
        f"Critério: categorias explícitas com pelo menos "
        f"{formatar_milhar(total_minimo)} acidentes."
    )
    return "**Padrão observado:** " + " ".join(partes + [criterio])
