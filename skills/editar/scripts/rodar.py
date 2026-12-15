"""Executa um script do /editar-video com o Python do ambiente isolado (venv da pasta de trabalho).

Uso: python rodar.py <script> [args...]     ex.: python rodar.py transcrever vid-1/bruto
Se o ambiente ainda não existir, roda preparar.py antes (autônomo).
"""
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from comum import python_venv  # noqa: E402

if len(sys.argv) < 2:
    sys.exit(__doc__)
nome = sys.argv[1].removesuffix(".py")
script = Path(__file__).parent / f"{nome}.py"
if not script.exists():
    sys.exit(f"Script não encontrado: {script}")
py = python_venv()
if not py.exists():
    print("Ambiente Python ainda não existe: preparando...", flush=True)
    subprocess.run([sys.executable, str(Path(__file__).parent / "preparar.py")], check=True)
sys.exit(subprocess.run([str(py), str(script), *sys.argv[2:]]).returncode)
