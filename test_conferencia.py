import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent / "conferencia"))
import conferir_trechos as ct
import fontes
import triagem_numeros as tn

TEXTO = "The median thickness was 0.48 mg/cm2 in the group using the pump dispenser."


def linha(**mudancas):
    base = dict(id="1", grandeza="massa aplicada", valor="0,48", natureza="medido",
                doi_ou_url="10.1234/teste", local_exato="Resultados",
                trecho_literal="median thickness was 0.48 mg/cm2 in the group")
    return base | mudancas


class Conferencia(unittest.TestCase):
    def conferir(self, alcance="completo", texto=TEXTO, **mudancas):
        return ct.conferir_linha(linha(**mudancas), alcance, texto)

    def test_linha_certa(self):
        self.assertEqual(self.conferir(), ("sim", []))

    def test_valor_que_o_trecho_nao_prova(self):
        situacao, problemas = self.conferir(valor="0,75")
        self.assertEqual(situacao, "sim")
        self.assertIn("0.75", problemas[0])

    def test_calculado_nao_exige_resultado_no_trecho(self):
        self.assertEqual(self.conferir(valor="0,96", natureza="calculado")[1], [])

    def test_trecho_inventado(self):
        situacao, problemas = self.conferir(
            trecho_literal="volunteers applied exactly 0.48 grams on each forearm twice")
        self.assertEqual(situacao, "nao")
        self.assertTrue(problemas)

    def test_sem_texto_integral_nao_acusa_nem_aprova(self):
        for alcance, texto in (("resumo", "outro assunto"), ("falha", ""), ("sem_acesso", "")):
            self.assertEqual(self.conferir(alcance, texto), ("nao_conferido", []))

    def test_fps_com_metodo_de_uvapf(self):
        self.assertTrue(self.conferir(grandeza="FPS", metodo="ISO 24443")[1])

    def test_doi_dentro_de_frase(self):
        self.assertEqual(fontes.extrair_doi("(ver 10.1016/s0378-5173(02)00462-3)."),
                         "10.1016/s0378-5173(02)00462-3")

    def test_versao_mais_nova_do_artigo_certo(self):
        chaves = ["PMC12.2/PMC12.2.txt", "PMC12.10/PMC12.10.txt", "PMC123.11/PMC123.11.txt"]
        self.assertEqual(fontes.escolher_versao(chaves, "PMC12", "txt"), chaves[1])

    def test_falha_de_rede_nao_vira_sem_acesso(self):
        with mock.patch.object(fontes, "abrir", side_effect=TimeoutError):
            self.assertEqual(fontes.baixar("10.1234/teste"), ("falha", ""))

    def test_numeros_distintivos(self):
        self.assertEqual(tn.numeros_da_afirmacao("Tabela 12, 2025: 0,48 mg/cm2 e 310 nm, n = 20"),
                         {0.48, 310.0})
        self.assertEqual(tn.numeros_da_afirmacao("28,947 e 0,125"), {28947.0, 0.125})

    def test_referencias_ficam_fora(self):
        xml = "<body><p>0.48</p></body><ref-list><ref>9.99</ref></ref-list>"
        self.assertEqual(tn.numeros_da_fonte(fontes.corpo_xml(xml)), {0.48})

    def test_acaso_usa_outro_artigo(self):
        self.assertEqual(tn.acaso([("a", {1.5})], {"a": {1.5}, "b": {2.5}}), 0)
        self.assertIsNone(tn.acaso([("a", {1.5})], {"a": {1.5}}))


if __name__ == "__main__":
    unittest.main()
