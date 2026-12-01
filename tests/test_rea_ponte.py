"""rea_ponte.py — acha o rea-video, monta os comandos grátis e recusa os pagos. Sem rede e sem rea-video instalado.
Rodar:  python tests/test_rea_ponte.py        (também roda com pytest)
"""
import io
import os
import sys
import tempfile
from contextlib import redirect_stdout
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / "scripts"))
import rea_ponte as rp  # noqa: E402


def test_localizar_pelo_ambiente():
    with tempfile.TemporaryDirectory() as tmp:
        exe = os.path.join(tmp, "rea-video.exe")
        Path(exe).write_bytes(b"")
        antigo = os.environ.get("REA_VIDEO_BIN")
        os.environ["REA_VIDEO_BIN"] = exe
        try:
            assert rp.localizar() == exe
            os.environ["REA_VIDEO_BIN"] = os.path.join(tmp, "nao-existe.exe")
            assert rp.localizar() is None
        finally:
            if antigo is None:
                os.environ.pop("REA_VIDEO_BIN", None)
            else:
                os.environ["REA_VIDEO_BIN"] = antigo


def test_analisar_sem_vlm_por_padrao_e_em_ingles():
    cmds = rp.comandos_analisar("rea", "v.mp4", "teste")
    dec = cmds[0]
    assert dec[1] == "decompose" and "--vlm" not in dec and "--env-file" not in dec
    assert dec[dec.index("--lang") + 1] == "en"
    assert [c[1] for c in cmds] == ["decompose", "summary", "review"]
    assert dec[dec.index("-o") + 1].endswith(os.path.join("teste", "rea"))


def test_vlm_usa_env_file_antes_do_subcomando():
    dec = rp.comandos_analisar("rea", "v.mp4", "t", vlm=True, ocr_lang="en", env_file="x.env")[0]
    assert dec[1:3] == ["--env-file", "x.env"] and dec[3] == "decompose"
    assert "--vlm" in dec and dec[dec.index("--ocr-lang") + 1] == "en"


def test_aplicar_assina_criador_video():
    cmds = rp.comandos_aplicar("rea", "t")
    assert cmds[0][1] == "apply-review" and cmds[0][-2:] == ["--by", "criador-video"]


def test_recusa_comandos_pagos():
    for cmd in (["rea", "remake-run", "out"], ["rea", "plan", "out"], ["rea", "--env-file", "x.env", "drive", "out"]):
        try:
            rp._checar([cmd])
        except SystemExit:
            continue
        raise AssertionError(f"{cmd} deveria ser recusado")
    rp._checar(rp.comandos_analisar("rea", "v.mp4", "t", vlm=True, env_file="x.env"))  # os grátis passam


def test_sem_rea_video_explica_instalacao():
    original = rp.localizar
    rp.localizar = lambda: None
    try:
        with redirect_stdout(io.StringIO()) as out:
            assert rp.main(["onde"]) == 1
    finally:
        rp.localizar = original
    assert "git clone https://github.com/JuneYaooo/rea-video" in out.getvalue()


if __name__ == "__main__":
    import inspect
    falhas = 0
    for nome, fn in list(globals().items()):
        if nome.startswith("test_") and inspect.isfunction(fn):
            try:
                fn()
                print("ok  ", nome)
            except Exception as e:  # noqa: BLE001
                falhas += 1
                print("FALHA", nome, e)
    sys.exit(1 if falhas else 0)
