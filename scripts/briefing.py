"""Briefing obrigatório: nenhum vídeo é produzido sem a entrevista (Etapa 0) aprovada pelo usuário.

Pedido do usuário (2026-11-24): "sempre fazer uma entrevista antes de começar a produzir o vídeo e também sobre o
formato do vídeo". Autonomia ("faz sem supervisão", /goal) NÃO dispensa a entrevista — só uma frase explícita do
usuário dispensando, registrada aqui.

Uso:
  python briefing.py modelo <projeto> [--tipo comercial|historia|noticia|edicao]  → cria BRIEFING.md com os campos
  python briefing.py checar <projeto>       → diz o que falta (sai 1 se faltar algo)
  python briefing.py aprovar <projeto> --frase "aprovado, pode produzir"   → registra a aprovação (frase do usuário)
  python briefing.py dispensar <projeto> --frase "não precisa de entrevista, faz direto"   → registra a dispensa

Trava (`exigir`): tts_gemini, montar_historia, mixar_comercial, orquestrador e production_bible chamam `exigir(caminho)`
e param se o projeto (pasta dentro de estudio-video/projetos) não tiver briefing aprovado ou dispensa. Fora dessa
pasta (testes, edições avulsas) e dentro de `amostra/` (a amostra faz parte da entrevista) a trava não atua.
"""
import argparse
import datetime
import os
import re
import sys

ARQ = "BRIEFING.md"
PROJETOS = os.path.normcase(os.path.join(os.path.expanduser("~"), "estudio-video", "projetos"))

# campo → (pergunta curta, exemplo). Todos obrigatórios; "não se aplica" é resposta válida, vazio não.
CAMPOS = {
    "intuito": ("Para que é o vídeo?", "minha marca/empresa · canal dark (sem rosto, monetização/afiliado) · pessoal/outro"),
    "canal": ("Perfil do canal (só canal dark)?", "slug do canal.py (ex.: casa-segura) · não se aplica"),
    "objetivo": ("O que a pessoa deve fazer depois de assistir?", "pedir demonstração / comentar / seguir"),
    "publico": ("Para quem é o vídeo?", "donos de oficina; torcedores do Palmeiras"),
    "modo": ("Que tipo de vídeo?", "comercial · história · notícia · tutorial · edição de vídeo gravado"),
    "plataforma": ("Onde vai ser postado?", "Reels/TikTok/Shorts · YouTube · site · WhatsApp"),
    "proporcao": ("Proporção da tela?", "9:16 · 16:9 · 1:1 · 4:5"),
    "duracao_s": ("Quantos segundos?", "30 · 60 · 90 · 120"),
    "estilo_visual": ("Como o vídeo vai parecer?", "motion graphics · ilustração 2D · fotos reais · gravação de tela · híbrido"),
    "imagens": ("De onde vêm as imagens?", "geradas por IA · fotos reais com licença livre · prints do sistema · vídeos de arquivo · cortes de vídeos CC"),
    "voz": ("Narração com qual voz e tom?", "Gemini Charon tom único · VoiceStudio (voz do usuário) · sem narração"),
    "trilha": ("Música de fundo?", "sintetizada grátis · Pixabay · IA paga · nenhuma"),
    "legenda": ("Legenda na tela?", "palavra a palavra com destaque · simples · nenhuma"),
    "gancho": ("Como o vídeo abre?", "pergunta · frase forte · número · cena de dor"),
    "cta": ("Como termina / chamada para ação?", "comenta aqui · link na bio · peça uma demonstração"),
    "fonte_conteudo": ("De onde vem o conteúdo?", "link da notícia · código do sistema · briefing do cliente · vídeo bruto"),
    "orcamento_usd": ("Quanto pode gastar com geração paga?", "0 · 0,15 · 3"),
}
NOVOS = {"intuito", "canal"}  # campos de 2026-12-01: obrigatórios só em briefing criado com eles
RX_LINHA = re.compile(r"^\|\s*([a-z_]+)\s*\|\s*(.*?)\s*\|\s*$")


def agora():
    return datetime.datetime.now().isoformat(timespec="seconds")


def arq(base):
    return os.path.join(base, ARQ)


def ler(base):
    """{campo: valor} da tabela + {"_aprovado": frase, "_dispensa": frase}; None se não há briefing."""
    a = arq(base)
    if not os.path.exists(a):
        return None
    d = {}
    for linha in open(a, encoding="utf-8"):
        s = linha.strip()
        m = RX_LINHA.match(s)
        if m and m.group(1) in CAMPOS:
            d[m.group(1)] = m.group(2)
        m = re.match(r"^\*\*Aprovado pelo usuário\*\*\s*\([^)]*\):\s*(.+)$", s)
        if m:
            d["_aprovado"] = m.group(1)
        m = re.match(r"^\*\*Entrevista dispensada pelo usuário\*\*\s*\([^)]*\):\s*(.+)$", s)
        if m:
            d["_dispensa"] = m.group(1)
    return d


