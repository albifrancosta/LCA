"""Trava da entrevista (briefing.py) — regra do usuário de 2026-11-24: nada é produzido sem entrevista aprovada.
Sem rede: a narração é chamada de verdade e precisa parar ANTES de qualquer chamada à API.
Rodar:  python tests/test_briefing.py        (também roda com pytest)
"""
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

AQUI = Path(__file__).resolve().parent
SCRIPTS = AQUI.parent / "scripts"
sys.path.insert(0, str(SCRIPTS))
import briefing  # noqa: E402


def _projeto(tmp, nome="2026-11-24-teste"):
    briefing.PROJETOS = os.path.normcase(os.path.join(tmp, "estudio-video", "projetos"))
    base = os.path.join(tmp, "estudio-video", "projetos", nome)
    os.makedirs(base, exist_ok=True)
    return base


def _preencher(base):
    saida = []
    for linha in Path(base, "BRIEFING.md").read_text(encoding="utf-8").splitlines():
        campo = next((k for k in briefing.CAMPOS if linha.startswith(f"| {k} |")), None)
        saida.append(f"| {campo} | resposta de {campo} |" if campo else linha)
    Path(base, "BRIEFING.md").write_text("\n".join(saida) + "\n", encoding="utf-8")


def _bloqueia(caminho):
    try:
        briefing.exigir(caminho, "teste")
    except SystemExit as e:
        return str(e)
    return None


def test_sem_briefing_bloqueia_e_fora_do_estudio_nao():
    with tempfile.TemporaryDirectory() as tmp:
        base = _projeto(tmp)
        assert "não existe" in _bloqueia(os.path.join(base, "assets", "voz"))
        assert _bloqueia(os.path.join(tmp, "outra-pasta", "voz")) is None, "fora de estudio-video/projetos não trava"
        assert _bloqueia(os.path.join(base, "amostra", "assets", "voz")) is None, "amostra faz parte da entrevista"


def test_campos_vazios_e_aprovacao():
    with tempfile.TemporaryDirectory() as tmp:
        base = _projeto(tmp)
        briefing.modelo(base, "noticia")
        msg = _bloqueia(base)
        assert "proporcao" in msg and "duracao_s" in msg and "imagens" in msg and "aprovação" in msg
        _preencher(base)
        msg = _bloqueia(base)
        assert "campo" not in msg and "aprovação" in msg, "campos ok, falta só o aprovado do usuário"
        briefing.registrar(base, "Aprovado pelo usuário", "aprovado, pode produzir")
        assert _bloqueia(os.path.join(base, "remotion", "out")) is None
        assert briefing.ler(base)["_aprovado"] == "aprovado, pode produzir"


def test_dispensa_explicita_libera():
    with tempfile.TemporaryDirectory() as tmp:
        base = _projeto(tmp)
        briefing.registrar(base, "Entrevista dispensada pelo usuário", "não precisa de entrevista, faz direto")
        assert _bloqueia(base) is None


def test_narracao_e_mixagem_reais_param_antes_da_api():
    """tts_gemini.py e mixar_comercial.py num projeto sem briefing: saem com ⛔ e não chamam nada."""
    with tempfile.TemporaryDirectory() as tmp:
        base = os.path.join(tmp, "estudio-video", "projetos", "2026-11-24-sem-entrevista")
        os.makedirs(base)
        Path(base, "falas.json").write_text(json.dumps([{"id": "n01", "voz": "Charon", "texto": "teste"}]), encoding="utf-8")
        env = {**os.environ, "USERPROFILE": tmp, "HOME": tmp, "GEMINI_API_KEY": "chave-falsa-nao-usar", "PYTHONIOENCODING": "utf-8"}
        r = subprocess.run([sys.executable, str(SCRIPTS / "tts_gemini.py"), "falas.json", "-o", "assets/voz"], cwd=base, env=env,
                           capture_output=True, text=True, encoding="utf-8", timeout=60)
        assert r.returncode != 0 and "bloqueada" in (r.stderr + r.stdout), r.stderr[-400:]
        assert not os.path.exists(os.path.join(base, "assets", "voz", "n01.wav"))
        r = subprocess.run([sys.executable, str(SCRIPTS / "mixar_comercial.py"), "--video", "x.mp4", "--falas", "falas.json", "--voz", "v",
                            "--duracao", "5", "-o", "entrega/x.mp4"], cwd=base, env=env, capture_output=True, text=True, encoding="utf-8", timeout=60)
        assert r.returncode != 0 and "mixagem bloqueada" in (r.stderr + r.stdout), r.stderr[-400:]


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
