"""Transformações do pipeline de dados: features determinísticas e pré-processamento.

As funções da #12 (``criar_features_temporais`` e ``explodir_tracado_via``) não
aprendem com os dados. O pré-processador da #13 aprende (imputação, codificação
e escala) e por isso só é ajustado dentro de um ``Pipeline``, no treino de cada
*fold* (CONTRIBUTING, seção 7, regra 3).
"""

import logging
import re
import unicodedata

import numpy as np
import pandas as pd
from imblearn.pipeline import Pipeline as PipelineImblearn
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import FunctionTransformer, OneHotEncoder, StandardScaler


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


COLUNA_MUNICIPIO = "municipio"
COLUNA_UF = "uf"
COLUNA_MUNICIPIO_UF = "municipio_uf"
COLUNA_USO_SOLO = "uso_solo"

# Colunas que o pré-processador usa: as 14 selecionadas pela #9 (ADR 0005),
# com ``municipio`` combinado à ``uf``, ``tracado_via`` expandida pela #12 e a
# ``hora`` da #12 (ADR 0007). O ColumnTransformer descarta todo o resto,
# inclusive as colunas de desfecho e ``mes`` e ``fim_de_semana``.
COLUNAS_CONTAGEM = ["pessoas", "veiculos"]
COLUNAS_NUMERICAS = ["km", *COLUNAS_CONTAGEM, "latitude"]
COLUNAS_CATEGORICAS = [
    COLUNA_UF,
    "br",
    COLUNA_MUNICIPIO_UF,
    "tipo_acidente",
    "fase_dia",
    "tipo_pista",
    "delegacia",
    "uop",
    "hora",
]
COLUNAS_BINARIAS = [*COLUNAS_TRACADO, COLUNA_USO_SOLO]

# Rótulos que a PRF usa no lugar de um valor ausente (#5, notebook 01c).
ROTULOS_AUSENTES = ("Ignorado", "Não Informado")
VALOR_AUSENTE = "ausente"
USO_SOLO_BINARIO = {"sim": 1, "não": 0, "nao": 0}

# Categoria com menos registros que isto no treino vai para o grupo de raras.
# Com 7,18% de fatais (ADR 0002), 70 registros dão cerca de 5 fatais esperados,
# o mínimo para a taxa da categoria não depender de um ou dois casos (ADR 0006).
MIN_FREQUENCIA_CATEGORIA = 70


def preparar_features(df: pd.DataFrame) -> pd.DataFrame:
    """Cria as features determinísticas a partir das colunas brutas da PRF.

    É o primeiro passo de ``criar_pipeline``. Aplica as funções da #12 e
    combina ``municipio`` com ``uf``, porque 35 nomes de município aparecem
    em mais de uma UF (#5): sem a UF, os acidentes de cidades homônimas
    seriam somados na mesma categoria. Nada aqui aprende com os dados, então
    o resultado de uma linha não depende das outras. Por isso a etapa pode
    ficar dentro do modelo exportado, que passa a receber as colunas brutas
    de um chamado.

    Args:
        df: DataFrame com as colunas brutas, incluindo ``horario``,
            ``data_inversa``, ``dia_semana``, ``tracado_via``, ``municipio``
            e ``uf``.

    Returns:
        Cópia do DataFrame com ``hora``, ``mes``, ``fim_de_semana``, os
        indicadores ``tracado_*`` e ``municipio_uf``.

    Raises:
        KeyError: Se faltar ``municipio``, ``uf`` ou uma coluna exigida pelas
            funções da #12.
        ValueError: Se ``municipio_uf`` já existir, ou repassado das funções
            da #12.
        TypeError: Se ``df`` não for um pandas.DataFrame.
    """
    _validar_dataframe(df, (COLUNA_MUNICIPIO, COLUNA_UF))
    if COLUNA_MUNICIPIO_UF in df.columns:
        raise ValueError(
            "Colunas de saída já existem e não serão sobrescritas: "
            + COLUNA_MUNICIPIO_UF
        )

    resultado = explodir_tracado_via(criar_features_temporais(df))
    municipio = resultado[COLUNA_MUNICIPIO].astype("string").str.strip()
    uf = resultado[COLUNA_UF].astype("string").str.strip()
    resultado[COLUNA_MUNICIPIO_UF] = municipio + "/" + uf
    return resultado


