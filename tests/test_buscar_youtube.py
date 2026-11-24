"""buscar_youtube.py — só vídeo Creative Commons (ou do usuário) entra no nosso vídeo. Sem rede: yt-dlp simulado.
Rodar:  python tests/test_buscar_youtube.py        (também roda com pytest)
"""
import io
import json
import os
import sys
import tempfile
from contextlib import redirect_stdout
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / "scripts"))
import buscar_youtube as by  # noqa: E402

CC = "Creative Commons Attribution license (reuse allowed)"
VIDEOS = {
    "aaaaaaaaaaa": {"id": "aaaaaaaaaaa", "title": "Praia de Castelhanos drone", "channel": "Canal Livre", "license": CC, "duration": 95,
                    "webpage_url": "https://www.youtube.com/watch?v=aaaaaaaaaaa"},
    "bbbbbbbbbbb": {"id": "bbbbbbbbbbb", "title": "Vlog Ilhabela", "channel": "Canal Comum", "license": None, "duration": 600,
                    "webpage_url": "https://www.youtube.com/watch?v=bbbbbbbbbbb"},
}


def falso(chamadas):
    def _rodar(args, timeout=180):
        chamadas.append(args)
        alvo = args[-1]
        if "--flat-playlist" in args:
            return 0, json.dumps({"entries": [{"id": k, "title": v["title"]} for k, v in VIDEOS.items()]}), ""
        vid = VIDEOS.get(alvo.split("v=")[-1])
        if "-j" in args:
            return (0, json.dumps(vid), "") if vid else (1, "", "ERROR: not available")
        destino = args[args.index("-o") + 1].replace("%(ext)s", "mp4")
        Path(destino).write_bytes(b"\x00" * 64)
        return 0, "", ""
    return _rodar


def test_busca_usa_filtro_cc_e_marca_licencas():
    chamadas = []
    by._rodar = falso(chamadas)
    with tempfile.TemporaryDirectory() as tmp, redirect_stdout(io.StringIO()) as out:
        res = by.buscar("ilhabela praia", n=5, saida=tmp)
        assert json.load(open(os.path.join(tmp, "candidatos.json"), encoding="utf-8"))[0]["ok"] is True
    assert "sp=" + by.FILTRO_CC in chamadas[0][-1], "busca padrão usa o filtro Creative Commons do YouTube"
    assert [r["ok"] for r in res] == [True, False]
    assert "OK " in out.getvalue() and "NÃO" in out.getvalue()


def test_licenca_padrao_e_recusada_sem_baixar():
    chamadas = []
    by._rodar = falso(chamadas)
    with tempfile.TemporaryDirectory() as tmp:
        try:
            by.baixar("bbbbbbbbbbb", tmp)
            raise AssertionError("devia recusar")
        except SystemExit as e:
            assert "RECUSADO" in str(e)
        assert not os.listdir(tmp) and not any("-f" in c for c in chamadas), "nada foi baixado"


def test_cc_baixa_com_credito_que_os_cortes_herdam():
    by._rodar = falso([])
    with tempfile.TemporaryDirectory() as tmp, redirect_stdout(io.StringIO()):
        arq = by.baixar("https://www.youtube.com/watch?v=aaaaaaaaaaa", tmp)
        cred = Path(arq + ".credito.txt").read_text(encoding="utf-8")
    assert arq.endswith("aaaaaaaaaaa.mp4")
    assert "Canal Livre / YouTube / Creative Commons" in cred and "watch?v=aaaaaaaaaaa" in cred


def test_video_do_usuario_com_frase_registrada():
    by._rodar = falso([])
    with tempfile.TemporaryDirectory() as tmp, redirect_stdout(io.StringIO()):
        arq = by.baixar("bbbbbbbbbbb", tmp, proprio="esse vlog é do meu canal")
        cred = Path(arq + ".credito.txt").read_text(encoding="utf-8")
    assert "uso autorizado pelo usuário: \"esse vlog é do meu canal\"" in cred


if __name__ == "__main__":
    falhas = 0
    for nome, f in list(globals().items()):
        if nome.startswith("test_") and callable(f):
            try:
                f()
                print(f"ok   {nome}")
            except Exception as e:  # noqa: BLE001
                falhas += 1
                import traceback
                traceback.print_exc()
                print(f"FALHA {nome}: {e}")
    print("TUDO OK" if not falhas else f"{falhas} FALHA(S)")
    sys.exit(1 if falhas else 0)
