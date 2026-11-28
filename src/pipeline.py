"""Funções de transformação determinísticas do pipeline de dados."""

import logging
import re
import unicodedata

import pandas as pd


LOGGER = logging.getLogger(__name__)
INDICADOR_ZERO = 0
INDICADOR_UM = 1

FORMATO_HORARIO = "%H:%M:%S"
FORMATO_DATA = "%Y-%m-%d"
SEPARADOR_TRACADO = ";"
COLUNA_HORARIO = "horario"
COLUNA_DATA = "data_inversa"
COLUNA_DIA_SEMANA = "dia_semana"
COLUNA_TRACADO = "tracado_via"

DIAS_FIM_SEMANA = ("sabado", "domingo")
DIAS_SEMANA_ESPERADOS = (
    "segunda-feira",
    "terca-feira",
    "quarta-feira",
    "quinta-feira",
    "sexta-feira",
    "sabado",
    "domingo",
)

TRACADO_VALORES_CONHECIDOS = (
    "Aclive",
    "Curva",
    "Declive",
    "Desvio Temporário",
    "Em Obras",
    "Interseção de Vias",
    "Ponte",
    "Reta",
    "Retorno Regulamentado",
    "Rotatória",
    "Túnel",
    "Viaduto",
)
TRACADO_VALORES_RAROS = (
    "Desvio Temporário",
    "Túnel",
)
TRACADO_VALORES_COMUNS = tuple(
    valor for valor in TRACADO_VALORES_CONHECIDOS
    if valor not in TRACADO_VALORES_RAROS
)


def _ascii_sem_acentos(texto: str) -> str:
    """Normaliza um texto para representação ASCII em minúsculas.

    Args:
        texto: Texto original a normalizar.

    Returns:
        Texto em minúsculas sem acentos ou caracteres não ASCII.

    Raises:
        Nenhum.
    """
    normalizado = unicodedata.normalize("NFKD", texto)
    sem_acentos = "".join(
        caractere for caractere in normalizado
        if not unicodedata.combining(caractere)
    )
    return sem_acentos.encode("ascii", "ignore").decode("ascii")


def _normalizar_nome(valor: str) -> str:
    """Converte um valor em nome de coluna snake_case sem acentos.

    Args:
        valor: Valor individual de tracado_via.

    Returns:
        Nome normalizado em ASCII e separado por sublinhados.

    Raises:
        Nenhum.
    """
    texto = _ascii_sem_acentos(valor.strip().lower())
    texto = re.sub(r"[^a-z0-9]+", "_", texto)
    return texto.strip("_")


COLUNAS_TRACADO = tuple(
    "tracado_" + _normalizar_nome(valor)
    for valor in TRACADO_VALORES_COMUNS
) + ("tracado_outros",)


def _validar_dataframe(df: pd.DataFrame, colunas: tuple[str, ...]) -> None:
    """Valida que o DataFrame existe, não está vazio e possui as colunas.

    Args:
        df: DataFrame recebido pela função pública.
        colunas: Sequência das colunas obrigatórias.

    Returns:
        None.

    Raises:
        TypeError: Se df não for um pandas.DataFrame.
        ValueError: Se df estiver vazio.
        KeyError: Se alguma coluna obrigatória estiver ausente.
    """
    if not isinstance(df, pd.DataFrame):
        raise TypeError("df deve ser um pandas.DataFrame.")
    if df.empty:
        raise ValueError("DataFrame vazio: informe pelo menos uma linha.")
    faltantes = [coluna for coluna in colunas if coluna not in df.columns]
    if faltantes:
        raise KeyError(
            "Colunas obrigatórias ausentes: " + ", ".join(faltantes)
        )


def _normalizar_dias_semana(series: pd.Series) -> pd.Series:
    """Normaliza dias da semana por operações vetorizadas de texto.

    Args:
        series: Série com os valores originais de dia_semana.

    Returns:
        Série normalizada em minúsculas, sem espaços externos e sem acentos.

    Raises:
        Nenhum.
    """
    texto = series.astype("string").str.strip().str.lower()
    texto = texto.str.normalize("NFD").str.replace(
        r"[\u0300-\u036f]", "", regex=True
    )
    return texto


COLUNAS_SAIDA_TEMPORAIS = ("hora", "mes", "fim_de_semana")


