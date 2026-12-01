"""Perfil do canal (canal dark / série): identidade fixa + variação obrigatória entre episódios.

Ideia do "niche profile" do Verticals (github.com/rushindrasinha/youtube-shorts-pipeline, MIT), adaptada ao estúdio:
cada etapa (entrevista, roteiro, gancho, kit, publicação) lê o mesmo perfil, e o perfil guarda o histórico para
impedir o padrão "inautêntico/repetitivo" que desmonetiza (references/politicas-plataformas.md).

Perfis ficam em %USERPROFILE%\\estudio-video\\canais\\<slug>.json (dados do usuário — fora do repositório).

Uso:
  python canal.py modelo <slug> --nicho "casa inteligente e segurança"   → cria o perfil para preencher na entrevista
  python canal.py checar <slug>                                          → o que falta preencher
  python canal.py mostrar <slug> | listar
  python canal.py formato <slug>                → sugere formato e fórmula de gancho que NÃO repetem os últimos vídeos
  python canal.py variacao <slug> --formato lista --gancho alerta --titulo "…"   → avisa se repete (código 1)
  python canal.py registrar <slug> --formato lista --gancho alerta --titulo "…" --video entrega/x.mp4 [--data ISO]
  python canal.py hoje <slug> [--data AAAA-MM-DD]  → quantos já agendados no dia × max_por_dia
"""
import argparse
import datetime as dt
import difflib
import json
import os
import re
import sys

PASTA = os.environ.get("CRIADOR_VIDEO_CANAIS") or os.path.join(os.path.expanduser("~"), "estudio-video", "canais")

FORMATOS_PADRAO = ["dica-alerta", "erro-comum", "comparativo", "lista-de-compra", "mito-ou-verdade",
                   "historia-curta", "passo-a-passo", "antes-depois", "pergunta-do-publico"]
GANCHOS_PADRAO = [
    {"formula": "alerta", "modelo": "Se você tem {coisa}, pare tudo e confira isso."},
    {"formula": "erro", "modelo": "O erro que {X}% das pessoas cometem com {coisa}."},
    {"formula": "contraste", "modelo": "{A} de R$ {x} contra {B} de R$ {y}: a diferença é uma só."},
    {"formula": "segredo", "modelo": "O que a loja não te conta sobre {coisa}."},
    {"formula": "pergunta", "modelo": "Sua {coisa} grava quando a internet cai?"},
    {"formula": "historia", "modelo": "Ele achou que a casa estava segura. Até as 3 da manhã."},
]

MODELO = {
    "nome": "?", "slug": "", "intuito": "canal_dark", "nicho": "?", "publico": "?",
    "plataformas": ["youtube_shorts", "instagram_reels", "tiktok"],
    "identidade": {"estilo_id": "?", "paleta": "?", "voz": "?", "legenda": "palavra a palavra com destaque",
                   "assinatura": "?"},
    "roteiro": {"tom": "?", "ritmo": "rápido, sem enrolação, um fato por frase", "palavras_por_s": 2.6,
                "ganchos": GANCHOS_PADRAO, "ctas": ["?"],
                "proibidas": ["se inscreva e ative o sininho", "fala galera", "compre pelo meu link para eu ganhar"]},
    "visual": {"assuntos": [], "evitar": ["foto de banco genérica", "marca ou logo de terceiros inventado"]},
    "formatos": FORMATOS_PADRAO,
    "variacao": {"nao_repetir_formato_em": 2, "nao_repetir_gancho_em": 3, "titulo_parecido_max": 0.75,
                 "comparar_ultimos": 5},
    "afiliado": {"usa": "?", "programas": [], "links": {}, "aviso_legenda": "#publi · link de afiliado",
                 "aviso_video": "Link de afiliado na descrição", "parceria_paga": True},
    "publicacao": {"rota": "?", "perfil_uploadpost": "", "horarios": ["18:00"], "max_por_dia": 1,
                   "rotulo_ia": "auto", "aprovacao": "semana"},
    "historico": [],
}
OBRIGATORIOS = ["nome", "nicho", "publico", "identidade.estilo_id", "identidade.voz", "roteiro.tom", "roteiro.ctas",
                "afiliado.usa", "publicacao.rota"]


def caminho(slug):
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]{1,60}", slug or ""):
        sys.exit("slug inválido: use letras minúsculas, números e hífen (ex.: casa-segura)")
    return os.path.join(PASTA, f"{slug}.json")


def ler(slug):
    p = caminho(slug)
    if not os.path.exists(p):
        sys.exit(f"canal '{slug}' não existe — crie com: canal.py modelo {slug} --nicho \"…\"")
    return json.load(open(p, encoding="utf-8"))