def aplicar_log_contagens(X: pd.DataFrame) -> pd.DataFrame:
    """Aplica ``log1p`` em ``pessoas`` e ``veiculos``, as contagens de cauda longa.

    A #4 recomendou não remover os extremos, porque engavetamentos e ônibus
    são ocorrências reais. Sem transformação, porém, a padronização fica
    dominada por eles: no treino, a mediana das duas colunas é 2 e os máximos
    são 76 pessoas e 31 veículos. ``log1p`` reduz a assimetria de 11,8 para
    1,0 em ``pessoas`` e de 3,0 para 0,8 em ``veiculos``, mantém a ordem dos
    valores e não aprende nada com os dados (ADR 0006). As demais colunas
    passam sem alteração.

    Args:
        X: DataFrame com as colunas numéricas, entre elas ``pessoas`` e
            ``veiculos``.

    Returns:
        Cópia de ``X`` com as duas contagens em escala ``log(1 + x)``.

    Raises:
        KeyError: Se faltar ``pessoas`` ou ``veiculos``.
        ValueError: Se uma contagem for negativa, o que indica erro de entrada.
        TypeError: Se ``X`` não for um pandas.DataFrame.
    """
    _validar_dataframe(X, tuple(COLUNAS_CONTAGEM))
    resultado = X.copy()
    for coluna in COLUNAS_CONTAGEM:
        valores = pd.to_numeric(resultado[coluna], errors="raise").astype("float64")
        if (valores < 0).any():
            raise ValueError(f"A coluna '{coluna}' contém contagem negativa.")
        resultado[coluna] = np.log1p(valores)
    return resultado


def padronizar_categoricas(X: pd.DataFrame) -> pd.DataFrame:
    """Converte as categóricas em texto e marca os ausentes disfarçados como nulos.

    ``br`` e ``hora`` chegam como inteiros, mas são códigos: a BR-116 não é
    "maior" que a BR-101. Convertidas em texto, entram no *one-hot encoding*
    como categorias. "Ignorado" e "Não Informado" viram nulo para receber o
    mesmo tratamento dos ausentes reais no ``SimpleImputer``. Na base de 2025
    esses rótulos só aparecem em colunas descartadas pela #9; a conversão
    protege a entrada da interface.

    Args:
        X: DataFrame com as colunas categóricas.

    Returns:
        DataFrame com dtype ``object`` e ``np.nan`` nos ausentes, o formato
        que o ``SimpleImputer`` reconhece como ausente.

    Raises:
        TypeError: Se ``X`` não for um pandas.DataFrame ou se uma coluna
            numérica tiver valor não inteiro.
    """
    _validar_dataframe(X, ())
    resultado = pd.DataFrame(index=X.index)
    for coluna in X.columns:
        serie = X[coluna]
        if pd.api.types.is_float_dtype(serie):
            # Um nulo faz o pandas ler br como float; sem isto, 101 viraria "101.0".
            serie = serie.astype("Int64")
        texto = serie.astype("string").str.strip()
        texto = texto.mask(texto.isin(ROTULOS_AUSENTES))
        resultado[coluna] = texto.astype(object).where(texto.notna(), np.nan)
    return resultado


def converter_uso_solo(X: pd.DataFrame) -> pd.DataFrame:
    """Converte ``uso_solo`` de "Sim"/"Não" em 1/0; os ``tracado_*`` passam direto.

    ``uso_solo`` tem só duas categorias, então uma coluna 0/1 guarda a mesma
    informação que o *one-hot encoding*, sem a coluna redundante. Valor
    diferente de "Sim" ou "Não" vira nulo, emite ``LOGGER.warning`` e é
    imputado depois pelo valor mais frequente do treino.

    Args:
        X: DataFrame com as colunas binárias, entre elas ``uso_solo``.

    Returns:
        Cópia de ``X`` com ``uso_solo`` em float, com 1, 0 ou nulo.

    Raises:
        KeyError: Se faltar ``uso_solo``.
        TypeError: Se ``X`` não for um pandas.DataFrame.
    """
    _validar_dataframe(X, (COLUNA_USO_SOLO,))
    resultado = X.copy()
    texto = resultado[COLUNA_USO_SOLO].astype("string").str.strip().str.lower()
    convertido = texto.map(USO_SOLO_BINARIO).astype("float64")
    invalidos = int((convertido.isna() & texto.notna()).sum())
    if invalidos:
        LOGGER.warning(
            "A coluna '%s' contém %d valor(es) diferente(s) de Sim ou Não; "
            "serão imputados pelo valor mais frequente do treino.",
            COLUNA_USO_SOLO,
            invalidos,
        )
    resultado[COLUNA_USO_SOLO] = convertido
    return resultado


