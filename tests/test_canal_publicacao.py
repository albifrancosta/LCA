"""canal.py + publicar.py + intuito no briefing — sem rede, sem chave, sem enviar nada.
Rodar:  python tests/test_canal_publicacao.py        (também roda com pytest)
"""
import datetime as dt
import io
import json
import os
import sys
import tempfile
from contextlib import redirect_stdout
from pathlib import Path

AQUI = Path(__file__).resolve().parent
TMP = tempfile.mkdtemp(prefix="canais-")
os.environ["CRIADOR_VIDEO_CANAIS"] = TMP
sys.path.insert(0, str(AQUI.parent / "scripts"))
import canal as cn  # noqa: E402
import publicar as pb  # noqa: E402
import briefing as bf  # noqa: E402


def _canal(slug="teste-casa", **extra):
    c = json.loads(json.dumps(cn.MODELO))
    c.update(slug=slug, nome="Casa Segura", nicho="casa inteligente", publico="quem tem câmera em casa")
    c["identidade"].update(estilo_id="palito-tech", voz="Gemini Charon")
    c["roteiro"].update(tom="direto", ctas=["Salva para conferir a sua câmera"])
    c["afiliado"]["usa"] = "sim"
    c["publicacao"].update(rota="uploadpost", perfil_uploadpost="casa-segura")
    for k, v in extra.items():
        c[k] = v
    cn.gravar(c)
    return c


def _kit(pasta, legenda="#publi · link de afiliado\nSua câmera grava quando a internet cai?", afiliado=True):
    os.makedirs(pasta, exist_ok=True)
    Path(pasta, "shorts.mp4").write_bytes(b"video-de-teste")
    tx = {"titulo_shorts": "Sua câmera para quando a internet cai", "legenda": legenda,
          "hashtags": ["#seguranca", "#casainteligente"], "comentario_fixado": "#publi · link de afiliado\n🔗 https://exemplo/x"}
    if afiliado:
        tx.update(aviso_video="Link de afiliado na descrição", parceria_paga=True)
    json.dump(tx, open(os.path.join(pasta, "textos.json"), "w", encoding="utf-8"), ensure_ascii=False)


def _futuro(dias=3):
    return (dt.datetime.now() + dt.timedelta(days=dias)).strftime("%Y-%m-%d 18:00")


def test_modelo_tem_pendencias_e_completo_passa():
    with redirect_stdout(io.StringIO()):
        cn.main(["modelo", "novo-canal", "--nicho", "x"])
    falta = cn.pendencias(cn.ler("novo-canal"))
    assert "publico" in falta and "afiliado.usa" in falta
    assert cn.pendencias(_canal()) == []


def test_slug_invalido_recusa():
    try:
        cn.caminho("Canal Com Espaço")
        assert False
    except SystemExit:
        pass


def test_variacao_avisa_formato_gancho_e_titulo_repetidos():
    c = _canal("var", historico=[{"data": "2026-11-01T18:00:00-04:00", "formato": "dica-alerta", "gancho": "alerta",
                                  "titulo": "Sua câmera para quando a internet cai"}])
    av = cn.checar_variacao(c, "dica-alerta", "alerta", "Sua câmera para quando a internet cai!")
    assert len(av) == 3
    assert cn.checar_variacao(c, "comparativo", "contraste", "Câmera barata contra cara") == []
    s = cn.sugerir(c)
    assert "dica-alerta" not in s["formatos"] and "alerta" not in s["ganchos"]


def test_briefing_intuito_canal_dark_exige_perfil_e_antigo_continua_valido():
    base = {c: "x" for c in bf.CAMPOS if c not in bf.NOVOS}
    base["_aprovado"] = "ok"
    assert bf.pendencias(dict(base)) == []  # briefing antigo, sem as linhas novas
    novo = dict(base, intuito="canal dark", canal="não se aplica")
    assert any("canal" in f for f in bf.pendencias(novo))
    assert bf.pendencias(dict(base, intuito="canal dark", canal="casa-segura")) == []
    assert any("intuito" in f for f in bf.pendencias(dict(base, intuito="? Para que é", canal="não se aplica")))