def gravar(c):
    os.makedirs(PASTA, exist_ok=True)
    p = caminho(c["slug"])
    tmp = p + ".tmp"
    json.dump(c, open(tmp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    os.replace(tmp, p)
    return p


def valor(c, campo):
    v = c
    for k in campo.split("."):
        v = v.get(k) if isinstance(v, dict) else None
    return v


def pendencias(c):
    falta = []
    for campo in OBRIGATORIOS:
        v = valor(c, campo)
        vazio = v in (None, "", [], {}) or (isinstance(v, str) and v.strip().startswith("?")) \
            or (isinstance(v, list) and all(isinstance(x, str) and x.strip().startswith("?") for x in v))
        if vazio:
            falta.append(campo)
    af = c.get("afiliado", {})
    if str(af.get("usa", "")).lower() in ("sim", "true", "1") and not af.get("aviso_legenda"):
        falta.append("afiliado.aviso_legenda (link de afiliado exige #publi — CONAR)")
    if c.get("publicacao", {}).get("rota") == "uploadpost" and not c["publicacao"].get("perfil_uploadpost"):
        falta.append("publicacao.perfil_uploadpost (nome do perfil no Upload-Post)")
    return falta


def ultimos(c, n=None):
    n = n or c.get("variacao", {}).get("comparar_ultimos", 5)
    return c.get("historico", [])[-n:]


def checar_variacao(c, formato=None, gancho=None, titulo=None):
    """Lista de avisos (vazia = varia o suficiente)."""
    v = c.get("variacao", {})
    hist = c.get("historico", [])
    avisos = []
    nf, ng = v.get("nao_repetir_formato_em", 2), v.get("nao_repetir_gancho_em", 3)
    if formato and formato in [h.get("formato") for h in hist[-nf:]]:
        avisos.append(f"formato '{formato}' já foi usado nos últimos {nf} vídeos")
    if gancho and gancho in [h.get("gancho") for h in hist[-ng:]]:
        avisos.append(f"fórmula de gancho '{gancho}' já foi usada nos últimos {ng} vídeos")
    if titulo:
        lim = v.get("titulo_parecido_max", 0.75)
        for h in ultimos(c):
            r = difflib.SequenceMatcher(None, titulo.lower(), (h.get("titulo") or "").lower()).ratio()
            if r >= lim:
                avisos.append(f"título {r:.0%} parecido com \"{h.get('titulo')}\" — risco de conteúdo repetitivo")
    return avisos


def sugerir(c):
    hist = c.get("historico", [])
    v = c.get("variacao", {})
    usados_f = [h.get("formato") for h in hist[-v.get("nao_repetir_formato_em", 2):]]
    usados_g = [h.get("gancho") for h in hist[-v.get("nao_repetir_gancho_em", 3):]]
    contagem = {f: sum(1 for h in hist if h.get("formato") == f) for f in c.get("formatos", [])}
    formatos = sorted([f for f in c.get("formatos", []) if f not in usados_f], key=lambda f: contagem[f])
    ganchos = [g["formula"] for g in c.get("roteiro", {}).get("ganchos", []) if g["formula"] not in usados_g]
    return {"formatos": formatos[:3], "ganchos": ganchos[:3]}


def no_dia(c, dia):
    return [h for h in c.get("historico", []) if str(h.get("data", ""))[:10] == dia]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("modelo"); s.add_argument("slug"); s.add_argument("--nicho", default="?"); s.add_argument("--nome", default="?")
    s = sub.add_parser("checar"); s.add_argument("slug")
    s = sub.add_parser("mostrar"); s.add_argument("slug")
    sub.add_parser("listar")
    s = sub.add_parser("formato"); s.add_argument("slug")
    for nome in ("variacao", "registrar"):
        s = sub.add_parser(nome); s.add_argument("slug")
        s.add_argument("--formato"); s.add_argument("--gancho"); s.add_argument("--titulo")
        if nome == "registrar":
            s.add_argument("--video", required=True); s.add_argument("--data")
    s = sub.add_parser("hoje"); s.add_argument("slug"); s.add_argument("--data")
    a = ap.parse_args(argv)

    if a.cmd == "modelo":
        p = caminho(a.slug)
        if os.path.exists(p):
            sys.exit(f"{p} já existe — edite ou rode `checar`")
        c = json.loads(json.dumps(MODELO))
        c.update(slug=a.slug, nicho=a.nicho, nome=a.nome)
        print(f"{gravar(c)} criado — preencha na entrevista (Ramo CANAL DARK). Falta: {', '.join(pendencias(c))}")
    elif a.cmd == "checar":
        falta = pendencias(ler(a.slug))
        print("✅ perfil completo" if not falta else "⛔ falta: " + ", ".join(falta))
        return 1 if falta else 0
    elif a.cmd == "mostrar":
        print(json.dumps(ler(a.slug), ensure_ascii=False, indent=1))
    elif a.cmd == "listar":
        if not os.path.isdir(PASTA):
            print("nenhum canal ainda"); return 0
        for f in sorted(os.listdir(PASTA)):
            if f.endswith(".json"):
                c = json.load(open(os.path.join(PASTA, f), encoding="utf-8"))
                print(f"{c['slug']}: {c.get('nome')} · {c.get('nicho')} · {len(c.get('historico', []))} vídeos")
    elif a.cmd == "formato":
        print(json.dumps(sugerir(ler(a.slug)), ensure_ascii=False))
    elif a.cmd == "variacao":
        av = checar_variacao(ler(a.slug), a.formato, a.gancho, a.titulo)
        print("✅ varia o suficiente" if not av else "⚠️ " + "\n⚠️ ".join(av))
        return 1 if av else 0
    elif a.cmd == "registrar":
        c = ler(a.slug)
        av = checar_variacao(c, a.formato, a.gancho, a.titulo)
        data = a.data or dt.datetime.now().astimezone().isoformat(timespec="seconds")
        c.setdefault("historico", []).append({"data": data, "formato": a.formato, "gancho": a.gancho,
                                              "titulo": a.titulo, "video": a.video, "avisos": av})
        gravar(c)
        print(f"registrado em {a.slug}" + ("" if not av else " (com avisos: " + "; ".join(av) + ")"))
    elif a.cmd == "hoje":
        c = ler(a.slug)
        dia = a.data or dt.date.today().isoformat()
        n, m = len(no_dia(c, dia)), c.get("publicacao", {}).get("max_por_dia", 1)
        print(f"{dia}: {n} de {m} vídeos")
        return 1 if n >= m else 0
    return 0


if __name__ == "__main__":
    sys.exit(main())
