"""Ponte para o rea-video (github.com/JuneYaooo/rea-video, Apache-2.0): análise profunda de um vídeo de referência.

O rea-video diz, plano a plano, se a imagem foi FILMADA, gerada por IA, feita em CÓDIGO (motion/template), 3D,
tela gravada ou foto com zoom; mede legendas (tempo, cor, contorno, entrada), stickers, cortes × batida, separa
voz / música / efeitos e monta o pacote VIDEO.md (leitura em camadas, gasta poucos tokens).

No estúdio ele REFORÇA o modo APRENDER (references/aprender-viral.md); não substitui `analisar_referencia.py`
(que continua medindo gancho, cortes e volume e gera as folhas). Aqui só o que é grátis e local:
  - sem `--vlm` por padrão: quem olha os quadros é o Diretor (Claude), pelo `review` → `apply-review`;
  - nunca chama `remake-run` / capsule-cinema (pago) nem `plan` de refilmagem: refazer é com o roteador do estúdio;
  - aprender = estrutura e técnica, nunca copiar roteiro, marca, personagens ou imagens de terceiros.

O rea-video fica no próprio ambiente (tem opencv-python-headless, que briga com o opencv-python da skill):
  git clone https://github.com/JuneYaooo/rea-video ~/rea-video
  cd ~/rea-video && py -3.13 -m venv .venv && .venv/Scripts/python -m pip install ".[ocr]"
Ou defina REA_VIDEO_BIN com o caminho do executável.

Uso:
  python rea_ponte.py onde
  python rea_ponte.py analisar <video.mp4> --slug <nome> [--vlm] [--ocr-lang en|ja|ko] [--mostrar]
  python rea_ponte.py aplicar <slug>        → depois de preencher review_answers.json
  python rea_ponte.py resumo <slug>
"""
import argparse
import os
import shutil
import subprocess
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.dirname(AQUI)
REFS = os.path.join(os.path.expanduser("~"), "estudio-video", "referencias")
INSTALAR = ("rea-video não encontrado. Instale num ambiente próprio:\n"
            "  git clone https://github.com/JuneYaooo/rea-video ~/rea-video\n"
            "  cd ~/rea-video && py -3.13 -m venv .venv && .venv/Scripts/python -m pip install \".[ocr]\"\n"
            "ou defina REA_VIDEO_BIN. Sem ele, siga só com analisar_referencia.py.")
# pagos (capsule-cinema) ou de refilmagem: fora do estúdio
PROIBIDOS = {"remake-run", "remake-plan", "remake", "plan", "drive", "capsule", "capsule-draft", "assemble", "code-remake"}


def localizar():
    """Caminho do executável do rea-video, ou None."""
    env = os.environ.get("REA_VIDEO_BIN")
    if env:
        return env if os.path.isfile(env) else None
    achado = shutil.which("rea-video")
    if achado:
        return achado
    base = os.path.join(os.path.expanduser("~"), "rea-video", ".venv")
    for rel in (("Scripts", "rea-video.exe"), ("bin", "rea-video")):
        p = os.path.join(base, *rel)
        if os.path.isfile(p):
            return p
    return None


def pasta(slug):
    return os.path.join(REFS, slug, "rea")


def comandos_analisar(binario, video, slug, vlm=False, ocr_lang=None, env_file=None):
    """Lista de comandos (sem executar). Relatório em inglês (o rea-video só faz zh/en); a ficha sai em português."""
    out = pasta(slug)
    dec = [binario]
    if vlm and env_file:
        dec += ["--env-file", env_file]
    dec += ["decompose", video, "-o", out, "--lang", "en"]
    if vlm:
        dec.append("--vlm")
    if ocr_lang:
        dec += ["--ocr-lang", ocr_lang]
    return [dec,
            [binario, "summary", os.path.join(out, "breakdown.json")],
            [binario, "review", out]]


