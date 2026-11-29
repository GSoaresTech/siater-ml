import unittest

import numpy as np
from sklearn.metrics import fbeta_score

from src.limiar import (
    analise_sensibilidade,
    calcular_f2_por_limiar,
    curva_custo_por_limiar,
    custo_total,
    escolher_limiar_custo,
    escolher_limiar_f2,
)


class TestLimiarF2(unittest.TestCase):
    def test_f2_coincide_com_fbeta_score(self):
        y = np.array([0, 0, 1, 0, 1, 1, 0, 1])
        p = np.array([0.05, 0.2, 0.3, 0.4, 0.55, 0.7, 0.8, 0.9])
        limiares, f2, _, _ = calcular_f2_por_limiar(y, p)
        for limiar, valor in zip(limiares, f2):
            esperado = fbeta_score(y, (p >= limiar).astype(int), beta=2)
            self.assertAlmostEqual(valor, esperado)

    def test_escolhe_maior_f2_calculado_a_mao(self):
        # Limiar 0,3: S = 1, P = 3/4, F2 = 5·0,75·1 / (4·0,75 + 1) = 0,9375.
        # Limiar 0,1: S = 1, P = 3/5, F2 = 0,8824. Limiar 0,6: S = 2/3, P = 1, F2 = 0,7143.
        y = np.array([0, 0, 1, 1, 1])
        p = np.array([0.1, 0.5, 0.3, 0.6, 0.9])
        self.assertAlmostEqual(escolher_limiar_f2(y, p), 0.3)

    def test_empate_pelo_maior_limiar(self):
        # F2 = 5·VP / (5·VP + 4·FN + FP). No limiar 0,9: VP = 1, FN = 1, FP = 0,
        # F2 = 5/9. No limiar 0,2: VP = 2, FN = 0, FP = 8, F2 = 10/18 = 5/9.
        # Os limiares intermediários ficam abaixo; o empate vai para 0,9.
        y = np.array([1] + [0] * 8 + [1])
        p = np.array([0.9, 0.8, 0.75, 0.7, 0.65, 0.6, 0.55, 0.5, 0.45, 0.2])
        limiares, f2, _, _ = calcular_f2_por_limiar(y, p)
        self.assertAlmostEqual(f2.max(), 5 / 9)
        self.assertAlmostEqual(escolher_limiar_f2(y, p), 0.9)

    def test_entrada_invalida(self):
        with self.assertRaisesRegex(ValueError, "duas classes"):
            escolher_limiar_f2([1, 1], [0.2, 0.9])


class TestLimiarCusto(unittest.TestCase):
    def test_custo_total_a_mao(self):
        y = np.array([1, 0, 1, 0])
        p = np.array([0.9, 0.8, 0.2, 0.1])
        custo = custo_total(y, p, 0.5, 100.0, 1000.0)
        self.assertAlmostEqual(custo, 1100.0)

    def test_curva_vetorizada_igual_a_custo_total(self):
        gerador = np.random.default_rng(0)
        y = np.array([0, 1] + list(gerador.integers(0, 2, 200)))
        p = np.round(gerador.random(len(y)), 2)  # valores repetidos de propósito
        limiares, custos = curva_custo_por_limiar(y, p, 3.0, 50.0)
        esperado = [custo_total(y, p, limiar, 3.0, 50.0) for limiar in limiares]
        np.testing.assert_allclose(custos, esperado)

    def test_escolhe_minimo_e_empate_pelo_maior_limiar(self):
        y = np.array([0, 0, 1, 1])
        p = np.array([0.1, 0.2, 0.8, 0.9])
        limiar = escolher_limiar_custo(y, p, custo_fp=1.0, custo_fn=1.0)
        self.assertAlmostEqual(limiar, 0.8)

    def test_razoes_extremas(self):
        y = np.array([0, 0, 1, 1])
        p = np.array([0.1, 0.4, 0.6, 0.9])
        baixo = escolher_limiar_custo(y, p, 1150.0, 1150.0)
        alto = escolher_limiar_custo(y, p, 1150.0, 1150000.0)
        self.assertGreaterEqual(baixo, 0.0)
        self.assertLessEqual(alto, 1.0)

    def test_entradas_invalidas(self):
        with self.assertRaisesRegex(ValueError, "mesmo tamanho"):
            custo_total([0, 1], [0.5], 0.5, 1.0, 1.0)
        with self.assertRaisesRegex(ValueError, "intervalo"):
            escolher_limiar_custo([0, 1], [0.5, 1.5], 1.0, 1.0)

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
