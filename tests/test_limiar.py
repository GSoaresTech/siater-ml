import unittest

import numpy as np

from src.limiar import (
    analise_sensibilidade,
    escolher_limiar,
    custo_total,
    prever_probabilidades_fora_da_dobra,
)


class TestLimiar(unittest.TestCase):
    def test_custo_total_a_mao(self):
        y = np.array([1, 0, 1, 0])
        p = np.array([0.9, 0.8, 0.2, 0.1])
        custo = custo_total(y, p, 0.5, 100.0, 1000.0)
        self.assertAlmostEqual(custo, 1100.0)

    def test_escolhe_minimo_e_empate_pelo_maior_limiar(self):
        y = np.array([0, 0, 1, 1])
        p = np.array([0.1, 0.2, 0.8, 0.9])
        limiar = escolher_limiar(y, p, custo_fp=1.0, custo_fn=1.0)
        self.assertAlmostEqual(limiar, 0.8)

    def test_razoes_extremas(self):
        y = np.array([0, 0, 1, 1])
        p = np.array([0.1, 0.4, 0.6, 0.9])
        baixo = escolher_limiar(y, p, 1150.0, 1150.0)
        alto = escolher_limiar(y, p, 1150.0, 1150000.0)
        self.assertGreaterEqual(baixo, 0.0)
        self.assertLessEqual(alto, 1.0)

    def test_entradas_invalidas(self):
        with self.assertRaisesRegex(ValueError, "mesmo tamanho"):
            custo_total([0, 1], [0.5], 0.5, 1.0, 1.0)
        with self.assertRaisesRegex(ValueError, "intervalo"):
            escolher_limiar([0, 1], [0.5, 1.5], 1.0, 1.0)

    def test_sensibilidade_formato_e_monotonia(self):
        y = np.array([0, 0, 1, 1])
        p = np.array([0.1, 0.4, 0.6, 0.9])
        resultado = analise_sensibilidade(y, p)
        self.assertEqual(len(resultado), 5)
        for linha in resultado:
            self.assertTrue({"razao", "limiar", "fracao_sinalizada", "sensibilidade", "especificidade", "precisao", "custo"}.issubset(linha))
        for anterior, seguinte in zip(resultado, resultado[1:]):
            self.assertGreaterEqual(seguinte["sensibilidade"], anterior["sensibilidade"])


if __name__ == "__main__":
    unittest.main()
