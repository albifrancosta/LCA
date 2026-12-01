"""Escolhe, num vídeo longo, os trechos com mais chance de viralizar como Short — e prepara os cortes para o editor.

Ideia do AI-Youtube-Shorts-Generator (github.com/Anil-matcha/AI-Youtube-Shorts-Generator, MIT), modo local:
transcrição (faster-whisper, já no estúdio) → o Gemini dá nota a cada trecho (gancho, revelação, conflito, opinião forte,
frase de efeito, história, utilidade, emoção) com o motivo e a frase de abertura → trechos sobrepostos são fundidos
pela nota → reenquadramento 9:16 seguindo o rosto (OpenCV) → `cortes.json` no formato do `editor.py cortes`.

Sem Gemini (ou --sem-ia): nota por heurística (pergunta, número, palavras de tensão, densidade de fala) — mais fraca,
mas grátis e offline. Só para vídeo PRÓPRIO ou com licença (references/verdade-direitos.md): reaproveitar vídeo de
terceiros sem transformar = conteúdo reutilizado (desmonetiza, references/politicas-plataformas.md).

Uso:
  python editor.py transcrever longo.mp4 -o longo.transcript.json        (o Python que tem faster-whisper)
  python trechos_virais.py longo.mp4 longo.transcript.json -o cortes/ [--n 5] [--min 15] [--max 60] [--sem-ia] [--sem-rosto]
  python editor.py cortes longo.mp4 longo.transcript.json cortes/cortes.json -d cortes/ --modo crop
"""
import argparse
import json
import os
import re
import statistics
import sys
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

CATEGORIAS = ["gancho", "revelacao", "conflito", "opiniao", "frase", "historia", "utilidade", "emocao"]
TENSAO = re.compile(r"\b(nunca|ningu[eé]m|segredo|erro|cuidado|problema|verdade|mentira|perig\w*|"
                    r"descobri|absurdo|incr[ií]vel|pior|melhor|jamais|proibid\w*|golpe|dinheiro|gr[aá]tis)\b", re.I)
PEDIDO = """Você é editor de Shorts/Reels/TikTok. Abaixo está a transcrição (com tempos em segundos) de um trecho de vídeo.
Escolha até {n} trechos que funcionam SOZINHOS como vídeo curto (sem precisar do resto), entre {mn} e {mx} segundos,
começando numa frase que prende nos 3 primeiros segundos. Critérios: gancho forte, revelação, conflito, opinião forte,
frase de efeito, história com virada, utilidade prática, emoção. Nada de trecho que depende de contexto anterior.
Responda só JSON: lista de objetos com "inicio" e "fim" (segundos, das linhas abaixo), "nota" (0–100),
"categoria" (uma de: {cats}), "gancho" (título de até 8 palavras, em português, para a tela de abertura)
e "motivo" (1 frase dizendo por que viraliza).

TRANSCRIÇÃO:
{linhas}
"""


def frases(ws, pausa=0.6, max_s=12.0):
    out, atual = [], []
    for w in ws:
        if atual and (w["start"] - atual[-1]["end"] > pausa or w["end"] - atual[0]["start"] > max_s
                      or re.search(r"[.!?]$", atual[-1]["text"])):
            out.append(atual)
            atual = []
        atual.append(w)
    if atual:
        out.append(atual)
    return [{"start": f[0]["start"], "end": f[-1]["end"], "texto": " ".join(w["text"] for w in f)} for f in out]


def janelas(fs, tam=480.0, sobra=30.0):
    if not fs:
        return []
    out, ini = [], fs[0]["start"]
    fim_total = fs[-1]["end"]
    while ini < fim_total:
        out.append([f for f in fs if f["start"] >= ini - 1e-6 and f["end"] <= ini + tam + 1e-6])
        ini += tam - sobra
    return [j for j in out if j]


