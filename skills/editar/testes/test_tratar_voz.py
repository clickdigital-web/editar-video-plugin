import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from comum import info_midia, ler_json  # noqa: E402
from midia import fala_sintetica, video_sem_audio  # noqa: E402
from tratar_voz import (LIMIAR_FORTE_DB, _rms_db, cadeia_pos, escolher_nivel, loudness_integrado, medir_ruido,
                        tratar)  # noqa: E402


class TestPuro(unittest.TestCase):
    def test_escolher_nivel(self):
        self.assertEqual(escolher_nivel(-70, "auto"), "leve")
        self.assertEqual(escolher_nivel(-40, "auto"), "forte")
        self.assertEqual(escolher_nivel(-40, "leve"), "leve")
        self.assertEqual(escolher_nivel(-70, "desligado"), "desligado")
        with self.assertRaises(ValueError):
            escolher_nivel(-40, "médio")

    def test_cadeia_pos(self):
        c = cadeia_pos("forte")
        for f in ("highpass=f=80", "equalizer", "deesser", "acompressor"):
            self.assertIn(f, c)
        self.assertNotIn("loudnorm", c)  # normalização dinâmica sobe o ruído nas pausas
        self.assertLess(c.index("highpass"), c.index("deesser"))
        self.assertLess(c.index("deesser"), c.index("acompressor"))


class TestMedicao(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp = Path(self._tmp.name)

    def tearDown(self):
        self._tmp.cleanup()

    def test_mede_ruido_nos_intervalos(self):
        limpo = medir_ruido(*fala_sintetica(self.tmp / "a.mp4", ruido_amp=0.0005))
        sujo = medir_ruido(*fala_sintetica(self.tmp / "b.mp4", ruido_amp=0.02))
        self.assertLess(limpo, LIMIAR_FORTE_DB)
        self.assertGreater(sujo, LIMIAR_FORTE_DB)

    def test_mede_sem_palavras(self):
        arq, _ = fala_sintetica(self.tmp / "c.mp4", ruido_amp=0.02)
        self.assertGreater(medir_ruido(arq, None), LIMIAR_FORTE_DB)
        self.assertLess(medir_ruido(arq, None), -25)  # não confunde com o tom (~ -13 dB)


def _sha(p: Path) -> str:
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


class TestPontaAPonta(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.trab = Path(self._tmp.name) / "cliente" / "vid-1" / "trabalho"
        self.cortado, self.palavras = fala_sintetica(self.trab / "cortado.mp4", ruido_amp=0.02)
        (self.trab / "cortado.palavras.json").write_text(json.dumps(self.palavras), encoding="utf-8")
        self.dur = info_midia(self.cortado)["duracao"]

    def tearDown(self):
        self._tmp.cleanup()

    def _snr(self, arq):
        return _rms_db(arq, 0.5, 1.0) - medir_ruido(arq, self.palavras)

    def test_trata_e_guarda_original(self):
        r = tratar(self.cortado, "auto")
        self.assertTrue((self.trab / "cortado.sem-tratamento.mp4").exists())
        self.assertEqual(r["nivel"], "forte")
        self.assertIn(r["motor"], ("deepfilternet", "arnndn", "afftdn"))
        info = info_midia(self.cortado)
        self.assertAlmostEqual(info["duracao"], self.dur, delta=0.05)
        self.assertEqual(info["codec_video"], "h264")
        # a normalização muda o nível absoluto; o que importa é a fala ficar mais acima do ruído
        orig = self.trab / "cortado.sem-tratamento.mp4"
        self.assertGreater(self._snr(self.cortado), self._snr(orig) + 4)
        d = info_midia(self.trab / "audio" / "antes-depois.mp3")["duracao"]
        self.assertAlmostEqual(d, 10, delta=0.3)
        self.assertEqual(ler_json(self.trab / "audio" / "tratamento.json")["nivel"], "forte")
        self.assertAlmostEqual(loudness_integrado(self.cortado), -16, delta=1.5)

    def test_rodar_duas_vezes_usa_original(self):
        tratar(self.cortado)
        ruido_1 = medir_ruido(self.cortado, self.palavras)
        tratar(self.cortado)
        self.assertEqual(ler_json(self.trab / "audio" / "tratamento.json")["fonte"], "cortado.sem-tratamento.mp4")
        self.assertAlmostEqual(medir_ruido(self.cortado, self.palavras), ruido_1, delta=1.0)

    def test_desligado_nao_muda(self):
        h = _sha(self.cortado)
        r = tratar(self.cortado, "desligado")
        self.assertEqual(_sha(self.cortado), h)
        self.assertEqual(r["nivel"], "desligado")

    def test_desligado_depois_de_tratar_restaura(self):
        h = _sha(self.cortado)
        tratar(self.cortado, "forte")
        tratar(self.cortado, "desligado")
        self.assertEqual(_sha(self.cortado), h)

    def test_sem_audio_pula(self):
        v = video_sem_audio(Path(self._tmp.name) / "v2" / "trabalho" / "cortado.mp4")
        self.assertEqual(tratar(v)["nivel"], "sem-audio")

    def test_motor_afftdn_forcado(self):
        with mock.patch("tratar_voz.motor_disponivel", return_value="afftdn"):
            self.assertEqual(tratar(self.cortado)["motor"], "afftdn")

    def test_deepfilter_falha_cai_para_proximo(self):
        with mock.patch("tratar_voz.motor_disponivel", return_value="deepfilternet"), \
             mock.patch("tratar_voz.caminho_deepfilter", return_value=Path("nao-existe-deep-filter.exe")):
            self.assertIn(tratar(self.cortado)["motor"], ("arnndn", "afftdn"))


if __name__ == "__main__":
    unittest.main()