def comandos_aplicar(binario, slug):
    out = pasta(slug)
    return [[binario, "apply-review", out, "--by", "criador-video"],
            [binario, "summary", os.path.join(out, "breakdown.json")]]


def _checar(cmds):
    for c in cmds:
        sub = [x for x in c[1:] if not x.startswith("-")][:1]
        if c[1:2] == ["--env-file"]:
            sub = [x for x in c[3:] if not x.startswith("-")][:1]
        if sub and sub[0] in PROIBIDOS:
            raise SystemExit(f"Comando '{sub[0]}' é pago ou de refilmagem: não roda pela ponte.")


def _rodar(cmds):
    env = dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONUTF8="1")
    for c in cmds:
        print("$ " + " ".join(f'"{x}"' if " " in x else x for x in c), flush=True)
        r = subprocess.run(c, env=env)
        if r.returncode != 0:
            raise SystemExit(f"rea-video parou (código {r.returncode}) em: {c[1] if len(c) > 1 else c[0]}")


def proximos_passos(slug):
    out = pasta(slug)
    return (f"\nPróximos passos (Diretor):\n"
            f"  1. Leia {os.path.join(out, 'VIDEO.md')} e, por plano, video/timeline.md; ritmo em video/rhythm.md,\n"
            f"     legendas/stickers em video/packaging.md. Não leia breakdown.json (enorme).\n"
            f"  2. Abra review_tasks.json, olhe as imagens (priority=high sempre) e preencha review_answers.json.\n"
            f"  3. python rea_ponte.py aplicar {slug}\n"
            f"  4. Leve para a ficha (memoria/referencias/{slug}.md) a seção 'Como foi feito' — ver aprender-viral.md.")


def main(argv=None):
    ap = argparse.ArgumentParser(description="Ponte para o rea-video (análise profunda de referência, grátis/local).")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("onde")
    a = sub.add_parser("analisar")
    a.add_argument("video")
    a.add_argument("--slug", required=True)
    a.add_argument("--vlm", action="store_true", help="usa o Gemini do .env da skill (gasta cota; manda o vídeo ao Google)")
    a.add_argument("--ocr-lang", choices=["en", "ja", "ko"])
    a.add_argument("--mostrar", action="store_true", help="só mostra os comandos")
    p = sub.add_parser("aplicar")
    p.add_argument("slug")
    p.add_argument("--mostrar", action="store_true")
    r = sub.add_parser("resumo")
    r.add_argument("slug")
    args = ap.parse_args(argv)

    binario = localizar()
    if args.cmd == "onde":
        print(binario or INSTALAR)
        return 0 if binario else 1
    if not binario:
        print(INSTALAR)
        return 1

    if args.cmd == "analisar":
        if not os.path.isfile(args.video):
            raise SystemExit(f"Vídeo não encontrado: {args.video} (link? baixe antes com analisar_referencia.py)")
        env_file = os.path.join(SKILL, ".env") if args.vlm else None
        if env_file and not os.path.isfile(env_file):
            env_file = None  # o rea-video lê GEMINI_API_KEY do ambiente
        cmds = comandos_analisar(binario, os.path.abspath(args.video), args.slug, args.vlm, args.ocr_lang, env_file)
        _checar(cmds)
        if args.mostrar:
            for c in cmds:
                print(" ".join(c))
            return 0
        os.makedirs(pasta(args.slug), exist_ok=True)
        _rodar(cmds)
        print(proximos_passos(args.slug))
    elif args.cmd == "aplicar":
        cmds = comandos_aplicar(binario, args.slug)
        _checar(cmds)
        if args.mostrar:
            for c in cmds:
                print(" ".join(c))
            return 0
        _rodar(cmds)
    elif args.cmd == "resumo":
        _rodar([[binario, "summary", os.path.join(pasta(args.slug), "breakdown.json")]])
    return 0


if __name__ == "__main__":
    sys.exit(main())
