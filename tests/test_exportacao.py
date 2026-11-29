import tempfile
import unittest
from pathlib import Path

import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline

from src.exportacao import carregar_modelo_final, exportar_modelo_final, prever_com_limiar


class TestExportacao(unittest.TestCase):
    def montar_pipeline(self):
        pipeline = Pipeline([("modelo", LogisticRegression(random_state=42))])
        pipeline.fit([[0.0], [1.0], [0.2], [0.8]], [0, 1, 0, 1])
        return pipeline

    def test_ida_e_volta_chaves_limiar_e_previsao(self):
        pipeline = self.montar_pipeline()
        metadados = {"nome": "teste", "limiar": 0.4, "versoes": {"scikit_learn": "1.9.1"}}
        with tempfile.TemporaryDirectory() as diretorio:
            caminho = Path(diretorio) / "modelo.joblib"
            tamanho = exportar_modelo_final(pipeline, 0.4, metadados, caminho)
            objeto = carregar_modelo_final(caminho)
            probabilidades, classes = prever_com_limiar(objeto, [[0.1], [0.9]])
        self.assertTrue(tamanho > 0)
        self.assertEqual(set(objeto), {"pipeline", "limiar", "metadados"})
        self.assertAlmostEqual(objeto["limiar"], 0.4)
        self.assertEqual(len(probabilidades), 2)
        self.assertTrue(np.array_equal(classes, (probabilidades >= 0.4).astype(int)))

    def test_limites_injetados_e_chaves_faltantes(self):
        pipeline = self.montar_pipeline()
        with tempfile.TemporaryDirectory() as diretorio:
            pequeno = Path(diretorio) / "pequeno.joblib"
            exportar_modelo_final(pipeline, 0.5, {"versoes": {}}, pequeno,
                                  limite_aviso_mb=0.000001, limite_github_mb=100)
            self.assertTrue(pequeno.is_file())
            with self.assertRaisesRegex(ValueError, "limite do GitHub"):
                exportar_modelo_final(pipeline, 0.5, {"versoes": {}}, pequeno,
                                      limite_aviso_mb=0.000001, limite_github_mb=0.000001)
            invalido = Path(diretorio) / "invalido.joblib"
            import joblib
            joblib.dump({"pipeline": pipeline}, invalido)
            with self.assertRaisesRegex(KeyError, "limiar"):
                carregar_modelo_final(invalido)


if __name__ == "__main__":
    unittest.main()