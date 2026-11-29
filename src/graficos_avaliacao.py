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
    ax.plot([0, 1], [0, 1], linestyle="--", color="gray", label="Aleatório")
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
    ax.axhline(taxa, linestyle="--", color="gray", label=f"Taxa de fatais={taxa:.3f}")
    ax.set_xlabel("Sensibilidade")
    ax.set_ylabel("Precisão")
    ax.set_title("Curvas precisão-recall comparativas")
    ax.legend(loc="lower left")
    ax.grid(alpha=0.2)
    return fig


def curva_custo(limiares, custos, limiar_escolhido: float, ax=None):
    """Desenha custo empírico por limiar."""
    if ax is None:
        fig, ax = plt.subplots(figsize=(7, 5))
    else:
        fig = ax.figure
    ax.plot(limiares, custos, color="#397a67")
    ax.axvline(limiar_escolhido, linestyle="--", color="#b33a3a", label=f"Limiar={limiar_escolhido:.6f}")
    ax.set_xlabel("Limiar")
    ax.set_ylabel("Custo empírico (R$)")
    ax.set_title("Custo por limiar nas previsões fora da dobra")
    ax.legend()
    ax.grid(alpha=0.2)
    return fig


def salvar_figure(fig, caminho: str | Path, dpi: int = 160) -> Path:
    """Cria a pasta, salva e fecha uma figura."""
    destino = Path(caminho)
    destino.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(destino, dpi=dpi, bbox_inches="tight")
    plt.close(fig)
    return destino
