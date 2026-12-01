"""Publicação e agendamento: o estúdio envia o vídeo pronto (kit de publicação) para as redes.

Rotas:
  uploadpost — Upload-Post (api.upload-post.com): YouTube, Instagram, TikTok, Facebook… com agendamento, 1º comentário,
               parceria paga e rótulo de IA. Chave UPLOAD_POST_API_KEY (configurar.py, fora do chat).
  youtube    — API oficial do YouTube (Data API v3), ideia do Verticals (github.com/rushindrasinha/youtube-shorts-pipeline,
               MIT): vídeo sobe PRIVADO com data (publishAt) — o YouTube publica sozinho, PC pode estar desligado.
               Projeto novo na Google: tudo fica privado até a auditoria da API (o envio funciona; público, só depois).
  Postiz (instalado no seu servidor) pode entrar como 3ª rota pela API pública dele; não está implementado.

Regras do estúdio (references/politicas-plataformas.md):
  - nada é enviado sem APROVAÇÃO do usuário no chat (`aprovar --frase "<palavras dele>"`; padrão = aprovar a semana);
  - link de afiliado ⇒ legenda começa com o aviso (#publi) e o envio marca parceria paga;
  - IA realista ⇒ rótulo de IA (containsSyntheticMedia / is_ai_generated);
  - no máximo `max_por_dia` vídeos por dia por canal; mesmo pedido nunca é enviado duas vezes (Idempotency-Key).

Uso:
  python publicar.py plano entrega/kit --canal casa-segura --quando "2026-12-05 18:00" [--plataformas youtube,instagram,tiktok]
                     [--video entrega/kit/shorts.mp4] [--rota uploadpost|youtube] [--ia-realista] [--formato dica-alerta --gancho alerta]
  python publicar.py aprovar entrega/kit/publicacao.json --frase "pode agendar a semana"
  python publicar.py enviar entrega/kit/publicacao.json [--simular]
  python publicar.py youtube conectar --segredo client_secret.json     (no SEU terminal: abre o login do Google)
  python publicar.py status
"""
import argparse
import datetime as dt
import hashlib
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

CRED = os.environ.get("CRIADOR_VIDEO_CREDENCIAIS") or os.path.join(os.path.expanduser("~"), "estudio-video", "credenciais")
TOKEN_YT = os.path.join(CRED, "youtube-token.json")
ESCOPOS_YT = ["https://www.googleapis.com/auth/youtube.upload", "https://www.googleapis.com/auth/youtube.force-ssl"]
URL_UP = "https://api.upload-post.com/api/upload"
PLATAFORMAS_UP = {"youtube": "youtube", "shorts": "youtube", "instagram": "instagram", "reels": "instagram",
                  "tiktok": "tiktok", "facebook": "facebook"}


def quando_iso(texto):
    """'2026-12-05 18:00' (hora local) ou ISO completo → ISO-8601 com fuso. Recusa passado."""
    try:
        t = dt.datetime.fromisoformat(texto.strip().replace(" ", "T"))
    except ValueError:
        sys.exit(f"data inválida: {texto} (use AAAA-MM-DD HH:MM)")
    if t.tzinfo is None:
        t = t.astimezone()  # fuso do computador
    if t <= dt.datetime.now(dt.timezone.utc) + dt.timedelta(minutes=15):
        sys.exit("a data precisa estar pelo menos 15 min no futuro")
    return t.isoformat(timespec="seconds")


def ler_json(p):
    return json.load(open(p, encoding="utf-8"))


