import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import isolamento  # noqa: E402,F401  (ambiente em pasta temporária, sem rede)

from comum import info_midia  # noqa: E402
from comum import ler_json  # noqa: E402
from escolher_sons import (conferir_escolha, gerar_pagina, historico, interpretar, ler_candidatos, previa_sob_fala,  # noqa: E402
                           registrar)
from midia import fala_sintetica, trilha_sintetica  # noqa: E402


def montar_vid(raiz: Path, dur_video: float = 12, com_licenca: bool = True) -> Path:
    vid = raiz / "padaria-sol" / "vid-1"
    trab = vid / "trabalho"
    _, palavras = fala_sintetica(trab / "cortado.mp4", dur=dur_video)
    (trab / "cortado.palavras.json").write_text(json.dumps(palavras), encoding="utf-8")
    for n in ("a", "b", "c"):
        trilha_sintetica(trab / "musica" / f"{n}.mp3", dur=20)
    for n in ("whoosh", "whoosh-short", "pop", "click", "glitch-1"):
        trilha_sintetica(trab / "sons" / f"{n}.mp3", dur=1)
    lic = "Pixabay Content License" if com_licenca else ""
    cand = {
        "trilhas": [{"arquivo": f"trabalho/musica/{n}.mp3", "nome": f"Faixa {n.upper()}", "licenca": lic,
                     "origem": "https://exemplo/x", "autor": "Autor", "inicioFonte": 1.0, "bpm": 110}
                    for n in ("a", "b", "c")],
        "efeitos": [{"categoria": "Whoosh", "arquivo": "trabalho/sons/whoosh.mp3", "nome": "whoosh", "licenca": "CC0",
                     "origem": "hyperframes", "autor": "Pixabay"},
                    {"categoria": "Whoosh", "arquivo": "trabalho/sons/whoosh-short.mp3", "nome": "whoosh curto",
                     "licenca": "CC0", "origem": "hyperframes", "autor": "Pixabay"},
                    {"categoria": "Pop", "arquivo": "trabalho/sons/pop.mp3", "nome": "pop", "licenca": "CC0",
                     "origem": "hyperframes", "autor": "Pixabay"},
                    {"categoria": "Pop", "arquivo": "trabalho/sons/click.mp3", "nome": "click", "licenca": "CC0",
                     "origem": "hyperframes", "autor": "Pixabay"},
                    {"categoria": "Pop", "arquivo": "trabalho/sons/glitch-1.mp3", "nome": "glitch", "licenca": "CC0",
                     "origem": "hyperframes", "autor": "Pixabay"}]}
    (trab / "sons" / "candidatos.json").write_text(json.dumps(cand, ensure_ascii=False), encoding="utf-8")
    marca = raiz / "padaria-sol" / "marca"
    marca.mkdir(parents=True)
    (marca / "padrao.md").write_text("# Padrão\n\n## Áudio\n- Usados: a.mp3, whoosh.mp3\n- Não quer: glitch-1.mp3\n\n"
                                     "## Não fazer\n- nada\n", encoding="utf-8")
    return vid


