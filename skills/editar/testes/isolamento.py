"""Importado pelos testes: ambiente (.editar-video) numa pasta temporária e sem baixar o DeepFilterNet.

Os testes usam mídia sintética (tons), que o DeepFilterNet trata como ruído; o motor é escolhido por mock
em cada teste que precisa dele.
"""
import atexit
import os
import shutil
import sys
import tempfile
from pathlib import Path

_TMP = tempfile.mkdtemp(prefix="editar-video-testes-")
os.environ["EDITAR_VIDEO_TRABALHO"] = _TMP
os.environ["PATH"] = os.pathsep.join(p for p in os.environ.get("PATH", "").split(os.pathsep)
                                     if not (Path(p) / "deep-filter").exists() and not (Path(p) / "deep-filter.exe").exists())
atexit.register(shutil.rmtree, _TMP, ignore_errors=True)

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import tratar_voz  # noqa: E402

tratar_voz._TENTOU_BAIXAR = True  # nada de download nos testes