def criar_features_temporais(df: pd.DataFrame) -> pd.DataFrame:
    """Cria features temporais compactas a partir das colunas originais.

    Args:
        df: DataFrame que contém ``horario``, ``data_inversa`` e ``dia_semana``.

    Returns:
        Cópia do DataFrame com ``hora``, ``mes`` e ``fim_de_semana``.

    Raises:
        KeyError: Se uma coluna obrigatória estiver ausente.
        ValueError: Se o DataFrame estiver vazio, houver ausência ou formato inválido,
            ou ``dia_semana`` tiver valor desconhecido.
        TypeError: Se ``df`` não for um pandas.DataFrame.
    """
    _validar_dataframe(
        df,
        (COLUNA_HORARIO, COLUNA_DATA, COLUNA_DIA_SEMANA),
    )

    colunas_existentes = [
        coluna for coluna in COLUNAS_SAIDA_TEMPORAIS if coluna in df.columns
    ]
    if colunas_existentes:
        raise ValueError(
            "Colunas de saída já existem e não serão sobrescritas: "
            + ", ".join(colunas_existentes)
        )

    horario = df[COLUNA_HORARIO].astype("string")
    if horario.isna().any():
        raise ValueError(
            f"A coluna '{COLUNA_HORARIO}' contém valores ausentes; "
            f"quantidade={int(horario.isna().sum())}."
        )
    horario_parsed = pd.to_datetime(
        horario,
        format=FORMATO_HORARIO,
        errors="coerce",
    )
    horario_invalidos = horario_parsed.isna().sum()
    if horario_invalidos:
        raise ValueError(
            f"A coluna '{COLUNA_HORARIO}' contém {int(horario_invalidos)} "
            f"valor(es) fora do formato {FORMATO_HORARIO}."
        )

    data = df[COLUNA_DATA].astype("string")
    if data.isna().any():
        raise ValueError(
            f"A coluna '{COLUNA_DATA}' contém valores ausentes; "
            f"quantidade={int(data.isna().sum())}."
        )
    data_parsed = pd.to_datetime(
        data,
        format=FORMATO_DATA,
        errors="coerce",
    )
    data_invalidos = data_parsed.isna().sum()
    if data_invalidos:
        raise ValueError(
            f"A coluna '{COLUNA_DATA}' contém {int(data_invalidos)} "
            f"valor(es) fora do formato {FORMATO_DATA}."
        )

    dias = _normalizar_dias_semana(df[COLUNA_DIA_SEMANA])
    if dias.isna().any():
        raise ValueError(
            f"A coluna '{COLUNA_DIA_SEMANA}' contém valores ausentes; "
            f"quantidade={int(dias.isna().sum())}."
        )
    desconhecidos = sorted(dias[~dias.isin(DIAS_SEMANA_ESPERADOS)].unique().tolist())
    if desconhecidos:
        raise ValueError(
            f"A coluna '{COLUNA_DIA_SEMANA}' contém valores desconhecidos: "
            f"{desconhecidos}."
        )

    resultado = df.copy()
    resultado["hora"] = horario_parsed.dt.hour.astype("int8")
    resultado["mes"] = data_parsed.dt.month.astype("int8")
    resultado["fim_de_semana"] = dias.isin(DIAS_FIM_SEMANA).astype("int8")
    return resultado


def explodir_tracado_via(df: pd.DataFrame) -> pd.DataFrame:
    """Expande os componentes conhecidos de tracado_via em indicadores binários.

    Args:
        df: DataFrame que contém ``tracado_via``.

    Returns:
        Cópia do DataFrame com colunas binárias int8, uma por componente comum
        conhecido e uma coluna ``tracado_outros`` para raros e nunca vistos.

    Raises:
        KeyError: Se ``tracado_via`` estiver ausente.
        ValueError: Se o DataFrame estiver vazio ou uma coluna de saída já existir.
        TypeError: Se ``df`` não for um pandas.DataFrame.
    """
    _validar_dataframe(df, (COLUNA_TRACADO,))

    colunas_existentes = [
        coluna for coluna in COLUNAS_TRACADO if coluna in df.columns
    ]
    if colunas_existentes:
        raise ValueError(
            "Colunas de saída já existem e não serão sobrescritas: "
            + ", ".join(colunas_existentes)
        )

    resultado = df.copy()
    tracos = df[COLUNA_TRACADO].astype("string")
    nulos = int(tracos.isna().sum())
    if nulos:
        LOGGER.warning(
            "A coluna '%s' contém %d valor(es) ausente(s); "
            "todos os indicadores binários serão 0 nessa(s) linha(s).",
            COLUNA_TRACADO,
            nulos,
        )

    tokens = tracos.reset_index(drop=True).str.split(SEPARADOR_TRACADO).explode()
    tokens = tokens.str.strip()

    for valor, nome_coluna in zip(TRACADO_VALORES_COMUNS, COLUNAS_TRACADO[:-1]):
        linhas = tokens.index[tokens.eq(valor)].unique()
        indicador = pd.Series(INDICADOR_ZERO, index=resultado.index, dtype="int8")
        if len(linhas):
            indicador.iloc[linhas] = INDICADOR_UM
        resultado[nome_coluna] = indicador

    linhas_outros = set(tokens.index[tokens.isin(TRACADO_VALORES_RAROS)].tolist())
    conhecidos = set(TRACADO_VALORES_CONHECIDOS)
    mascaranunca_visto = tokens.notna() & ~tokens.isin(conhecidos)
    linhas_nunca_vistas = set(tokens.index[mascaranunca_visto].tolist())
    linhas_outros.update(linhas_nunca_vistas)

    indicador_outros = pd.Series(INDICADOR_ZERO, index=resultado.index, dtype="int8")
    if linhas_outros:
        indicador_outros.iloc[sorted(linhas_outros)] = INDICADOR_UM
    resultado["tracado_outros"] = indicador_outros

    return resultado