def gravar_json(p, d):
    tmp = p + ".tmp"
    json.dump(d, open(tmp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    os.replace(tmp, p)


def montar_plano(kit, canal_slug, quando, plataformas, video=None, rota=None, ia_realista=False,
                 formato=None, gancho=None):
    import canal as cn
    c = cn.ler(canal_slug) if canal_slug else None
    tx_path = os.path.join(kit, "textos.json")
    if not os.path.exists(tx_path):
        sys.exit(f"{tx_path} não existe — rode antes kit_publicacao.py … --canal {canal_slug or '<slug>'}")
    tx = ler_json(tx_path)
    video = video or os.path.join(kit, "shorts.mp4")
    if not os.path.isfile(video):
        sys.exit(f"vídeo não encontrado: {video}")
    rota = rota or (c or {}).get("publicacao", {}).get("rota") or "uploadpost"
    if rota not in ("uploadpost", "youtube"):
        sys.exit("rota precisa ser uploadpost ou youtube (manual = poste com o KIT.md)")
    plats = [p.strip().lower() for p in plataformas.split(",") if p.strip()]
    if rota == "youtube" and set(plats) - {"youtube", "shorts"}:
        sys.exit("a rota youtube só publica no YouTube — use --rota uploadpost para Instagram/TikTok/Facebook")
    titulo = (tx.get("titulo_shorts") or tx.get("capa") or "").strip()
    if not titulo or titulo.startswith("<"):
        sys.exit("textos.json sem título — edite titulo_shorts no kit")
    legenda = tx.get("legenda", "")
    hashtags = " ".join(tx.get("hashtags", []))
    afiliado = bool(tx.get("aviso_video"))
    avisos = []
    if c:
        aviso = c.get("afiliado", {}).get("aviso_legenda") or "#publi"
        if afiliado and not legenda.startswith(aviso):
            sys.exit(f"link de afiliado sem o aviso no começo da legenda ('{aviso}') — regra do CONAR; refaça o kit com --canal")
        dia = quando[:10]
        n, m = len(cn.no_dia(c, dia)), c.get("publicacao", {}).get("max_por_dia", 1)
        if n >= m:
            sys.exit(f"o canal já tem {n} vídeo(s) em {dia} (máximo {m}/dia) — escolha outro dia")
        avisos = cn.checar_variacao(c, formato, gancho, titulo)
    descricao = tx.get("descricao_youtube") or f"{legenda}\n\n{hashtags}".strip()
    capa16 = os.path.join(kit, "capa-youtube.jpg")
    plano = {
        "canal": canal_slug, "rota": rota, "plataformas": plats, "video": os.path.abspath(video),
        "capa_youtube": os.path.abspath(capa16) if os.path.exists(capa16) else None,
        "titulo": titulo[:100], "descricao": descricao[:4900], "legenda": f"{legenda}\n\n{hashtags}".strip(),
        "primeiro_comentario": tx.get("comentario_fixado", ""), "tags": [h.lstrip("#") for h in tx.get("hashtags", [])][:15],
        "quando": quando, "ia_realista": bool(ia_realista), "parceria_paga": bool(tx.get("parceria_paga", afiliado)),
        "formato": formato, "gancho": gancho, "avisos_variacao": avisos, "aprovado": None, "envios": [],
    }
    plano["chave_idempotencia"] = hashlib.sha256(
        (sha_arquivo(video) + quando + ",".join(sorted(plats))).encode()).hexdigest()[:40]
    return plano


def sha_arquivo(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for bloco in iter(lambda: f.read(1 << 20), b""):
            h.update(bloco)
    return h.hexdigest()


def resumo(p):
    linhas = [f"Rota {p['rota']} → {', '.join(p['plataformas'])} em {p['quando']}",
              f"Título: {p['titulo']}", f"Vídeo: {p['video']}",
              f"Rótulo de IA: {'sim' if p['ia_realista'] else 'não'} · parceria paga: {'sim' if p['parceria_paga'] else 'não'}",
              "Legenda:", p["legenda"]]
    if p.get("avisos_variacao"):
        linhas += ["⚠️ " + a for a in p["avisos_variacao"]]
    return "\n".join(linhas)


# ---------------------------------------------------------------- Upload-Post
def campos_uploadpost(p, perfil):
    dados = [("user", perfil), ("title", p["titulo"]), ("description", p["descricao"]),
             ("scheduled_date", p["quando"]), ("async_upload", "true")]
    dados += [("platform[]", PLATAFORMAS_UP[x]) for x in dict.fromkeys(p["plataformas"]) if x in PLATAFORMAS_UP]
    if p.get("primeiro_comentario"):
        dados.append(("first_comment", p["primeiro_comentario"]))
    if p.get("parceria_paga"):
        dados.append(("paid_partnership", "true"))
    if p.get("ia_realista"):
        dados.append(("is_ai_generated", "true"))
    # Instagram/TikTok usam a legenda como texto do post
    dados += [("instagram_title", p["legenda"][:2200]), ("tiktok_title", p["legenda"][:2200]),
              ("facebook_title", p["legenda"][:2200])]
    return dados


def enviar_uploadpost(p, perfil):
    import requests
    from chaves import obter
    k = obter("UPLOAD_POST_API_KEY", contexto="publicar vídeos pelo Upload-Post")
    with open(p["video"], "rb") as f:
        r = requests.post(URL_UP, headers={"Authorization": f"Apikey {k}", "Idempotency-Key": p["chave_idempotencia"]},
                          data=campos_uploadpost(p, perfil), files={"video": (os.path.basename(p["video"]), f, "video/mp4")},
                          timeout=600)
    try:
        corpo = r.json()
    except ValueError:
        corpo = {"texto": r.text[:500]}
    if r.status_code >= 400:
        raise RuntimeError(f"Upload-Post recusou ({r.status_code}): {json.dumps(corpo, ensure_ascii=False)[:500]}")
    return {"rota": "uploadpost", "status_http": r.status_code,
            "id": corpo.get("job_id") or corpo.get("request_id"), "resposta": corpo}


# ---------------------------------------------------------------- YouTube oficial
def corpo_youtube(p, categoria="28"):
    return {
        "snippet": {"title": p["titulo"], "description": p["descricao"], "tags": p.get("tags", []),
                    "categoryId": categoria, "defaultLanguage": "pt-BR", "defaultAudioLanguage": "pt-BR"},
        "status": {"privacyStatus": "private", "publishAt": p["quando"], "selfDeclaredMadeForKids": False,
                   "containsSyntheticMedia": bool(p.get("ia_realista"))},
        "paidProductPlacementDetails": {"hasPaidProductPlacement": bool(p.get("parceria_paga"))},
    }


def credenciais_youtube():
    from google.oauth2.credentials import Credentials
    from google.auth.transport.requests import Request
    if not os.path.exists(TOKEN_YT):
        sys.exit("YouTube não conectado. No SEU terminal: python publicar.py youtube conectar --segredo client_secret.json")
    cr = Credentials.from_authorized_user_file(TOKEN_YT, ESCOPOS_YT)
    if cr.expired and cr.refresh_token:
        cr.refresh(Request())
        open(TOKEN_YT, "w", encoding="utf-8").write(cr.to_json())
    return cr


def enviar_youtube(p):
    from googleapiclient.discovery import build
    from googleapiclient.http import MediaFileUpload
    yt = build("youtube", "v3", credentials=credenciais_youtube(), cache_discovery=False)
    partes = "snippet,status,paidProductPlacementDetails"
    req = yt.videos().insert(part=partes, body=corpo_youtube(p),
                             media_body=MediaFileUpload(p["video"], chunksize=8 << 20, resumable=True))
    resp = None
    while resp is None:
        estado, resp = req.next_chunk()
        if estado:
            print(f"  enviando {int(estado.progress() * 100)}%", flush=True)
    vid = resp["id"]
    capa = "não enviada"
    if p.get("capa_youtube"):
        try:
            yt.thumbnails().set(videoId=vid, media_body=MediaFileUpload(p["capa_youtube"])).execute()
            capa = "ok"
        except Exception as e:  # noqa: BLE001 — capa personalizada exige canal verificado
            capa = f"falhou ({str(e)[:120]}) — canal precisa ser verificado no YouTube"
    if p.get("primeiro_comentario"):
        try:
            yt.commentThreads().insert(part="snippet", body={"snippet": {"videoId": vid, "topLevelComment": {
                "snippet": {"textOriginal": p["primeiro_comentario"]}}}}).execute()
        except Exception:  # noqa: BLE001 — vídeo agendado/privado pode não aceitar comentário ainda
            capa += " · comentário: fixe à mão quando publicar"
    return {"rota": "youtube", "id": vid, "url": f"https://youtu.be/{vid}", "capa": capa}


def conectar_youtube(segredo):
    from configurar import terminal_interativo
    if not terminal_interativo():
        sys.exit("rode no SEU terminal (abre o login do Google no navegador; o Claude não toca na credencial)")
    from google_auth_oauthlib.flow import InstalledAppFlow
    flow = InstalledAppFlow.from_client_secrets_file(segredo, ESCOPOS_YT)
    cr = flow.run_local_server(port=0, prompt="consent")
    os.makedirs(CRED, exist_ok=True)
    open(TOKEN_YT, "w", encoding="utf-8").write(cr.to_json())
    print(f"YouTube conectado (credencial guardada em {CRED}, fora do repositório).")


# ---------------------------------------------------------------- CLI
def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("plano"); s.add_argument("kit"); s.add_argument("--canal"); s.add_argument("--quando", required=True)
    s.add_argument("--plataformas", default="youtube,instagram,tiktok"); s.add_argument("--video"); s.add_argument("--rota")
    s.add_argument("--ia-realista", action="store_true", help="pessoa/lugar/evento realista feito por IA → rótulo de IA")
    s.add_argument("--formato"); s.add_argument("--gancho")
    s = sub.add_parser("aprovar"); s.add_argument("plano"); s.add_argument("--frase", required=True)
    s = sub.add_parser("enviar"); s.add_argument("plano"); s.add_argument("--simular", action="store_true")
    s = sub.add_parser("youtube"); s.add_argument("acao", choices=["conectar"]); s.add_argument("--segredo", required=True)
    sub.add_parser("status")
    a = ap.parse_args(argv)

    if a.cmd == "plano":
        p = montar_plano(a.kit, a.canal, quando_iso(a.quando), a.plataformas, a.video, a.rota, a.ia_realista,
                         a.formato, a.gancho)
        destino = os.path.join(a.kit, "publicacao.json")
        gravar_json(destino, p)
        print(resumo(p))
        print(f"\n{destino} — mostre ao usuário e só com o ok dele: publicar.py aprovar {destino} --frase \"…\"")
    elif a.cmd == "aprovar":
        p = ler_json(a.plano)
        p["aprovado"] = {"frase": a.frase.strip(), "data": dt.datetime.now().astimezone().isoformat(timespec="seconds")}
        gravar_json(a.plano, p)
        print("aprovação registrada")
    elif a.cmd == "enviar":
        p = ler_json(a.plano)
        if not p.get("aprovado"):
            sys.exit("sem aprovação do usuário — mostre o plano no chat e rode `publicar.py aprovar … --frase`")
        if any(e.get("ok") for e in p.get("envios", [])):
            sys.exit("este plano já foi enviado — não reenvio (veja 'envios' no publicacao.json)")
        if dt.datetime.fromisoformat(p["quando"]) <= dt.datetime.now(dt.timezone.utc):
            sys.exit("a data agendada já passou — gere outro plano")
        import canal as cn
        c = cn.ler(p["canal"]) if p.get("canal") else {}
        perfil = c.get("publicacao", {}).get("perfil_uploadpost") if c else None
        if a.simular:
            print(resumo(p))
            if p["rota"] == "uploadpost":
                print("\ncampos:", json.dumps([x for x in campos_uploadpost(p, perfil or "<perfil>")], ensure_ascii=False))
            else:
                print("\ncorpo:", json.dumps(corpo_youtube(p), ensure_ascii=False))
            return 0
        if p["rota"] == "uploadpost" and not perfil:
            sys.exit("falta publicacao.perfil_uploadpost no perfil do canal (canal.py)")
        try:
            r = enviar_uploadpost(p, perfil) if p["rota"] == "uploadpost" else enviar_youtube(p)
            r.update(ok=True, data=dt.datetime.now().astimezone().isoformat(timespec="seconds"))
        except Exception as e:  # noqa: BLE001
            r = {"ok": False, "erro": str(e)[:500], "data": dt.datetime.now().astimezone().isoformat(timespec="seconds")}
        p.setdefault("envios", []).append(r)
        gravar_json(a.plano, p)
        if not r["ok"]:
            sys.exit(f"envio falhou: {r['erro']}")
        if c:
            cn.main(["registrar", p["canal"], "--video", p["video"], "--titulo", p["titulo"], "--data", p["quando"]]
                    + (["--formato", p["formato"]] if p.get("formato") else []) + (["--gancho", p["gancho"]] if p.get("gancho") else []))
        print(f"agendado: {json.dumps({k: v for k, v in r.items() if k != 'resposta'}, ensure_ascii=False)}")
    elif a.cmd == "youtube":
        conectar_youtube(a.segredo)
    elif a.cmd == "status":
        from chaves import carregar
        carregar()
        print(f"Upload-Post: {'chave configurada' if os.environ.get('UPLOAD_POST_API_KEY') else 'sem chave (configurar.py)'}")
        print(f"YouTube oficial: {'conectado' if os.path.exists(TOKEN_YT) else 'não conectado (publicar.py youtube conectar)'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
