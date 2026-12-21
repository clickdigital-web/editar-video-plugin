import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent.parent / "scripts"
sys.path.insert(0, str(SCRIPTS))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import isolamento  # noqa: E402,F401  (ambiente em pasta temporária, sem rede)

from variar_estilo import anteriores, conferir, igual, ler_assinatura, sugestoes  # noqa: E402


def receita(vid: Path, **eixos):
    vid.mkdir(parents=True, exist_ok=True)
    linhas = ["# Receita de estilo — x", "", "## Assinatura de estilo", "> nota"]
    linhas += [f"- {k}: {v}" for k, v in eixos.items()]
    linhas += ["", "## Ritmo", "- gancho: isto não é da assinatura"]
    (vid / "receita.md").write_text("\n".join(linhas) + "\n", encoding="utf-8")


BASE = dict(gancho="Pergunta direta", estrutura="lista", ritmo="médio (plano 2,5 s)",
            legenda="palavra a palavra com pop", transicoes="zoom punch, corte seco",
            efeitos="PalavraGigante, TelaDividida", broll="pontual", trilha="lo-fi 90 BPM (faixa-a.mp3)",
            sons="whoosh, pop")


class VariarEstilo(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.cli = Path(self.tmp.name) / "padaria"

    def tearDown(self):
        self.tmp.cleanup()

    def test_le_so_a_secao_e_ignora_placeholders(self):
        receita(self.cli / "vid-1", gancho="pergunta", Transição="whip pan", ritmo="…")
        a = ler_assinatura(self.cli / "vid-1" / "receita.md")
        self.assertEqual(a, {"gancho": "pergunta", "transicoes": "whip pan"})

    def test_igualdade(self):
        self.assertTrue(igual("ritmo", "Médio (plano 2,5 s)", "medio (plano 2 s)"))
        self.assertFalse(igual("ritmo", "médio", "acelerado"))
        self.assertTrue(igual("efeitos", "A, B, C", "b, c"))
        self.assertFalse(igual("efeitos", "A, B, C, D", "D, E, F"))

    def test_ordem_e_corte_pelo_atual(self):
        for n in (1, 2, 10, 11):
            receita(self.cli / f"vid-{n}", gancho=f"g{n}")
        hist = anteriores(self.cli, "vid-11", 3)
        self.assertEqual([n for n, _ in hist], ["vid-10", "vid-2", "vid-1"])

    def test_copia_do_anterior_e_barrada(self):
        receita(self.cli / "vid-1", **BASE)
        hist = anteriores(self.cli, "vid-2", 3)
        motivos = conferir(dict(BASE), hist)
        self.assertTrue(any("gancho igual" in m for m in motivos))
        self.assertTrue(any("trilha repetida" in m for m in motivos))
        self.assertTrue(any("eixos iguais" in m for m in motivos))

    def test_variacao_suficiente_passa(self):
        receita(self.cli / "vid-1", **BASE)
        novo = dict(BASE, gancho="antes e depois", estrutura="storytelling", ritmo="acelerado (plano 1,2 s)",
                    legenda="karaokê com destaque", trilha="pop animado 120 BPM (faixa-b.mp3)",
                    transicoes="whip pan, wipe na cor da marca")
        self.assertEqual(conferir(novo, anteriores(self.cli, "vid-2", 3)), [])

    def test_trilha_de_tres_videos_atras_tambem_conta(self):
        receita(self.cli / "vid-1", **BASE)
        receita(self.cli / "vid-2", gancho="x", trilha="outra")
        receita(self.cli / "vid-3", gancho="y", trilha="mais outra")
        novo = dict(BASE, gancho="z", estrutura="storytelling")
        motivos = conferir(novo, anteriores(self.cli, "vid-4", 3))
        self.assertTrue(any("trilha repetida do vid-1" in m for m in motivos))

    def test_assinatura_incompleta(self):
        self.assertTrue(any("incompleta" in m for m in conferir({"gancho": "x"}, [])))

    def test_sugestoes_tiram_o_que_ja_foi_usado(self):
        receita(self.cli / "vid-1", **BASE)
        s = sugestoes(anteriores(self.cli, "vid-2", 3))
        self.assertNotIn("pergunta direta", s["gancho"])
        self.assertNotIn("médio (plano 2–3 s)", s["ritmo"])
        self.assertIn("acelerado (plano 1–1,5 s)", s["ritmo"])
        self.assertNotIn("zoom punch", s["transicoes"])

    def test_cli_conferir_sai_com_1_quando_parecido(self):
        receita(self.cli / "vid-1", **BASE)
        receita(self.cli / "vid-2", **BASE)
        r = subprocess.run([sys.executable, str(SCRIPTS / "variar_estilo.py"), str(self.cli), "--atual", "vid-2",
                            "--conferir"], capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("PARECIDO_DEMAIS", r.stdout)


if __name__ == "__main__":
    unittest.main()
