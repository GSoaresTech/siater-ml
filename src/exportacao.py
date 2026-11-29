"""Exportação segura do Pipeline final e do limiar selecionado."""

from pathlib import Path
import logging

import joblib
import numpy as np
import sklearn

LOGGER = logging.getLogger(__name__)
LIMITE_AVISO_MB = 50
LIMITE_GITHUB_MB = 100


def exportar_modelo_final(pipeline, limiar: float, metadados: dict, caminho: str | Path,
                          limite_aviso_mb: float = LIMITE_AVISO_MB,
                          limite_github_mb: float = LIMITE_GITHUB_MB) -> float:
    """Serializa pipeline, limiar e metadados com compressão 3."""
    if not 0 <= limiar <= 1:
        raise ValueError("limiar deve estar no intervalo [0, 1].")
    if not isinstance(metadados, dict):
        raise TypeError("metadados deve ser um dicionário.")
    destino = Path(caminho)
    destino.parent.mkdir(parents=True, exist_ok=True)
    objeto = {"pipeline": pipeline, "limiar": limiar, "metadados": metadados}
    joblib.dump(objeto, destino, compress=3)
    tamanho_mb = destino.stat().st_size / (1024 ** 2)
    if tamanho_mb > limite_github_mb:
        raise ValueError(f"Modelo excede o limite do GitHub: {tamanho_mb:.2f} MB > {limite_github_mb} MB")
    if tamanho_mb > limite_aviso_mb:
        LOGGER.warning("Modelo grande: %.2f MB excede o limite de aviso de %.2f MB", tamanho_mb, limite_aviso_mb)
    return tamanho_mb


def carregar_modelo_final(caminho: str | Path) -> dict:
    """Carrega um artefato confiável e valida suas chaves principais.

    joblib/pickle só deve carregar arquivos de fonte confiável. O Pipeline
    referencia funções do pacote src; a interface precisa manter src no Python path.
    """
    destino = Path(caminho)
    if not destino.is_file():
        raise FileNotFoundError(f"Modelo final ausente: {destino}")
    objeto = joblib.load(destino)
    if not isinstance(objeto, dict):
        raise ValueError("O arquivo deve conter um dicionário com pipeline, limiar e metadados.")
    faltantes = [chave for chave in ("pipeline", "limiar", "metadados") if chave not in objeto]
    if faltantes:
        raise KeyError("Chaves obrigatórias ausentes: " + ", ".join(faltantes))
    metadados = objeto["metadados"]
    versao_atual = sklearn.__version__
    versao_salva = metadados.get("versoes", {}).get("scikit_learn")
    if versao_salva is not None and str(versao_atual) != str(versao_salva):
        LOGGER.warning("Versão do scikit-learn difere: arquivo=%s, atual=%s", versao_salva, versao_atual)
    return objeto


def prever_com_limiar(modelo: dict, x) -> tuple[np.ndarray, np.ndarray]:
    """Aplica predict_proba e transforma probabilidade em classe pelo limiar."""
    if not isinstance(modelo, dict) or "pipeline" not in modelo or "limiar" not in modelo:
        raise KeyError("Modelo exportado inválido; espere pipeline e limiar.")
    pipeline = modelo["pipeline"]
    limiar = float(modelo["limiar"])
    probabilidades = pipeline.predict_proba(x)[:, 1]
    classes = (probabilidades >= limiar).astype(int)
    return probabilidades, classes
