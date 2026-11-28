import unittest

import pandas as pd

from src.pipeline import (
    COLUNAS_TRACADO,
    TRACADO_VALORES_CONHECIDOS,
    criar_features_temporais,
    explodir_tracado_via,
)


class TestCriarFeaturesTemporais(unittest.TestCase):
    def montar_df(self):
        return pd.DataFrame({
            "horario": ["00:00:00", "23:59:59", "12:30:00", "05:45:00"],
            "data_inversa": [
                "2025-01-01",
                "2025-12-31",
                "2025-06-15",
                "2025-08-09",
            ],
            "dia_semana": [
                "  QUARTA-FEIRA ",
                "Sábado",
                "segunda-feira",
                "DOMINGO",
            ],
        })

    def test_hora_mes_e_fim_de_semana(self):
        entrada = self.montar_df()
        antes = entrada.copy(deep=True)

        resultado = criar_features_temporais(entrada)

        self.assertEqual(resultado["hora"].tolist(), [0, 23, 12, 5])
        self.assertEqual(resultado["mes"].tolist(), [1, 12, 6, 8])
        self.assertEqual(resultado["fim_de_semana"].tolist(), [0, 1, 0, 1])
        self.assertTrue((resultado[["hora", "mes", "fim_de_semana"]].isna() == 0).all().all())
        self.assertEqual(resultado["hora"].dtype, "int8")
        self.assertEqual(resultado["mes"].dtype, "int8")
        self.assertEqual(resultado["fim_de_semana"].dtype, "int8")
        pd.testing.assert_frame_equal(entrada, antes)

    def test_sem_alvo_e_independencia_por_linha(self):
        df = self.montar_df()
        completo = criar_features_temporais(df)

        primeira = criar_features_temporais(df.iloc[[0]])

        pd.testing.assert_frame_equal(
            primeira,
            completo.iloc[[0]],
            check_dtype=True,
        )

    def test_horario_invalido(self):
        df = self.montar_df()
        df.loc[0, "horario"] = "25:10:00"
        with self.assertRaisesRegex(ValueError, "horario"):
            criar_features_temporais(df)

    def test_data_invalida(self):
        df = self.montar_df()
        df.loc[0, "data_inversa"] = "31/01/2025"
        with self.assertRaisesRegex(ValueError, "data_inversa"):
            criar_features_temporais(df)

    def test_nulos_data_e_dia_semana(self):
        df = self.montar_df()
        df.loc[0, "data_inversa"] = None
        with self.assertRaisesRegex(ValueError, "data_inversa"):
            criar_features_temporais(df)

        df = self.montar_df()
        df.loc[0, "dia_semana"] = None
        with self.assertRaisesRegex(ValueError, "dia_semana"):
            criar_features_temporais(df)

    def test_dia_desconhecido(self):
        df = self.montar_df()
        df.loc[0, "dia_semana"] = "feriadão"
        with self.assertRaisesRegex(ValueError, "dia_semana"):
            criar_features_temporais(df)

    def test_nulos_temporais(self):
        df = self.montar_df()
        df.loc[0, "horario"] = None
        with self.assertRaisesRegex(ValueError, "horario"):
            criar_features_temporais(df)

    def test_colunas_ausentes_e_vazias(self):
        with self.assertRaises(KeyError):
            criar_features_temporais(pd.DataFrame({"horario": ["12:00:00"]}))
        with self.assertRaisesRegex(ValueError, "vazio"):
            criar_features_temporais(pd.DataFrame(columns=[
                "horario", "data_inversa", "dia_semana",
            ]))

    def test_colisao_de_coluna(self):
        df = self.montar_df()
        df["hora"] = 12
        with self.assertRaisesRegex(ValueError, "hora"):
            criar_features_temporais(df)