class TestEscolherSons(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.raiz = Path(self._tmp.name)

    def tearDown(self):
        self._tmp.cleanup()

    def test_rotulos(self):
        c = ler_candidatos(montar_vid(self.raiz))
        self.assertEqual([t["rotulo"] for t in c["trilhas"]], ["Trilha 1", "Trilha 2", "Trilha 3"])
        self.assertEqual([e["rotulo"] for e in c["efeitos"]], ["Whoosh A", "Whoosh B", "Pop A", "Pop B", "Pop C"])

    def test_sem_licenca_avisa_e_nao_bloqueia(self):
        vid = montar_vid(self.raiz, com_licenca=False)
        self.assertIn("confira antes de publicar", ler_candidatos(vid)["trilhas"][0]["licenca"])
        registrar(vid, "Trilha 1")
        self.assertIn("confira antes de publicar", (vid / "creditos.md").read_text(encoding="utf-8"))

    def test_arquivo_inexistente_falha(self):
        vid = montar_vid(self.raiz)
        (vid / "trabalho" / "musica" / "b.mp3").unlink()
        with self.assertRaisesRegex(ValueError, "b.mp3"):
            ler_candidatos(vid)

    def test_historico(self):
        montar_vid(self.raiz)
        h = historico(self.raiz / "padaria-sol" / "marca" / "padrao.md")
        self.assertEqual(h, {"usados": {"a.mp3", "whoosh.mp3"}, "vetados": {"glitch-1.mp3"}})
        self.assertEqual(historico(self.raiz / "nao-existe.md"), {"usados": set(), "vetados": set()})

    def test_previa_sob_fala(self):
        vid = montar_vid(self.raiz)
        trab = vid / "trabalho"
        p = previa_sob_fala(trab / "cortado.mp4", trab / "musica" / "a.mp3", 1.0, self.raiz / "p.mp3")
        self.assertAlmostEqual(info_midia(p)["duracao"], 12, delta=0.3)  # vídeo de 12 s: prévia encurta

    def test_previa_video_curto(self):
        vid = montar_vid(self.raiz, dur_video=8)
        trab = vid / "trabalho"
        p = previa_sob_fala(trab / "cortado.mp4", trab / "musica" / "a.mp3", 0, self.raiz / "p.mp3")
        self.assertAlmostEqual(info_midia(p)["duracao"], 8, delta=0.3)

    def test_pagina(self):
        vid = montar_vid(self.raiz)
        html = gerar_pagina(vid).read_text(encoding="utf-8")
        self.assertEqual(html.count("<audio"), 3 * 2 + 5)
        self.assertIn("Sem trilha", html)
        self.assertIn("usado antes", html)
        self.assertIn("o cliente não quer", html)
        self.assertNotIn(str(self.raiz), html)
        self.assertNotIn("C:\\", html)
        for src in __import__("re").findall(r'src="([^"]+)"', html):
            self.assertTrue((vid / "trabalho" / "sons" / src).exists(), src)


class TestRegistrar(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.raiz = Path(self._tmp.name)
        self.vid = montar_vid(self.raiz)
        self.cand = ler_candidatos(self.vid)
        self.padrao = self.raiz / "padaria-sol" / "marca" / "padrao.md"

    def tearDown(self):
        self._tmp.cleanup()

    def test_interpretar_flexivel(self):
        e = interpretar("trilha 2 , WHOOSH b e pop a", self.cand)
        self.assertEqual(e["trilha"]["rotulo"], "Trilha 2")
        self.assertEqual({k: v["rotulo"] for k, v in e["efeitos"].items()}, {"Whoosh": "Whoosh B", "Pop": "Pop A"})
        self.assertIsNone(interpretar("Sem trilha, Pop C", self.cand)["trilha"])
        self.assertIsNone(interpretar("nenhuma trilha", self.cand)["trilha"])

    def test_letra_e_nao_quebra(self):
        cand = {"trilhas": [], "efeitos": [{"categoria": "Whoosh", "rotulo": f"Whoosh {l}", "arquivo": f"{l}.mp3"}
                                         for l in "ABCDE"]}
        self.assertEqual(interpretar("whoosh e", cand)["efeitos"]["Whoosh"]["rotulo"], "Whoosh E")
        self.assertEqual(interpretar("whoosh a e", cand)["efeitos"]["Whoosh"]["rotulo"], "Whoosh A")

    def test_sem_trilha_explicita_obrigatoria(self):
        with self.assertRaisesRegex(ValueError, "Sem trilha"):
            interpretar("Whoosh B", self.cand)

    def test_categoria_com_caixa_diferente_vira_uma(self):
        arq = self.vid / "trabalho" / "sons" / "candidatos.json"
        dados = json.loads(arq.read_text(encoding="utf-8"))
        dados["efeitos"][3]["categoria"] = "POP"
        arq.write_text(json.dumps(dados), encoding="utf-8")
        self.assertEqual([e["rotulo"] for e in ler_candidatos(self.vid)["efeitos"]][2:],
                         ["Pop A", "Pop B", "Pop C"])

    def test_historico_sem_acento(self):
        self.padrao.write_text("## Audio\n- Usados: a.mp3\n- Nao quer: c.mp3\n", encoding="utf-8")
        self.assertEqual(historico(self.padrao), {"usados": {"a.mp3"}, "vetados": {"c.mp3"}})

    def test_render_exige_escolha(self):
        plano = {"musica": {"arquivo": "trabalho/musica/b.mp3"}}
        self.assertIn("escolher_sons", conferir_escolha(self.vid, plano))
        registrar(self.vid, "Trilha 2")
        self.assertIsNone(conferir_escolha(self.vid, plano))
        self.assertIsNone(conferir_escolha(self.vid, {}))  # sem sons nem música: nada a escolher
        import os, time
        cand = self.vid / "trabalho" / "sons" / "candidatos.json"
        futuro = time.time() + 60
        os.utime(cand, (futuro, futuro))  # candidatos novos depois da escolha
        self.assertIn("escolher_sons", conferir_escolha(self.vid, plano))

    def test_rotulo_invalido(self):
        with self.assertRaisesRegex(ValueError, "Trilha 1.*Pop C"):
            interpretar("Trilha 9", self.cand)

    def test_dois_da_mesma_categoria_falha(self):
        with self.assertRaisesRegex(ValueError, "Whoosh"):
            interpretar("Trilha 1, Whoosh A, Whoosh B", self.cand)

    def test_registrar(self):
        registrar(self.vid, "Trilha 2, Whoosh B")
        registrar(self.vid, "Trilha 2, Whoosh B")
        cred = (self.vid / "creditos.md").read_text(encoding="utf-8")
        self.assertEqual(cred.count("b.mp3"), 1)
        self.assertEqual(cred.count("whoosh-short.mp3"), 1)
        self.assertIn("Pixabay Content License", cred)
        self.assertIn("sons escolhidos: Trilha 2, Whoosh B", (self.vid / "projeto.md").read_text(encoding="utf-8"))
        self.assertTrue(historico(self.padrao)["usados"] >= {"b.mp3", "whoosh-short.mp3", "a.mp3"})
        texto = self.padrao.read_text(encoding="utf-8")
        self.assertEqual(texto.count("- Usados:"), 1)
        self.assertIn("## Não fazer", texto)
        esc = ler_json(self.vid / "trabalho" / "sons" / "escolha.json")
        self.assertEqual(esc["trilha"]["arquivo"], "trabalho/musica/b.mp3")
        self.assertEqual(esc["efeitos"]["Whoosh"]["arquivo"], "trabalho/sons/whoosh-short.mp3")

    def test_registrar_cria_linha_usados(self):
        self.padrao.write_text("# Padrão\n\n## Áudio\n- Música: calma\n\n## Tom\n- leve\n", encoding="utf-8")
        registrar(self.vid, "Sem trilha, Pop B")
        texto = self.padrao.read_text(encoding="utf-8")
        self.assertIn("- Usados: click.mp3", texto)
        self.assertLess(texto.index("- Usados:"), texto.index("## Tom"))

    def test_registrar_sem_padrao_nao_quebra(self):
        self.padrao.unlink()
        registrar(self.vid, "Trilha 1")
        self.assertTrue((self.vid / "trabalho" / "sons" / "escolha.json").exists())


if __name__ == "__main__":
    unittest.main()
