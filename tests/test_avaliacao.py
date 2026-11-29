import tempfile
import unittest
from pathlib import Path
import json

import pandas as pd

from src.avaliacao import (
    calcular_metricas,
    carregar_resultado_modelo,
    carregar_resultados_modelos,
    escolher_modelo_final,
    montar_estimador_base,
    separar_x_y,
)
from src.config import COLUNAS_DESFECHO


class TestSepararXY(unittest.TestCase):
    def test_remove_alvo_e_colunas_de_desfecho(self):
        dados = pd.DataFrame({"alvo_fatal": [0, 1], "km": [1, 2], **{c: [0, 0] for c in COLUNAS_DESFECHO}})

        x, y = separar_x_y(dados)

        self.assertEqual(list(x.columns), ["km"])
        self.assertEqual(y.tolist(), [0, 1])

    def test_erra_se_coluna_faltar(self):
        with self.assertRaisesRegex(KeyError, "mortos"):
            separar_x_y(pd.DataFrame({"alvo_fatal": [0, 1], "km": [1, 2]}))


class TestAdaptador(unittest.TestCase):
    def test_le_esquema_comum(self):
        dados = {"modelo": "arvore_decisao", "metrica_otimizacao": "average_precision", "n_folds": 5,
                 "melhores_parametros": {"modelo__max_depth": None, "modelo__class_weight": "balanced"},
                 "metricas_cv": {"auprc": {"media": 0.3, "desvio": 0.01}},
                 "tempo_grid_search_segundos": 10}
        with tempfile.TemporaryDirectory() as diretorio:
            caminho = Path(diretorio) / "arvore.json"
            caminho.write_text(json.dumps(dados), encoding="utf-8")
            normalizado = carregar_resultado_modelo(caminho)
        self.assertEqual(normalizado["esquema_origem"], "comum")
        self.assertIsNone(normalizado["melhores_parametros"]["modelo__max_depth"])
        self.assertEqual(normalizado["melhores_parametros"]["modelo__class_weight"], "balanced")

    def test_le_random_forest_e_acrescenta_prefixo(self):
        dados = {"modelo": "random_forest", "metrica_otimizacao": "average_precision",
                 "melhor_auprc_cv": 0.32, "desvio_padrao_auprc_cv": 0.02, "folds": 5,
                 "tempo_grid_search_segundos": 10,
                 "melhores_parametros": {"max_depth": None, "n_estimators": 200}}
        with tempfile.TemporaryDirectory() as diretorio:
            caminho = Path(diretorio) / "rf.json"
            caminho.write_text(json.dumps(dados), encoding="utf-8")
            normalizado = carregar_resultado_modelo(caminho)
        self.assertIsNone(normalizado["melhores_parametros"]["modelo__max_depth"])
        self.assertEqual(normalizado["melhores_parametros"]["modelo__n_estimators"], 200)

    def test_esquema_desconhecido(self):
        with tempfile.TemporaryDirectory() as diretorio:
            caminho = Path(diretorio) / "x.json"
            caminho.write_text(json.dumps({"modelo": "x"}), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "desconhecido"):
                carregar_resultado_modelo(caminho)


class TestSelecaoEMetricas(unittest.TestCase):
    def test_escolhe_complexidade_entre_modelos_no_desvio(self):
        resultados = [
            {"nome": "baseline", "metrica_cv_media": 1.0, "metrica_cv_desvio": 0.0},
            {"nome": "random_forest", "metrica_cv_media": 0.30, "metrica_cv_desvio": 0.1},
            {"nome": "regressao_logistica", "metrica_cv_media": 0.29, "metrica_cv_desvio": 0.1},
            {"nome": "arvore_decisao", "metrica_cv_media": 0.28, "metrica_cv_desvio": 0.1},
        ]
        escolhido = escolher_modelo_final(resultados)
        self.assertEqual(escolhido["nome"], "regressao_logistica")

    def test_estimadores_e_parametros_fixos(self):
        logistic = montar_estimador_base("regressao_logistica")
        arvore = montar_estimador_base("arvore_decisao")
        knn = montar_estimador_base("knn")
        self.assertEqual(logistic.max_iter, 1000)
        self.assertEqual(logistic.solver, "lbfgs")
        self.assertEqual(arvore.random_state, 42)
        self.assertEqual(knn.n_neighbors, 5)

    def test_calcula_matriz_conhecida(self):
        resultado = calcular_metricas([1, 1, 0, 0], [0.9, 0.8, 0.4, 0.1], 0.5)
        self.assertEqual(resultado["matriz"], (2, 0, 0, 2))
        self.assertAlmostEqual(resultado["auroc"], 1.0)
        self.assertAlmostEqual(resultado["auprc"], 1.0)
        self.assertAlmostEqual(resultado["sensibilidade"], 1.0)
        self.assertAlmostEqual(resultado["especificidade"], 1.0)

    def test_baseline_todo_negativo(self):
        resultado = calcular_metricas([1, 1, 0, 0], [0.0, 0.0, 0.0, 0.0], 0.5)
        self.assertEqual(resultado["matriz"], (2, 0, 2, 0))
        self.assertAlmostEqual(resultado["auroc"], 0.5)
        self.assertAlmostEqual(resultado["sensibilidade"], 0.0)
        self.assertAlmostEqual(resultado["especificidade"], 1.0)

    def test_erros_claros(self):
        with self.assertRaisesRegex(ValueError, "mesmo tamanho"):
            calcular_metricas([0, 1], [0.2], 0.5)
        with self.assertRaisesRegex(ValueError, "duas classes"):
            calcular_metricas([0, 0], [0.2, 0.3], 0.5)
        with self.assertRaisesRegex(ValueError, "intervalo"):
            calcular_metricas([0, 1], [0.2, 1.2], 0.5)


if __name__ == "__main__":
    unittest.main()