def nota_heuristica(texto, dur):
    pal = len(texto.split())
    n = 40 + min(20, 4 * texto.count("?")) + min(15, 5 * len(re.findall(r"\d", texto)) // 3)
    n += min(20, 5 * len(TENSAO.findall(texto))) + (5 if "!" in texto else 0)
    n += max(-15, min(10, (pal / max(dur, 1) - 2.2) * 8))  # fala densa segura mais
    return max(0, min(100, round(n)))


def candidatos_heuristica(fs, mn, mx):
    out = []
    for i, f in enumerate(fs):
        texto, fim = f["texto"], f["end"]
        for g in fs[i + 1:]:
            if g["end"] - f["start"] > mx:
                break
            texto += " " + g["texto"]
            fim = g["end"]
            if fim - f["start"] >= mn:
                dur = fim - f["start"]
                out.append({"inicio": f["start"], "fim": fim, "nota": nota_heuristica(texto, dur),
                            "categoria": "gancho" if "?" in f["texto"] else "utilidade",
                            "gancho": " ".join(f["texto"].split()[:8]).rstrip(",.;"),
                            "motivo": "heurística: pergunta/número/palavras de tensão/fala densa"})
    return out


def candidatos_gemini(fs, n, mn, mx, chamar=None):
    chamar = chamar or chamar_gemini
    out = []
    for j in janelas(fs):
        linhas = "\n".join(f"[{f['start']:.1f}–{f['end']:.1f}] {f['texto']}" for f in j)
        resp = chamar(PEDIDO.format(n=n, mn=mn, mx=mx, cats=", ".join(CATEGORIAS), linhas=linhas))
        for c in resp or []:
            try:
                c["inicio"], c["fim"], c["nota"] = float(c["inicio"]), float(c["fim"]), float(c.get("nota", 0))
            except (KeyError, TypeError, ValueError):
                continue
            out.append(c)
    return out


def chamar_gemini(texto):
    from tts_gemini import chave
    corpo = {"contents": [{"parts": [{"text": texto}]}],
             "generationConfig": {"responseMimeType": "application/json", "temperature": 0.3}}
    req = urllib.request.Request("https://generativelanguage.googleapis.com/v1beta/models/gemini-3.8-flash:generateContent",
                                 data=json.dumps(corpo).encode(), headers={"Content-Type": "application/json",
                                                                           "x-goog-api-key": chave()})
    with urllib.request.urlopen(req, timeout=180) as r:
        resp = json.load(r)
    d = json.loads(resp["candidates"][0]["content"]["parts"][0]["text"])
    return d if isinstance(d, list) else d.get("trechos", [])


def encaixar(c, fs, mn, mx):
    """Prende início/fim nas bordas das frases e respeita a duração."""
    ini = max([f["start"] for f in fs if f["start"] <= c["inicio"] + 0.3] or [fs[0]["start"]])
    fins = [f["end"] for f in fs if f["end"] >= c["fim"] - 0.3 and f["end"] - ini <= mx]
    fim = min(fins) if fins else max([f["end"] for f in fs if f["end"] - ini <= mx] or [ini + mn])
    if fim - ini < mn:
        mais = [f["end"] for f in fs if mn <= f["end"] - ini <= mx]
        fim = min(mais) if mais else fim
    return dict(c, inicio=round(ini, 3), fim=round(fim, 3))


def sobrepoe(a, b, limite=0.3):
    inter = max(0.0, min(a["fim"], b["fim"]) - max(a["inicio"], b["inicio"]))
    uniao = max(a["fim"], b["fim"]) - min(a["inicio"], b["inicio"])
    return uniao > 0 and inter / uniao > limite


def escolher(cands, n):
    fica = []
    for c in sorted(cands, key=lambda c: -c["nota"]):
        if not any(sobrepoe(c, f) for f in fica):
            fica.append(c)
        if len(fica) >= n:
            break
    return sorted(fica, key=lambda c: c["inicio"])


def x_do_rosto(video, ini, fim, alvo=9 / 16, amostras=24):
    """Posição horizontal do recorte (0–1, como o --x do editor) pela mediana do centro dos rostos; None sem rosto."""
    import cv2
    cap = cv2.VideoCapture(video)
    if not cap.isOpened():
        return None
    w, h = cap.get(cv2.CAP_PROP_FRAME_WIDTH), cap.get(cv2.CAP_PROP_FRAME_HEIGHT)
    if not w or not h or w / h <= alvo + 1e-3:
        cap.release()
        return 0.5
    det = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
    centros = []
    for i in range(amostras):
        cap.set(cv2.CAP_PROP_POS_MSEC, (ini + (fim - ini) * (i + 0.5) / amostras) * 1000)
        ok, q = cap.read()
        if not ok:
            continue
        cinza = cv2.cvtColor(cv2.resize(q, (int(w * 360 / h), 360)), cv2.COLOR_BGR2GRAY)
        rostos = det.detectMultiScale(cinza, 1.1, 5, minSize=(30, 30))
        if len(rostos):
            x, _, rw, _ = max(rostos, key=lambda r: r[2] * r[3])
            centros.append((x + rw / 2) / cinza.shape[1])
    cap.release()
    if not centros:
        return None
    return x_para_corte(statistics.median(centros), w / h, alvo)


def x_para_corte(centro, prop_video, alvo=9 / 16):
    """Centro do rosto (fração da largura) → --x do editor ((iw-W)*x)."""
    largura_corte = alvo / prop_video  # fração da largura que cabe no 9:16
    if largura_corte >= 1:
        return 0.5
    return round(min(1.0, max(0.0, (centro - largura_corte / 2) / (1 - largura_corte))), 3)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("video")
    ap.add_argument("transcript")
    ap.add_argument("-o", "--saida", required=True)
    ap.add_argument("--n", type=int, default=5)
    ap.add_argument("--min", type=float, default=15.0)
    ap.add_argument("--max", type=float, default=60.0)
    ap.add_argument("--sem-ia", action="store_true", help="só heurística (grátis, offline)")
    ap.add_argument("--sem-rosto", action="store_true", help="não procura rosto (recorte central)")
    a = ap.parse_args(argv)

    from editor import ler_palavras
    fs = frases(ler_palavras(a.transcript))
    if not fs:
        sys.exit("transcrição sem palavras")
    fonte = "heurística"
    cands = []
    if not a.sem_ia:
        try:
            cands = candidatos_gemini(fs, a.n, a.min, a.max)
            fonte = "Gemini"
        except (SystemExit, Exception) as e:  # noqa: BLE001 — sem chave/cota: segue grátis
            print(f"aviso: Gemini indisponível ({str(e)[:100]}) — usando heurística")
    if not cands:
        cands = candidatos_heuristica(fs, a.min, a.max)
        fonte = "heurística"
    trechos = escolher([encaixar(c, fs, a.min, a.max) for c in cands], a.n)
    os.makedirs(a.saida, exist_ok=True)
    cortes, md = [], [f"# Trechos virais — {os.path.basename(a.video)} ({fonte})", "",
                      "| # | tempo | nota | categoria | gancho | motivo |", "|---|---|---|---|---|---|"]
    for i, t in enumerate(trechos, 1):
        x = None if a.sem_rosto else x_do_rosto(a.video, t["inicio"], t["fim"])
        cortes.append({"nome": f"corte-{i:02d}", "start": t["inicio"], "end": t["fim"], "x": 0.5 if x is None else x,
                       "titulo": t.get("gancho"), "nota": t["nota"], "categoria": t.get("categoria"),
                       "motivo": t.get("motivo"), "rosto": x is not None})
        md.append(f"| {i} | {t['inicio']:.1f}–{t['fim']:.1f} s ({t['fim'] - t['inicio']:.0f} s) | {t['nota']:.0f} | "
                  f"{t.get('categoria', '')} | {t.get('gancho', '')} | {t.get('motivo', '')} |")
    json.dump(cortes, open(os.path.join(a.saida, "cortes.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    open(os.path.join(a.saida, "trechos.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")
    print("\n".join(md))
    print(f"\n→ {os.path.join(a.saida, 'cortes.json')}  ·  próximo: editor.py cortes {a.video} {a.transcript} "
          f"{os.path.join(a.saida, 'cortes.json')} -d {a.saida} --modo crop")
    return 0


if __name__ == "__main__":
    sys.exit(main())
