import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import isolamento  # noqa: E402,F401  (ambiente em pasta temporária, sem rede)

from baixar_referencia import classificar_falha, ja_anotado, normalizar  # noqa: E402
from buscar_referencias import alvo_tiktok, alvo_youtube, filtrar, ler_saida, locais, tabela  # noqa: E402


class BaixarReferencia(unittest.TestCase):
    def test_numero_vira_anuncio_da_biblioteca_meta(self):
        self.assertEqual(normalizar(" 1969365634025553 "), "https://www.facebook.com/ads/library/?id=1969365634025553")
        self.assertEqual(normalizar("https://youtu.be/x"), "https://youtu.be/x")

    def test_instagram_sem_login_orienta_sem_navegador(self):
        codigo, orientacao = classificar_falha(
            "https://www.instagram.com/reel/abc/",
            "ERROR: [Instagram] abc: Instagram sent an empty media response. use --cookies-from-browser")
        self.assertEqual(codigo, "PEDE_LOGIN")
        self.assertIn("Biblioteca de Anúncios", orientacao)
        self.assertIn("Não abra navegador", orientacao)

    def test_anuncio_de_imagem(self):
        codigo, _ = classificar_falha("https://www.facebook.com/ads/library/?id=1",
                                      "ERROR: [facebook:ads] 1: No video formats found!")
        self.assertEqual(codigo, "SEM_VIDEO")

    def test_fontes_sem_repeticao(self):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "fontes.md"
            self.assertFalse(ja_anotado(f, "https://a"))
            f.write_text("- `x.mp4` ← https://a\n", encoding="utf-8")
            self.assertTrue(ja_anotado(f, "https://a"))
            self.assertFalse(ja_anotado(f, "https://ab"))


class BuscarReferencias(unittest.TestCase):
    SAIDA = ("https://www.youtube.com/shorts/a\tCurto | bom\t40\t1000\tCanal A\n"
             "https://www.youtube.com/watch?v=b\tLongo\t600\t99999\tCanal B\n"
             "https://www.youtube.com/shorts/c\tSem duração\tNA\tNA\tNA\n"
             "https://www.youtube.com/shorts/a\tCurto | bom\t40\t1000\tCanal A\n"
             "WARNING: algo\n")

    def test_filtra_longos_repetidos_e_ordena_por_views(self):
        itens = filtrar(ler_saida(self.SAIDA, "youtube"), max_duracao=90, n=10)
        self.assertEqual([i["url"][-1] for i in itens], ["a", "c"])
        self.assertIsNone(itens[1]["duracao"])
        self.assertEqual(itens[1]["autor"], "")

    def test_alvos(self):
        self.assertEqual(alvo_tiktok("@marca"), "https://www.tiktok.com/@marca")
        self.assertEqual(alvo_youtube("@canal"), "https://www.youtube.com/@canal/shorts")
        self.assertEqual(alvo_youtube("https://www.youtube.com/@canal/shorts/"), "https://www.youtube.com/@canal/shorts")

    def test_tabela_nao_quebra_com_barra(self):
        linha = tabela(ler_saida(self.SAIDA, "youtube")[:1]).splitlines()[-1]
        self.assertEqual(linha.count("|"), 8)

    def test_locais_ignora_o_proprio_destino_e_le_a_origem(self):
        with tempfile.TemporaryDirectory() as d:
            cli = Path(d) / "cli"
            for n in ("vid-1", "vid-2"):
                (cli / n / "referencias").mkdir(parents=True)
                (cli / n / "referencias" / f"{n}.mp4").write_bytes(b"")
            (cli / "vid-1" / "referencias" / "fontes.md").write_text("- `vid-1.mp4` ← https://tiktok/x\n",
                                                                     encoding="utf-8")
            itens = locais(cli, cli / "vid-2" / "referencias")
            self.assertEqual(len(itens), 1)
            self.assertEqual(itens[0]["autor"], "https://tiktok/x")


if __name__ == "__main__":
    unittest.main()