def test_plano_monta_campos_e_idempotencia():
    _canal("pub")
    with tempfile.TemporaryDirectory() as kit:
        _kit(kit)
        q = pb.quando_iso(_futuro())
        p = pb.montar_plano(kit, "pub", q, "youtube,instagram,tiktok", formato="dica-alerta", gancho="pergunta")
        assert p["parceria_paga"] and p["legenda"].startswith("#publi")
        campos = dict(pb.campos_uploadpost(p, "pub-perfil"))
        assert campos["user"] == "pub-perfil" and campos["scheduled_date"] == q and campos["paid_partnership"] == "true"
        plats = [v for k, v in pb.campos_uploadpost(p, "x") if k == "platform[]"]
        assert plats == ["youtube", "instagram", "tiktok"]
        p2 = pb.montar_plano(kit, "pub", q, "youtube,instagram,tiktok")
        assert p["chave_idempotencia"] == p2["chave_idempotencia"]
        yt = pb.corpo_youtube(dict(p, ia_realista=True))
        assert yt["status"]["privacyStatus"] == "private" and yt["status"]["publishAt"] == q
        assert yt["status"]["containsSyntheticMedia"] is True
        assert yt["paidProductPlacementDetails"]["hasPaidProductPlacement"] is True


def test_afiliado_sem_publi_e_recusado():
    _canal("sempubli")
    with tempfile.TemporaryDirectory() as kit:
        _kit(kit, legenda="Sua câmera grava quando a internet cai?")
        try:
            pb.montar_plano(kit, "sempubli", pb.quando_iso(_futuro()), "youtube")
            assert False, "devia recusar"
        except SystemExit as e:
            assert "#publi" in str(e)


def test_limite_por_dia_e_data_passada():
    dia = (dt.date.today() + dt.timedelta(days=4)).isoformat()
    _canal("cheio", historico=[{"data": f"{dia}T09:00:00-04:00", "formato": "x", "gancho": "y", "titulo": "z"}])
    with tempfile.TemporaryDirectory() as kit:
        _kit(kit)
        try:
            pb.montar_plano(kit, "cheio", pb.quando_iso(f"{dia} 18:00"), "youtube")
            assert False
        except SystemExit as e:
            assert "máximo" in str(e)
    try:
        pb.quando_iso("2020-01-01 10:00")
        assert False
    except SystemExit:
        pass


def test_enviar_exige_aprovacao_e_nao_reenvia():
    _canal("aprov")
    with tempfile.TemporaryDirectory() as kit:
        _kit(kit)
        with redirect_stdout(io.StringIO()):
            pb.main(["plano", kit, "--canal", "aprov", "--quando", _futuro()])
        arq = os.path.join(kit, "publicacao.json")
        try:
            pb.main(["enviar", arq])
            assert False
        except SystemExit as e:
            assert "aprovação" in str(e)
        with redirect_stdout(io.StringIO()):
            pb.main(["aprovar", arq, "--frase", "pode agendar"])
            assert pb.main(["enviar", arq, "--simular"]) == 0  # simular não envia
        p = json.load(open(arq, encoding="utf-8"))
        p["envios"] = [{"ok": True}]
        json.dump(p, open(arq, "w", encoding="utf-8"))
        try:
            pb.main(["enviar", arq])
            assert False
        except SystemExit as e:
            assert "já foi enviado" in str(e)


def test_rota_youtube_so_publica_no_youtube():
    _canal("yt")
    with tempfile.TemporaryDirectory() as kit:
        _kit(kit)
        try:
            pb.montar_plano(kit, "yt", pb.quando_iso(_futuro()), "youtube,tiktok", rota="youtube")
            assert False
        except SystemExit as e:
            assert "uploadpost" in str(e)


def test_kit_aplica_aviso_de_afiliado():
    import kit_publicacao as kp
    tx = kp.aplicar_afiliado({"legenda": "texto", "comentario_fixado": "pergunta"}, _canal("kit"), ["https://ex/p"])
    assert tx["legenda"].startswith("#publi") and "https://ex/p" in tx["comentario_fixado"]
    assert tx["parceria_paga"] is True and tx["descricao_youtube"].startswith("#publi")
    assert kp.aplicar_afiliado({"legenda": "a"}, None, []) == {"legenda": "a"}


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
