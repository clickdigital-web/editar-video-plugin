import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import conferir  # noqa: E402
import cortar  # noqa: E402
import preparar  # noqa: E402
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
        self.assertIn("Voz sem tratamento", conferir.aviso_tratamento(render) or "")
        (self.trab / "audio").mkdir()
        (self.trab / "audio" / "tratamento.json").write_text('{"nivel": "forte"}', encoding="utf-8")
        self.assertIsNone(conferir.aviso_tratamento(render))

    def test_conferir_fora_de_vid_nao_avisa(self):
        self.assertIsNone(conferir.aviso_tratamento(Path(self._tmp.name) / "solto.mp4"))

    def test_url_deepfilter(self):
        self.assertTrue(preparar.url_deepfilter("windows", "AMD64").endswith("x86_64-pc-windows-msvc.exe"))
        self.assertTrue(preparar.url_deepfilter("macos", "arm64").endswith("aarch64-apple-darwin"))
        self.assertTrue(preparar.url_deepfilter("linux", "x86_64").endswith("x86_64-unknown-linux-musl"))
        self.assertIsNone(preparar.url_deepfilter("linux", "riscv64"))


if __name__ == "__main__":
    unittest.main()
