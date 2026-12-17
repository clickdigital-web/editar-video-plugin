import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from midia import fala_sintetica  # noqa: E402
from tratar_voz import LIMIAR_FORTE_DB, cadeia_pos, escolher_nivel, medir_ruido  # noqa: E402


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
        for f in ("highpass=f=80", "equalizer", "deesser", "acompressor", "loudnorm=I=-16"):
            self.assertIn(f, c)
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


if __name__ == "__main__":
    unittest.main()