def pendencias(d):
    """Lista do que impede produzir (vazia = liberado)."""
    if d is None:
        return [f"{ARQ} não existe — faça a entrevista (references/entrevista.md) e rode `briefing.py modelo`"]
    if d.get("_dispensa"):
        return []
    falta = [f"campo '{c}' sem resposta — {CAMPOS[c][0]}" for c in CAMPOS
             if not (c in NOVOS and c not in d)  # briefing antigo (sem a linha) continua válido
             and (not (d.get(c) or "").strip() or (d.get(c) or "").strip().startswith("?"))]
    if "dark" in (d.get("intuito") or "").lower() and (d.get("canal") or "").strip().lower() in ("", "não se aplica", "nao se aplica"):
        falta.append("campo 'canal' — canal dark precisa do perfil (`canal.py modelo <slug>` no Ramo CANAL DARK da entrevista)")
    if not d.get("_aprovado"):
        falta.append("sem aprovação do usuário — mostre o briefing no chat e registre com `briefing.py aprovar --frase \"…\"`")
    return falta


def raiz_projeto(caminho):
    """Pasta do projeto (filha direta de estudio-video/projetos) ou None se o caminho não está lá."""
    p = os.path.normcase(os.path.abspath(caminho))
    if not p.startswith(PROJETOS + os.sep):
        return None
    primeiro = p[len(PROJETOS) + 1:].split(os.sep)[0]
    return os.path.join(PROJETOS, primeiro) if primeiro else None


def exigir(caminho, etapa=""):
    """Para o script se o projeto não tem briefing aprovado (ou dispensa explícita). Não atua fora de
    estudio-video/projetos nem dentro de amostra/."""
    base = raiz_projeto(caminho)
    if not base:
        return
    if f"{os.sep}amostra" in os.path.normcase(os.path.abspath(caminho))[len(base):]:
        return
    falta = pendencias(ler(base))
    if falta:
        sys.exit(f"⛔ {etapa or 'produção'} bloqueada: o projeto {os.path.basename(base)} não tem entrevista/briefing aprovado.\n  "
                 + "\n  ".join(falta) + "\n  (regra do usuário: sempre entrevistar antes de produzir — references/entrevista.md)")


def modelo(base, tipo="comercial"):
    if os.path.exists(arq(base)):
        sys.exit(f"{arq(base)} já existe — edite os campos ou rode `checar`")
    os.makedirs(base, exist_ok=True)
    linhas = [f"# Briefing — {os.path.basename(base)} ({agora()[:10]})", "", f"Tipo: {tipo}", "", "| Campo | Valor |", "|---|---|"]
    linhas += [f"| {c} | ? {p} (ex.: {ex}) |" for c, (p, ex) in CAMPOS.items()]
    linhas += ["", "## Detalhes", "- Dor / ângulo da notícia:", "- Pessoas reais e direitos de imagem:", "- Pontos de atenção (simulação, nomes, fontes):", ""]
    open(arq(base), "w", encoding="utf-8").write("\n".join(linhas) + "\n")
    return arq(base)


def registrar(base, rotulo, frase):
    if not os.path.exists(arq(base)):
        modelo(base)
    with open(arq(base), "a", encoding="utf-8") as f:
        f.write(f"\n**{rotulo}** ({agora()}): {frase.strip()}\n")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("modelo"); s.add_argument("projeto"); s.add_argument("--tipo", default="comercial", choices=["comercial", "historia", "noticia", "edicao"])
    s = sub.add_parser("checar"); s.add_argument("projeto")
    s = sub.add_parser("aprovar"); s.add_argument("projeto"); s.add_argument("--frase", required=True, help="o que o usuário escreveu aprovando")
    s = sub.add_parser("dispensar"); s.add_argument("projeto"); s.add_argument("--frase", required=True, help="o que o usuário escreveu dispensando")
    a = ap.parse_args()
    base = os.path.abspath(a.projeto)
    if a.cmd == "modelo":
        print(f"{modelo(base, a.tipo)} — preencha cada campo com a resposta do usuário (uma pergunta por mensagem)")
    elif a.cmd == "checar":
        falta = pendencias(ler(base))
        print("✅ briefing aprovado — produção liberada" if not falta else "⛔ falta:\n  " + "\n  ".join(falta))
        sys.exit(1 if falta else 0)
    elif a.cmd == "aprovar":
        falta = [x for x in pendencias(ler(base)) if "aprovação" not in x]
        if falta:
            sys.exit("não dá para aprovar com campos sem resposta:\n  " + "\n  ".join(falta))
        registrar(base, "Aprovado pelo usuário", a.frase)
        print("aprovação registrada — produção liberada")
    elif a.cmd == "dispensar":
        registrar(base, "Entrevista dispensada pelo usuário", a.frase)
        print("dispensa registrada (frase do usuário guardada no BRIEFING.md)")


if __name__ == "__main__":
    main()
