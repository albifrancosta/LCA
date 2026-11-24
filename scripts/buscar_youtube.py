"""Vídeos do YouTube para usar NOS NOSSOS vídeos — só os que a licença permite. Custo zero.

Pedido do usuário (2026-11-24): "pesquisar no youtube sobre o tema, baixar o vídeo e fazer cortes nele".
Regra: só entra no nosso vídeo o que tem licença **Creative Commons** (o YouTube marca "Creative Commons Attribution
license (reuse allowed)") ou o que o usuário declara ser dele/autorizado por escrito (`--proprio`). Vídeo com a licença
padrão do YouTube é recusado no download (direito autoral, Content ID, strike) — use-o só como referência de estilo
no modo APRENDER, sem reaproveitar trechos.

Uso:
  python buscar_youtube.py buscar "ilhabela praia" [--n 12] [--todos] [--saida <projeto>/assets/youtube]
      → busca com o filtro Creative Commons do YouTube e CONFERE a licença de cada vídeo (OK = pode usar)
        --todos: busca sem o filtro (mostra a licença de cada um; o download continua só para OK)
  python buscar_youtube.py baixar <id|url> --saida <projeto>/assets/youtube [--max-altura 1080]
      → baixa MP4 + <id>.mp4.credito.txt (título · canal · licença · link). Licença fora de CC é recusada.
  python buscar_youtube.py baixar <id|url> --saida … --proprio "o vídeo é do meu canal"   → frase do usuário vai para o crédito

Depois, os cortes usam as ferramentas que já existem (o crédito acompanha cada trecho):
  python buscar_arquivo.py filmes falas <arquivo.mp4> palavra …     → onde a palavra é dita (+ folha de quadros)
  python buscar_arquivo.py filmes cortes <arquivo.mp4> <início s> [dur]
  python buscar_arquivo.py filmes recortar <arquivo.mp4> <a s> <b s> <trecho.mp4>   → <trecho>.mp4.credito.txt herdado
Na tela: crédito curto "Vídeo: <canal> / YouTube / CC BY" enquanto o trecho aparece; completo na descrição.
Precisa de yt-dlp atualizado (o YouTube muda sempre): `python -m pip install -U yt-dlp`.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys

FILTRO_CC = "EgIwAQ%253D%253D"  # parâmetro "sp" do YouTube = filtro Creative Commons
ID_RX = re.compile(r"^[A-Za-z0-9_-]{11}$")


def ytdlp():
    """Comando do yt-dlp: o módulo deste Python (atualizável por pip) ou o executável do PATH."""
    try:
        import yt_dlp  # noqa: F401
        return [sys.executable, "-m", "yt_dlp"]
    except ImportError:
        exe = shutil.which("yt-dlp")
        if not exe:
            sys.exit("yt-dlp não encontrado — instale/atualize com `python -m pip install -U yt-dlp`")
        return [exe]


def _rodar(args, timeout=180):
    r = subprocess.run(ytdlp() + args, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout)
    return r.returncode, r.stdout, r.stderr


def licenca_ok(lic):
    return bool(lic) and "creative commons" in lic.lower()


def url_de(alvo):
    return f"https://www.youtube.com/watch?v={alvo}" if ID_RX.match(alvo) else alvo


def metadados(alvo):
    """Dados do vídeo (título, canal, licença, duração…) ou {"erro": …}."""
    cod, out, err = _rodar(["-j", "--skip-download", "--no-warnings", url_de(alvo)], timeout=120)
    if cod != 0 or not out.strip():
        msg = (err.strip().splitlines() or ["sem resposta"])[-1]
        if "not available on this app" in msg or "Sign in" in msg:
            msg += " — yt-dlp desatualizado? rode `python -m pip install -U yt-dlp`"
        return {"erro": msg[:300]}
    d = json.loads(out.splitlines()[0])
    return {k: d.get(k) for k in ("id", "title", "channel", "uploader", "license", "duration", "webpage_url", "upload_date", "width", "height")}


def buscar(tema, n=12, todos=False, saida=None):
    from urllib.parse import quote_plus
    url = f"ytsearch{n}:{tema}" if todos else f"https://www.youtube.com/results?search_query={quote_plus(tema)}&sp={FILTRO_CC}"
    cod, out, err = _rodar(["--flat-playlist", "--playlist-end", str(n), "-J", "--no-warnings", url])
    if cod != 0 or not out.strip():
        sys.exit(f"busca falhou: {(err.strip().splitlines() or ['sem resposta'])[-1][:300]}")
    entradas = (json.loads(out).get("entries") or [])[:n]
    res = []
    for i, e in enumerate(entradas, 1):
        m = metadados(e["id"])
        ok = licenca_ok(m.get("license"))
        res.append({**m, "id": e["id"], "titulo_busca": e.get("title"), "ok": ok})
        lic = m.get("license") or m.get("erro") or "licença padrão do YouTube (não reutilizável)"
        print(f"{i:2} {'OK ' if ok else 'NÃO'} {e['id']}  {int(m.get('duration') or e.get('duration') or 0):>5}s  "
              f"{(m.get('channel') or e.get('channel') or '')[:24]:24}  {(m.get('title') or e.get('title') or '')[:60]}")
        print(f"      licença: {lic}")
    if saida:
        os.makedirs(saida, exist_ok=True)
        json.dump(res, open(os.path.join(saida, "candidatos.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("\nOK = Creative Commons (pode cortar com crédito) · NÃO = só como referência de estilo, não entra no vídeo")
    return res


def credito(m, proprio=None):
    lic = m.get("license") if licenca_ok(m.get("license")) else f"uso autorizado pelo usuário: \"{proprio}\""
    return (f"\"{m.get('title')}\" — {m.get('channel') or m.get('uploader')} / YouTube / {lic}\n"
            f"{m.get('webpage_url') or url_de(m.get('id', ''))}\n")


def baixar(alvo, saida, max_altura=1080, proprio=None):
    m = metadados(alvo)
    if m.get("erro"):
        sys.exit(f"não consegui ler o vídeo: {m['erro']}")
    if not licenca_ok(m.get("license")) and not proprio:
        sys.exit(f"RECUSADO: \"{m.get('title')}\" tem {m.get('license') or 'a licença padrão do YouTube'} — não pode entrar no "
                 "nosso vídeo. Procure com `buscar` (filtro CC) ou, se o vídeo é do usuário/autorizado, passe "
                 "--proprio \"<frase do usuário>\".")
    os.makedirs(saida, exist_ok=True)
    destino = os.path.join(saida, f"{m['id']}.%(ext)s")
    fmt = f"bv*[height<={max_altura}][ext=mp4]+ba[ext=m4a]/b[height<={max_altura}][ext=mp4]/b[height<={max_altura}]"
    cod, out, err = _rodar(["-f", fmt, "--merge-output-format", "mp4", "--no-playlist", "--no-warnings", "-o", destino, url_de(alvo)],
                           timeout=1800)
    arq = os.path.join(saida, f"{m['id']}.mp4")
    if cod != 0 or not os.path.exists(arq):
        sys.exit(f"download falhou: {(err.strip().splitlines() or ['?'])[-1][:300]}")
    open(arq + ".credito.txt", "w", encoding="utf-8").write(credito(m, proprio))
    json.dump(m, open(arq + ".json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{arq}\ncrédito: {credito(m, proprio).splitlines()[0]}")
    return arq


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("buscar"); b.add_argument("tema"); b.add_argument("--n", type=int, default=12)
    b.add_argument("--todos", action="store_true", help="sem o filtro CC do YouTube (o download continua só para CC)")
    b.add_argument("--saida")
    d = sub.add_parser("baixar"); d.add_argument("alvo"); d.add_argument("--saida", required=True)
    d.add_argument("--max-altura", type=int, default=1080)
    d.add_argument("--proprio", help="frase do usuário dizendo que o vídeo é dele ou autorizado por escrito")
    a = ap.parse_args()
    if a.cmd == "buscar":
        buscar(a.tema, a.n, a.todos, a.saida)
    else:
        baixar(a.alvo, a.saida, a.max_altura, a.proprio)


if __name__ == "__main__":
    main()
