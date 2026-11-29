import tempfile
import unittest
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from src.graficos_avaliacao import (
    curva_f2_por_limiar,
    curvas_precisao_recall,
    curvas_roc,
    matriz_confusao,
    salvar_figure,
)


class TestGraficosAvaliacao(unittest.TestCase):
    def test_matriz_confusao_devolve_figure_e_salva(self):
        fig = matriz_confusao((2, 1, 1, 2), "Teste")
        self.assertIsInstance(fig, plt.Figure)
        with tempfile.TemporaryDirectory() as diretorio:
            caminho = salvar_figure(fig, Path(diretorio) / "05a_matriz_confusao_teste.png")
            self.assertTrue(caminho.is_file())
        self.assertFalse(plt.fignum_exists(fig.number))

    def test_curvas_roc_pr_e_f2(self):
        y = [0, 1, 0, 1]
        probabilidades = {"modelo": [0.1, 0.8, 0.3, 0.7]}
        for figura in (
            curvas_roc(y, probabilidades),
            curvas_precisao_recall(y, probabilidades),
            curva_f2_por_limiar([0.1, 0.3, 0.5], [0.6, 0.8, 0.7], [1.0, 0.9, 0.5], [0.3, 0.5, 0.8], 0.3),
        ):
            self.assertIsInstance(figura, plt.Figure)
            plt.close(figura)


if __name__ == "__main__":
    unittest.main()
