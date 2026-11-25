import unittest

import pandas as pd

from src.graficos import (
    MAX_CATEGORIAS_EXIBIDAS,
    ROTULO_NAO_INFORMADO,
    ROTULO_OUTROS,
    agrupar_categorias_raras,
    calcular_taxa_fatais_por_categoria,
    calcular_taxa_geral,
    formatar_milhar,
    gerar_comentario_padrao,
)


class TestGraficos(unittest.TestCase):
    def test_calcula_taxa_por_categoria_e_total(self):
        df = pd.DataFrame({
            "grupo": ["A", "A", "B", "B"],
            "alvo_fatal": [1, 0, 1, 1],
        })

        resumo = calcular_taxa_fatais_por_categoria(df, "grupo")

        linha_a = resumo.loc[resumo["categoria"].eq("A")].iloc[0]
        linha_b = resumo.loc[resumo["categoria"].eq("B")].iloc[0]
        self.assertEqual(int(linha_a["total"]), 2)
        self.assertEqual(int(linha_a["fatais"]), 1)
        self.assertAlmostEqual(linha_a["taxa_percentual"], 50.0)
        self.assertAlmostEqual(linha_b["taxa_percentual"], 100.0)

    def test_taxa_geral_e_categoria_unica(self):
        df = pd.DataFrame({"grupo": ["A", "A"], "alvo_fatal": [0, 1]})

        resumo = calcular_taxa_fatais_por_categoria(df, "grupo")

        self.assertEqual(len(resumo), 1)
        self.assertAlmostEqual(calcular_taxa_geral(df), 50.0)

    def test_agrupa_raras_nulos_e_outros(self):
        df = pd.DataFrame({
            "grupo": ["A", "A", "B", "C", None, "Não Informado"],
            "alvo_fatal": [1, 0, 0, 0, 1, 0],
        })

        resultado = agrupar_categorias_raras(
            df,
            "grupo",
            limiar_raras=0.30,
            max_categorias=2,
        )

        self.assertIsNot(df, resultado)
        self.assertIn(ROTULO_NAO_INFORMADO, set(resultado["grupo"]))
        self.assertIn(ROTULO_OUTROS, set(resultado["grupo"]))

    def test_nulos_e_dataframe_vazio(self):
        df = pd.DataFrame({"grupo": [None, None], "alvo_fatal": [0, 1]})
        resultado = agrupar_categorias_raras(df, "grupo")
        self.assertTrue((resultado["grupo"] == ROTULO_NAO_INFORMADO).all())

        with self.assertRaises(ValueError):
            calcular_taxa_fatais_por_categoria(
                pd.DataFrame(columns=["grupo", "alvo_fatal"]),
                "grupo",
            )

    def test_coluna_inexistente(self):
        df = pd.DataFrame({"alvo_fatal": [0, 1]})
        with self.assertRaises(KeyError):
            calcular_taxa_fatais_por_categoria(df, "grupo")

    def test_formatar_milhar(self):
        self.assertEqual(formatar_milhar(1234), "1.234")
        self.assertEqual(formatar_milhar(1234567), "1.234.567")
        self.assertEqual(formatar_milhar(12.4), "12")

    def test_comentario_e_ordenacao_independente(self):
        resumo = pd.DataFrame([
            {"categoria": "Outros", "total": 500, "fatais": 20, "taxa_percentual": 4.0},
            {"categoria": "A", "total": 1000, "fatais": 200, "taxa_percentual": 20.0},
            {"categoria": "Não informado", "total": 100, "fatais": 10, "taxa_percentual": 10.0},
            {"categoria": "B", "total": 400, "fatais": 20, "taxa_percentual": 5.0},
        ])

        texto = gerar_comentario_padrao(resumo, 10.0)

        self.assertIn("Maior taxa: `A`", texto)
        self.assertIn("Menor taxa: `B`", texto)
        self.assertIn("2.00 vezes", texto)
        self.assertIn("`Não informado`", texto)
        self.assertIn("`Outros`", texto)
        self.assertIn("100", texto)

    def test_comentario_so_com_outros(self):
        resumo = pd.DataFrame([
            {"categoria": "Outros", "total": 500, "fatais": 20, "taxa_percentual": 4.0},
        ])

        texto = gerar_comentario_padrao(resumo, 10.0)

        self.assertIn("Não há categorias explícitas", texto)
        self.assertIn("`Outros`", texto)

    def test_limite_de_dez_categorias_por_frequencia(self):
        grupos = [f"C{i:02d}" for i in range(12)]
        df = pd.DataFrame({
            "grupo": [grupo for indice, grupo in enumerate(grupos) for _ in range(indice + 1)],
            "alvo_fatal": [1 if indice % 2 == 0 else 0 for indice, _ in enumerate([None] * sum(range(1, 13)))],
        })

        resultado = agrupar_categorias_raras(
            df,
            "grupo",
            limiar_raras=0.0,
            max_categorias=MAX_CATEGORIAS_EXIBIDAS,
        )

        categorias = set(resultado["grupo"])
        self.assertEqual(len(categorias), 10)
        self.assertIn(ROTULO_OUTROS, categorias)

    def test_outros_sempre_por_ultimo(self):
        df = pd.DataFrame({
            "grupo": ["A", "A", "B", ROTULO_OUTROS],
            "alvo_fatal": [1, 0, 1, 1],
        })

        resumo = calcular_taxa_fatais_por_categoria(df, "grupo")

        self.assertEqual(resumo.iloc[-1]["categoria"], ROTULO_OUTROS)

    def test_normaliza_ausentes_sem_case_sensitive(self):
        df = pd.DataFrame({
            "grupo": ["  IGNORADO  ", "não informado", None],
            "alvo_fatal": [0, 1, 0],
        })

        resultado = agrupar_categorias_raras(df, "grupo")

        self.assertTrue((resultado["grupo"] == ROTULO_NAO_INFORMADO).all())


if __name__ == "__main__":
    unittest.main()
