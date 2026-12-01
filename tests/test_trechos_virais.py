"""trechos_virais.py — frases, heurística, Gemini simulado, fusão de sobrepostos, recorte pelo rosto. Sem rede.
Rodar:  python tests/test_trechos_virais.py        (também roda com pytest)
"""
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / "scripts"))
import trechos_virais as tv  # noqa: E402


def _palavras(texto, ini=0.0, passo=0.4, pausa_cada=8):
    ws, t = [], ini
    for i, p in enumerate(texto.split()):
        ws.append({"text": p, "start": t, "end": t + 0.3})
        t += passo + (1.0 if (i + 1) % pausa_cada == 0 else 0)
    return ws


TEXTO = ("Você sabia que a sua câmera para de gravar quando a internet cai? Quase ninguém confere isso. "
         "O erro mais comum é deixar o cartão de memória desligado. Hoje eu vou mostrar como resolver em dois minutos. "
         "Primeiro abra o aplicativo e entre nas configurações. Depois procure gravação local e ative. "
         "Pronto, agora mesmo sem internet ela continua gravando tudo. Salva esse vídeo para conferir a sua câmera.") * 2


def test_frases_quebram_em_pontuacao_e_pausa():
    fs = tv.frases(_palavras(TEXTO, pausa_cada=1000))  # sem pausas: só a pontuação quebra
    assert len(fs) > 5 and all(f["end"] > f["start"] for f in fs)
    assert fs[0]["texto"].endswith("cai?")
    com_pausa = tv.frases(_palavras(TEXTO, pausa_cada=4))  # pausa de 1 s a cada 4 palavras também quebra
    assert len(com_pausa) > len(fs)


def test_heuristica_respeita_duracao_e_gera_nota():
    fs = tv.frases(_palavras(TEXTO))
    cs = tv.candidatos_heuristica(fs, 15, 40)
    assert cs and all(15 <= c["fim"] - c["inicio"] <= 40 for c in cs)
    assert all(0 <= c["nota"] <= 100 for c in cs)
    assert tv.nota_heuristica("Você sabia? Nunca faça esse erro! 90% erram", 10) > tv.nota_heuristica("então é isso aí", 10)


def test_gemini_simulado_encaixa_nas_frases_e_funde_sobrepostos():
    fs = tv.frases(_palavras(TEXTO))
    resp = [{"inicio": fs[0]["start"] + 0.5, "fim": fs[3]["end"] - 0.2, "nota": 90, "categoria": "gancho",
             "gancho": "Sua câmera para sem internet?", "motivo": "pergunta + medo"},
            {"inicio": fs[0]["start"] + 1.0, "fim": fs[3]["end"], "nota": 70, "categoria": "utilidade",
             "gancho": "x", "motivo": "repetido"},
            {"inicio": "lixo"}]
    cands = tv.candidatos_gemini(fs, 3, 10, 60, chamar=lambda texto: resp)
    assert len(cands) >= 2
    escolhidos = tv.escolher([tv.encaixar(c, fs, 10, 60) for c in cands], 3)
    assert escolhidos[0]["inicio"] == fs[0]["start"]  # prendeu no começo da frase
    assert sum(1 for c in escolhidos if c["nota"] == 70) == 0  # sobreposto de nota menor saiu


def test_recorte_pelo_rosto():
    assert tv.x_para_corte(0.5, 16 / 9) == 0.5
    assert tv.x_para_corte(0.0, 16 / 9) == 0.0 and tv.x_para_corte(1.0, 16 / 9) == 1.0
    assert 0.2 < tv.x_para_corte(0.35, 16 / 9) < 0.35
    assert tv.x_para_corte(0.3, 9 / 16) == 0.5  # já é vertical


def test_janelas_longas_com_sobra():
    fs = [{"start": i * 10.0, "end": i * 10.0 + 8, "texto": "f"} for i in range(120)]  # 20 min
    js = tv.janelas(fs, tam=480, sobra=30)
    assert len(js) == 3 and js[1][0]["start"] < js[0][-1]["end"]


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
                print("FALHA", nome, repr(e))
    sys.exit(1 if falhas else 0)
