import unittest
from pathlib import Path

import pandas as pd
from streamlit.testing.v1 import AppTest

from app.analise_dados import VARIAVEIS, preparar_analise


class TestAnaliseGrafica(unittest.TestCase):
    def setUp(self):
        self.dados = pd.DataFrame({
            "uf": ["PE", "PE", "BA", "BA"],
            "pessoas": [1, 3, 2, 4],
            "alvo_fatal": [0, 1, 0, 0],
        })

    def test_recorte_pe_e_taxa_usam_somente_registros_de_pe(self):
        resultado = preparar_analise(self.dados, "Pernambuco", "uf")
        self.assertEqual(resultado["total"], 2)
        self.assertEqual(resultado["fatais"], 1)
        self.assertEqual(resultado["taxa"], 50)
        self.assertEqual(resultado["resumo"]["categoria"].tolist(), ["PE"])

    def test_distribuicao_numerica_preserva_classes_e_medianas(self):
        resultado = preparar_analise(self.dados, "Pernambuco", "pessoas")
        self.assertEqual(resultado["medianas"], {0: 1.0, 1: 3.0})

    def test_variaveis_incluem_as_14_selecionadas_na_issue_9(self):
        esperadas = {"uf", "br", "municipio", "tipo_acidente", "fase_dia", "tipo_pista", "tracado_via", "uso_solo", "delegacia", "uop", "km", "pessoas", "veiculos", "latitude"}
        self.assertEqual(set(VARIAVEIS), esperadas)

    def test_pagina_navega_e_muda_recorte_e_variavel(self):
        app = AppTest.from_file(str(Path(__file__).resolve().parent.parent / "app" / "app.py"), default_timeout=120).run()
        app.switch_page("pages/analise_grafica.py").run()
        self.assertFalse(app.exception)
        total_brasil = app.metric[0].value
        app.selectbox[0].select("Pernambuco").run()
        app.selectbox[1].select("pessoas").run()
        self.assertFalse(app.exception)
        self.assertNotEqual(total_brasil, app.metric[0].value)
        self.assertEqual(app.metric[0].value, "2.455")