def criar_preprocessador() -> ColumnTransformer:
    """Cria o ColumnTransformer que imputa, codifica e padroniza as features.

    Imputação, codificação e escala aprendem com os dados. Ajustadas na base
    inteira, levariam informação do teste para o modelo; por isso o objeto é
    devolvido sem ajuste, para ser treinado dentro do ``Pipeline`` em cada
    *fold* (ADR 0006). Espera a saída de ``preparar_features`` e tem três
    ramos:

    - ``numericas`` (``COLUNAS_NUMERICAS``): ``log1p`` nas contagens,
      imputação pela mediana do treino e ``StandardScaler``, que a Regressão
      Logística e o KNN exigem e as árvores ignoram;
    - ``categoricas`` (``COLUNAS_CATEGORICAS``): texto, ausentes disfarçados
      como nulo, imputação pela constante ``"ausente"`` e ``OneHotEncoder``.
      Categorias com menos de ``MIN_FREQUENCIA_CATEGORIA`` registros no treino
      e categorias nunca vistas vão para a coluna ``*_infrequent_sklearn``;
    - ``binarias`` (``COLUNAS_BINARIAS``): ``uso_solo`` em 0/1 e imputação
      pelo valor mais frequente do treino.

    Colunas fora das três listas são descartadas, inclusive as de desfecho.
    A saída é uma matriz esparsa: são cerca de 780 colunas com 2% de valores
    diferentes de zero, e a versão densa ocuparia cerca de 360 MB só no treino.
    Os nomes das colunas de saída saem de ``get_feature_names_out()``.

    Returns:
        ColumnTransformer ainda não ajustado.
    """
    numericas = Pipeline([
        ("log_contagens", FunctionTransformer(
            aplicar_log_contagens, feature_names_out="one-to-one"
        )),
        ("imputador", SimpleImputer(strategy="median")),
        ("escala", StandardScaler()),
    ])
    categoricas = Pipeline([
        ("texto", FunctionTransformer(
            padronizar_categoricas, feature_names_out="one-to-one"
        )),
        ("imputador", SimpleImputer(strategy="constant", fill_value=VALOR_AUSENTE)),
        ("codificador", OneHotEncoder(
            handle_unknown="infrequent_if_exist",
            min_frequency=MIN_FREQUENCIA_CATEGORIA,
        )),
    ])
    binarias = Pipeline([
        ("uso_solo", FunctionTransformer(
            converter_uso_solo, feature_names_out="one-to-one"
        )),
        ("imputador", SimpleImputer(strategy="most_frequent")),
    ])
    return ColumnTransformer(
        [
            ("numericas", numericas, COLUNAS_NUMERICAS),
            ("categoricas", categoricas, COLUNAS_CATEGORICAS),
            ("binarias", binarias, COLUNAS_BINARIAS),
        ],
        remainder="drop",
        # Sempre esparsa, para o tipo da saída não depender da densidade do lote.
        sparse_threshold=1.0,
    )


def criar_pipeline(modelo, amostrador=None):
    """Monta o Pipeline completo: features, pré-processador, amostrador e modelo.

    Os quatro notebooks de modelagem (#15 a #18) usam esta função para que a
    comparação entre modelos parta exatamente do mesmo pré-processamento, e a
    #19 exporta o resultado com ``joblib``. Como o primeiro passo é
    ``preparar_features``, o modelo exportado recebe as colunas brutas de um
    chamado. Todo passo usa função nomeada deste módulo, nunca ``lambda``,
    para o ``joblib.load`` funcionar na interface.

    Com ``amostrador`` (#18), usa o ``Pipeline`` do imbalanced-learn, que
    reamostra só no ``fit``: a validação de cada *fold* e o teste continuam
    com a proporção real de fatais.

    Os nomes dos passos (``features``, ``preprocessador``, ``amostrador`` e
    ``modelo``) são os prefixos dos hiperparâmetros no Grid Search, por
    exemplo ``modelo__C``. Os nomes das colunas que chegam ao modelo saem de
    ``pipeline.named_steps["preprocessador"].get_feature_names_out()``.

    Args:
        modelo: Estimador do scikit-learn ainda não ajustado.
        amostrador: Reamostrador do imbalanced-learn, como ``SMOTE``, ou
            ``None`` para não reamostrar.

    Returns:
        ``sklearn.pipeline.Pipeline`` sem amostrador, ou
        ``imblearn.pipeline.Pipeline`` com amostrador, ainda não ajustado.
    """
    passos = [
        ("features", FunctionTransformer(preparar_features)),
        ("preprocessador", criar_preprocessador()),
    ]
    if amostrador is None:
        return Pipeline([*passos, ("modelo", modelo)])
    return PipelineImblearn([*passos, ("amostrador", amostrador), ("modelo", modelo)])
