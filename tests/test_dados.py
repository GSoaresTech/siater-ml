import unittest

import pandas as pd
import pandas.testing as pdt

from src.dados import dividir_treino_teste


class TestDivisao(unittest.TestCase):
    def test_reprodutivel_estratificada_e_sem_sobreposicao(self):
        df = pd.DataFrame({'alvo_fatal': [0] * 90 + [1] * 10, 'valor': range(100)})
        treino, teste = dividir_treino_teste(df)
        outro_treino, outro_teste = dividir_treino_teste(df)

        self.assertEqual((len(treino), len(teste)), (80, 20))
        self.assertEqual((treino.alvo_fatal.sum(), teste.alvo_fatal.sum()), (8, 2))
        self.assertTrue(set(treino.index).isdisjoint(teste.index))
        self.assertEqual(set(treino.index) | set(teste.index), set(df.index))
        pdt.assert_frame_equal(treino, outro_treino)
        pdt.assert_frame_equal(teste, outro_teste)
