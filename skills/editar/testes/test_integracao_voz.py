import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import isolamento  # noqa: E402,F401  (ambiente em pasta temporária, sem rede)

import conferir  # noqa: E402
import cortar  # noqa: E402
import preparar  # noqa: E402
import tratar_voz  # noqa: E402
from midia import fala_sintetica  # noqa: E402


class TestIntegracao(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.vid = Path(self._tmp.name) / "cliente" / "vid-1"
        self.trab = self.vid / "trabalho"
        self.trab.mkdir(parents=True)

    def tearDown(self):
        self._tmp.cleanup()

    def _edl(self):
        fala_sintetica(self.vid / "bruto" / "take.mp4", dur=6)
        edl = {"formato": {"largura": 320, "altura": 240, "fps": 30},
               "segmentos": [{"fonte": "bruto/take.mp4", "inicio": 0, "fim": 4}]}
        (self.trab / "edl.json").write_text(json.dumps(edl), encoding="utf-8")
        return self.trab / "edl.json"

    def test_cortar_apaga_backup_antigo(self):
        edl = self._edl()
        (self.trab / "cortado.sem-tratamento.mp4").write_bytes(b"velho")
        (self.trab / "audio").mkdir()
        (self.trab / "audio" / "tratamento.json").write_text("{}", encoding="utf-8")
        with mock.patch.object(sys, "argv", ["cortar", str(edl)]):
            cortar.main()
        self.assertTrue((self.trab / "cortado.mp4").exists())
        self.assertFalse((self.trab / "cortado.sem-tratamento.mp4").exists())
        self.assertFalse((self.trab / "audio" / "tratamento.json").exists())

    def test_cortar_preview_nao_apaga(self):
        edl = self._edl()
        (self.trab / "cortado.sem-tratamento.mp4").write_bytes(b"velho")
        with mock.patch.object(sys, "argv", ["cortar", str(edl), "--preview"]):
            cortar.main()
        self.assertTrue((self.trab / "cortado.sem-tratamento.mp4").exists())

    def test_conferir_avisa_sem_tratamento(self):
        render = self.trab / "render.mp4"
        (self.trab / "cortado.palavras.json").write_text('[{"palavra": "oi", "inicio": 0, "fim": 1}]', encoding="utf-8")
        self.assertIn("Voz sem tratamento", conferir.aviso_tratamento(render) or "")
        (self.trab / "audio").mkdir()
        (self.trab / "audio" / "tratamento.json").write_text('{"nivel": "forte"}', encoding="utf-8")
        self.assertIsNone(conferir.aviso_tratamento(render))

    def test_conferir_montagem_nao_avisa(self):
        # sem fala (montagem): não há voz para tratar — o aviso empurraria redução de ruído em b-roll/música
        self.assertIsNone(conferir.aviso_tratamento(self.trab / "render.mp4"))
        (self.trab / "cortado.palavras.json").write_text("[]", encoding="utf-8")
        self.assertIsNone(conferir.aviso_tratamento(self.trab / "render.mp4"))

    def test_conferir_fora_de_vid_nao_avisa(self):
        self.assertIsNone(conferir.aviso_tratamento(Path(self._tmp.name) / "solto.mp4"))

    def test_tratar_mantem_sincronia_em_corte_com_varios_trechos(self):
        # cortado.mp4 juntado de vários trechos AAC: cada um traz amostras de "priming" que a extração ingênua emenda,
        # atrasando a voz em relação à imagem (bug real: ~200 ms num corte de 57 s).
        fala_sintetica(self.vid / "bruto" / "take.mp4", dur=12)
        segs = [{"fonte": "bruto/take.mp4", "inicio": i * 1.5, "fim": i * 1.5 + 1.2} for i in range(8)]
        edl = {"formato": {"largura": 320, "altura": 240, "fps": 30}, "segmentos": segs}
        (self.trab / "edl.json").write_text(json.dumps(edl), encoding="utf-8")
        with mock.patch.object(sys, "argv", ["cortar", str(self.trab / "edl.json")]):
            cortar.main()
        cortado = self.trab / "cortado.mp4"

        def dur_audio(p):
            r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a:0", "-show_entries", "stream=duration",
                                "-of", "csv=p=0", str(p)], capture_output=True, text=True)
            return float(r.stdout.strip())

        antes = dur_audio(cortado)
        for motor in ("arnndn", "afftdn"):
            with mock.patch("tratar_voz.motor_disponivel", return_value=motor):
                tratar_voz.tratar(cortado, "forte")
            self.assertAlmostEqual(dur_audio(cortado), antes, delta=0.03, msg=motor)

    def test_url_deepfilter(self):
        self.assertTrue(preparar.url_deepfilter("windows", "AMD64").endswith("x86_64-pc-windows-msvc.exe"))
        self.assertTrue(preparar.url_deepfilter("macos", "arm64").endswith("aarch64-apple-darwin"))
        self.assertTrue(preparar.url_deepfilter("linux", "x86_64").endswith("x86_64-unknown-linux-musl"))
        self.assertIsNone(preparar.url_deepfilter("linux", "riscv64"))

    def test_download_falho_nao_deixa_resto(self):
        with mock.patch("preparar.pasta_ambiente", return_value=Path(self._tmp.name)), \
             mock.patch("preparar.urllib.request.urlretrieve", side_effect=OSError("sem rede")):
            preparar.baixar_deepfilter()
        self.assertEqual(list((Path(self._tmp.name) / "bin").glob("*")), [])

    def test_sha_errado_e_descartado(self):
        def falso(url, destino):
            Path(destino).write_bytes(b"binario adulterado")
        with mock.patch("preparar.pasta_ambiente", return_value=Path(self._tmp.name)), \
             mock.patch("preparar.sistema", return_value="windows"), \
             mock.patch("preparar.platform.machine", return_value="AMD64"), \
             mock.patch("preparar.urllib.request.urlretrieve", side_effect=falso):
            preparar.baixar_deepfilter()
        self.assertEqual(list((Path(self._tmp.name) / "bin").glob("*")), [])


if __name__ == "__main__":
    unittest.main()