class TestExplodirTracadoVia(unittest.TestCase):
    def test_valor_unico_multiplos_e_espacos(self):
        df = pd.DataFrame({
            "tracado_via": [
                "Reta",
                "Reta; Curva",
                " Curva ; Viaduto ",
            ],
        })

        resultado = explodir_tracado_via(df)

        self.assertIn("tracado_reta", resultado.columns)
        self.assertIn("tracado_curva", resultado.columns)
        self.assertIn("tracado_viaduto", resultado.columns)
        self.assertEqual(resultado["tracado_reta"].tolist(), [1, 1, 0])
        self.assertEqual(resultado["tracado_curva"].tolist(), [0, 1, 1])
        self.assertEqual(resultado["tracado_viaduto"].tolist(), [0, 0, 1])
        self.assertTrue(all(resultado[col].dtype == "int8" for col in COLUNAS_TRACADO))
        self.assertTrue(resultado[list(COLUNAS_TRACADO)].isna().sum().sum() == 0)

    def test_ordem_fixa_e_vocabulario_fixo(self):
        df = pd.DataFrame({"tracado_via": ["Reta"]})
        resultado = explodir_tracado_via(df)

        self.assertEqual(
            tuple(resultado.columns[-len(COLUNAS_TRACADO):]),
            COLUNAS_TRACADO,
        )
        self.assertEqual(len(COLUNAS_TRACADO), 11)
        self.assertEqual(len(TRACADO_VALORES_CONHECIDOS), 12)

    def test_valores_raros_nunca_vistos_e_ausente(self):
        df = pd.DataFrame({
            "tracado_via": [
                "Túnel",
                "Desvio Temporário",
                "Novo Traçado",
                None,
            ],
        })

        resultado = explodir_tracado_via(df)

        self.assertEqual(resultado["tracado_outros"].tolist(), [1, 1, 1, 0])
        self.assertNotIn("tracado_desvio_temporario", resultado.columns)
        self.assertNotIn("tracado_tunel", resultado.columns)
        self.assertTrue(resultado[list(COLUNAS_TRACADO)].isna().sum().sum() == 0)

    def test_sem_nulos_e_sem_mutacao(self):
        df = pd.DataFrame({
            "tracado_via": ["Reta", "Curva; Ponte", None],
            "alvo_fatal": [1, 0, 1],
        })
        antes = df.copy(deep=True)

        resultado = explodir_tracado_via(df)

        pd.testing.assert_frame_equal(df, antes)
        self.assertIn("alvo_fatal", resultado.columns)
        self.assertTrue(resultado[list(COLUNAS_TRACADO)].notna().all().all())

    def test_independencia_por_linha(self):
        df = pd.DataFrame(
            {"tracado_via": ["Reta", "Curva; Túnel", "Viaduto"]},
            index=[10, 20, 30],
        )
        completo = explodir_tracado_via(df)

        uma_linha = explodir_tracado_via(df.loc[[20]])

        pd.testing.assert_frame_equal(
            uma_linha,
            completo.loc[[20]],
            check_dtype=True,
        )

    def test_colunas_ausentes_e_vazias(self):
        with self.assertRaises(KeyError):
            explodir_tracado_via(pd.DataFrame({"outra": ["Reta"]}))
        with self.assertRaisesRegex(ValueError, "vazio"):
            explodir_tracado_via(pd.DataFrame(columns=["tracado_via"]))

    def test_colisao_de_coluna(self):
        df = pd.DataFrame({"tracado_via": ["Reta"], "tracado_reta": [1]})
        with self.assertRaisesRegex(ValueError, "tracado_reta"):
            explodir_tracado_via(df)

    def test_dois_valores_raros_contam_apenas_um_em_outros(self):
        df = pd.DataFrame({
            "tracado_via": [
                "Desvio Temporário; Túnel",
                "Desvio Temporário",
                "Túnel",
            ],
        })

        resultado = explodir_tracado_via(df)

        self.assertEqual(resultado["tracado_outros"].tolist(), [1, 1, 1])
        self.assertEqual(int(resultado["tracado_outros"].sum()), 3)
        self.assertEqual(resultado["tracado_outros"].dtype, "int8")


if __name__ == "__main__":
    unittest.main()
