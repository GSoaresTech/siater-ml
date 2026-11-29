"""Figuras reutilizáveis da avaliação final."""

from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from sklearn.metrics import precision_recall_curve, roc_curve


def matriz_confusao(matriz: tuple[int, int, int, int], titulo: str, ax=None):
    """Desenha matriz com contagens e percentuais por linha."""
    tn, fp, fn, tp = matriz
    contagens = np.array([[tn, fp], [fn, tp]])
    totais = contagens.sum(axis=1, keepdims=True)
    percentuais = np.divide(contagens, totais, out=np.zeros_like(contagens, dtype=float), where=totais != 0) * 100
    criador = ax is not None
    if ax is None:
        fig, ax = plt.subplots(figsize=(5.5, 4.5))
    else:
        fig = ax.figure
    ax.imshow(contagens, cmap="Blues")
    ax.set_xticks([0, 1], ["Não fatal", "Fatal"])
    ax.set_yticks([0, 1], ["Não fatal", "Fatal"])
    ax.set_xlabel("Previsto")
    ax.set_ylabel("Real")
    ax.set_title(titulo)
    for i in range(2):
        for j in range(2):
            ax.text(j, i, f"{contagens[i, j]}\n{percentuais[i, j]:.1f}%", ha="center", va="center",
                    color="white" if contagens[i, j] > contagens.max() / 2 else "black")
    return fig


def curvas_roc(y, probabilidades_por_modelo: dict[str, np.ndarray], ax=None):
    """Desenha curvas ROC de todos os modelos."""
    if ax is None:
        fig, ax = plt.subplots(figsize=(7, 6))
    else:
        fig = ax.figure
    estilos = ["-", "--", "-.", ":"]
    marcadores = ["o", "s", "^", "D", "x"]
    for pos, (nome, probabilidades) in enumerate(probabilidades_por_modelo.items()):
        fpr, tpr, _ = roc_curve(y, probabilidades)
        from sklearn.metrics import roc_auc_score
        nota = roc_auc_score(y, probabilidades)
        ax.plot(fpr, tpr, linestyle=estilos[pos % len(estilos)], marker=marcadores[pos % len(marcadores)], markevery=max(1, len(fpr)//8), label=f"{nome} (AUROC={nota:.3f})")
    ax.plot([0, 1], [0, 1], linestyle="--", color="gray", label="Sem informação (baseline, AUROC=0.500)")
    ax.set_xlabel("Taxa de falsos positivos")
    ax.set_ylabel("Sensibilidade")
    ax.set_title("Curvas ROC comparativas")
    ax.legend(loc="lower right")
    ax.grid(alpha=0.2)
    return fig


def curvas_precisao_recall(y, probabilidades_por_modelo: dict[str, np.ndarray], ax=None):
    """Desenha curvas precisão-recall de todos os modelos."""
    if ax is None:
        fig, ax = plt.subplots(figsize=(7, 6))
    else:
        fig = ax.figure
    estilos = ["-", "--", "-.", ":"]
    marcadores = ["o", "s", "^", "D", "x"]
    from sklearn.metrics import average_precision_score
    for pos, (nome, probabilidades) in enumerate(probabilidades_por_modelo.items()):
        precisao, sensibilidade, _ = precision_recall_curve(y, probabilidades)
        nota = average_precision_score(y, probabilidades)
        ax.plot(sensibilidade, precisao, linestyle=estilos[pos % len(estilos)], marker=marcadores[pos % len(marcadores)], markevery=max(1, len(sensibilidade)//8), label=f"{nome} (AUPRC={nota:.3f})")
    taxa = float(np.mean(np.asarray(y) == 1))
    ax.axhline(taxa, linestyle="--", color="gray", label=f"Sem informação (baseline, AUPRC=prevalência={taxa:.3f})")
    ax.set_xlabel("Sensibilidade")
    ax.set_ylabel("Precisão")
    ax.set_title("Curvas precisão-recall comparativas")
    # As curvas descem para a direita: o canto superior direito fica livre.
    ax.legend(loc="upper right")
    ax.grid(alpha=0.2)
    return fig


CORES_SERIES = ("#257de0", "#f47230", "#00b894")
COR_TEXTO_SECUNDARIO = "#666666"


def curva_f2_por_limiar(limiares, f2, sensibilidade, precisao, limiar_escolhido: float,
                        limite_x: float = 0.6, posicoes_rotulos=(0.14, 0.12, 0.42), ax=None):
    """Desenha F2, sensibilidade e precisão em função do limiar.

    Mostra a troca que o limiar decide: baixar o limiar aumenta a
    sensibilidade e reduz a precisão, e o F2 resume as duas com mais peso na
    sensibilidade. Marca o limiar escolhido e o 0,5 padrão para comparação.
    Cada curva leva o nome no limiar de ``posicoes_rotulos``, onde as três
    ficam afastadas; no fim do eixo, F2 e sensibilidade quase se encostam.
    """
    if ax is None:
        fig, ax = plt.subplots(figsize=(8, 5))
    else:
        fig = ax.figure
    limiares = np.asarray(limiares)
    visiveis = limiares <= limite_x
    series = (("F2", f2), ("Sensibilidade", sensibilidade), ("Precisão", precisao))
    # O F2 fica entre as outras duas curvas no início do eixo: rótulo abaixo dele.
    deslocamentos = (((4, -6), "top"), ((4, 6), "bottom"), ((4, 6), "bottom"))
    for (nome, valores), cor, posicao, (deslocamento, alinhamento) in zip(
        series, CORES_SERIES, posicoes_rotulos, deslocamentos
    ):
        valores = np.asarray(valores)[visiveis]
        ax.plot(limiares[visiveis], valores, color=cor, linewidth=2, label=nome)
        altura = np.interp(posicao, limiares[visiveis], valores)
        ax.annotate(nome, (posicao, altura), xytext=deslocamento, textcoords="offset points",
                    va=alinhamento, color="#191919", fontsize=9)
    for valor, rotulo in ((limiar_escolhido, f"Limiar escolhido = {limiar_escolhido:.4f}"),
                          (0.5, "Limiar padrão = 0,5")):
        ax.axvline(valor, color=COR_TEXTO_SECUNDARIO, linestyle="--", linewidth=1)
        ax.annotate(rotulo.replace(".", ","), (valor, 1.0), xytext=(4, -4), textcoords="offset points",
                    va="top", color=COR_TEXTO_SECUNDARIO, fontsize=9)
    ax.set_xlim(0, limite_x * 1.12)
    ax.set_ylim(0, 1.02)
    ax.set_xlabel("Limiar de decisão")
    ax.set_ylabel("Valor da métrica")
    ax.set_title("F2, sensibilidade e precisão por limiar (previsões fora do fold, treino)")
    ax.legend(loc="upper center", bbox_to_anchor=(0.55, 0.92), frameon=False)
    ax.grid(alpha=0.2)
    for lado in ("top", "right"):
        ax.spines[lado].set_visible(False)
    return fig


def salvar_figure(fig, caminho: str | Path, dpi: int = 160) -> Path:
    """Cria a pasta, salva e fecha uma figura."""
    destino = Path(caminho)
    destino.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(destino, dpi=dpi, bbox_inches="tight")
    plt.close(fig)
    return destino
