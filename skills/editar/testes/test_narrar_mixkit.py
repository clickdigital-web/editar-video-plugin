import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import isolamento  # noqa: E402,F401

import buscar_sons  # noqa: E402
import narrar  # noqa: E402
from comum import info_midia  # noqa: E402
from conferir import aviso_tratamento  # noqa: E402
from midia import trilha_sintetica  # noqa: E402

CARTAO = '''<div data-test-id="audio-player" data-audio-player-preview-url-value="https://assets.mixkit.co/{u}"
 data-audio-player-item-id-value="{i}"></div><h2 class="item-grid-card__title">
 {t}
 </h2>{x}'''


def ouvidas(*palavras):
    return [{"palavra": p, "inicio": float(i), "fim": i + 0.8} for i, p in enumerate(palavras)]


class TestAlinhar(unittest.TestCase):
    def test_numero_transcrito_em_algarismo(self):
        pal, igual = narrar.alinhar("Vendi três mil reais, tá?", ouvidas("Vendi", "3.000", "reais", "tá"))
        self.assertEqual([p["palavra"] for p in pal], ["Vendi", "três", "mil", "reais,", "tá?"])
        self.assertEqual((pal[1]["inicio"], pal[2]["fim"]), (1.0, 1.8))
        self.assertTrue(all(a["fim"] <= b["inicio"] for a, b in zip(pal, pal[1:])))
        self.assertAlmostEqual(igual, 0.6)

    def test_palavra_que_a_transcricao_perdeu(self):
        pal, _ = narrar.alinhar("um dois três", ouvidas("um", "três"))
        self.assertEqual((pal[1]["inicio"], pal[1]["fim"]), (0.8, 1.0))

    def test_sem_fala(self):
        with self.assertRaises(ValueError):
            narrar.alinhar("oi", [])


class TestNarrar(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.vid = Path(self._tmp.name) / "cliente" / "vid-1"
        self.audio = trilha_sintetica(Path(self._tmp.name) / "voz.mp3", dur=3) or Path(self._tmp.name) / "voz.mp3"
        (narrar.pasta_voz(self.vid) / "roteiro.txt").write_text("Olá mundo", encoding="utf-8")
        for nome in ("Ana", "Beto", "Beto"):
            narrar.adicionar(self.vid, *narrar.baixar(str(self.audio)), nome, "ElevenLabs")

    def tearDown(self):
        self._tmp.cleanup()

    def usar(self, voz, **k):
        return narrar.usar(self.vid, voz, ouvir=lambda _: ouvidas("Olá", "mundo"), **k)

    def test_opcoes_e_pagina(self):
        ops = narrar.opcoes(self.vid)
        self.assertEqual([o["rotulo"] for o in ops], ["Voz 1", "Voz 2", "Voz 3"])
        self.assertEqual(len({o["arquivo"] for o in ops}), 3)
        pagina = narrar.gerar_pagina(self.vid).read_text(encoding="utf-8")
        self.assertIn("sem uso comercial", pagina)
        self.assertIn("cliente / vid-1", pagina)

    def test_usar_monta_o_cortado(self):
        d = self.usar("voz 2", respiro=1)
        cortado = self.vid / "trabalho" / "cortado.mp4"
        info = info_midia(cortado)
        self.assertEqual((info["largura"], info["altura"]), (1080, 1920))
        self.assertAlmostEqual(info["duracao"], d["duracao"], delta=0.1)
        pal = json.loads((self.vid / "trabalho" / "cortado.palavras.json").read_text(encoding="utf-8"))
        self.assertEqual(pal[0]["inicio"], narrar.INICIO)
        self.assertIsNone(aviso_tratamento(cortado))
        self.usar("Ana")  # trocar de voz não duplica o crédito
        cred = (self.vid / "creditos.md").read_text(encoding="utf-8")
        self.assertEqual(cred.count("- Narração:"), 1)
        self.assertIn("Ana", cred)

    def test_nao_apaga_corte_de_gravacao(self):
        cortado = self.vid / "trabalho" / "cortado.mp4"
        cortado.write_bytes(b"gravacao")
        with self.assertRaisesRegex(ValueError, "substituir"):
            self.usar("Voz 1")
        self.assertEqual(cortado.read_bytes(), b"gravacao")
        self.usar("Voz 1", substituir=True)

    def test_erros_claros(self):
        with self.assertRaisesRegex(ValueError, "Voz 1"):
            self.usar("Voz 9")
        with self.assertRaisesRegex(ValueError, "áudio válido"):
            narrar.adicionar(self.vid, b"<html>expirou</html>", ".mp3", "x", "ElevenLabs")
        with mock.patch.dict("os.environ"), mock.patch.object(narrar, "carregar_env", return_value={}):
            narrar.os.environ.pop("GEMINI_API_KEY", None)
            with self.assertRaisesRegex(ValueError, "GEMINI_API_KEY"):
                narrar.vozes_gemini()


class TestMixkit(unittest.TestCase):
    def test_le_cartoes(self):
        pagina = (CARTAO.format(u="active_storage/sfx/1/1-preview.mp3", i=1, t="Air &amp; woosh",
                                x='<div data-test-id="duration"> 0:02 </div>')
                  + CARTAO.format(u="music/64/64.mp3", i=64, t="Jazz", x='<p class="item-grid-music-preview__author">\n by Fulano </p>'))
        a, b = buscar_sons.ler_mixkit(pagina, "https://mixkit.co/x/", "efeito")
        self.assertEqual((a["id"], a["nome"], a["autor"], a["duracao"]), ("1", "Air & woosh", "Mixkit", "0:02"))
        self.assertEqual((b["autor"], b["audio"]), ("Fulano", "https://assets.mixkit.co/music/64/64.mp3"))

    def test_guardar_anota_credito_uma_vez(self):
        s = {"id": "1", "nome": "Air", "autor": "Mixkit", "audio": "https://assets.mixkit.co/1.mp3", "origem": "o", "licenca": "L"}
        with tempfile.TemporaryDirectory() as t, mock.patch.object(buscar_sons.requests, "get") as get:
            get.return_value.content = b"x"
            for _ in range(2):
                arq = buscar_sons.guardar(Path(t), "musica", "mk", s)
            self.assertEqual(arq.parent.name, "musica")
            self.assertEqual((Path(t) / "creditos.md").read_text(encoding="utf-8").count("mk1_air.mp3"), 1)


if __name__ == "__main__":
    unittest.main()
