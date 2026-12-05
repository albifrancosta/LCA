import React from "react";
import { AbsoluteFill } from "remotion";
import { fontFamily, mola, prog, useT } from "./base";

type Familia = "kinetica" | "editorial" | "blueprint" | "neon" | "recorte";

export const MOTION_STYLES_15 = [
  { id: "impacto-tipografico", nome: "Tipografia de impacto", familia: "kinetica", cor: "#FF6B35", fundo: "#111827", prompt: "Título vertical em letras grandes que entram em sequência com impacto elástico, fundo escuro e uma forma geométrica vibrante. Sem textura genérica; alto contraste e leitura imediata." },
  { id: "maquina-de-escrever", nome: "Máquina de escrever", familia: "kinetica", cor: "#F4C95D", fundo: "#151515", prompt: "Frase revelada caractere por caractere como uma máquina de escrever digital, cursor pulsante e ruído visual mínimo. Composição vertical, texto legível e ritmo preciso." },
  { id: "palavra-destacada", nome: "Palavra em destaque", familia: "kinetica", cor: "#B8F35A", fundo: "#07130F", prompt: "Palavras surgem no ritmo da fala e uma palavra ativa recebe um bloco de cor forte. Tipografia pesada, animação curta e fundo limpo." },
  { id: "grade-swiss", nome: "Editorial Swiss", familia: "editorial", cor: "#E23B2E", fundo: "#F5F0E6", prompt: "Cartaz editorial suíço com grade rígida, número grande, tipografia sem serifa e um único acento vermelho. Hierarquia forte, margens amplas e movimento de entrada lateral." },
  { id: "capa-editorial", nome: "Capa editorial", familia: "editorial", cor: "#B98646", fundo: "#F4E9D8", prompt: "Capa de revista editorial com título serifado elegante, número de edição, filetes finos e papel marfim. A composição se monta em camadas, sem cartões de aplicativo." },
  { id: "editorial-dividido", nome: "Editorial dividido", familia: "editorial", cor: "#2855D9", fundo: "#F2F4F7", prompt: "Tela editorial dividida em dois campos assimétricos, contraste de cor controlado e título alinhado à esquerda. Os painéis deslizam e se encaixam em uma grade." },
  { id: "planta-tecnica", nome: "Planta técnica", familia: "blueprint", cor: "#58D6E8", fundo: "#071D34", prompt: "Diagrama técnico em azul profundo com linhas finas que se desenham, nós marcados e rótulos curtos. Aparência de desenho vetorial, não de interface real." },
  { id: "rota-desenhada", nome: "Rota desenhada", familia: "blueprint", cor: "#86EFAC", fundo: "#0A2232", prompt: "Uma rota é traçada em tempo real entre origem e destino; um marcador percorre o caminho e a chegada acende em verde. Mapa abstrato feito de formas vetoriais." },
  { id: "rede-de-nos", nome: "Rede de nós", familia: "blueprint", cor: "#A5B4FC", fundo: "#101A3D", prompt: "Nós conectados aparecem em cadeia, com linhas que se desenham e pulsos de luz que percorrem a rede. Geometria simples, movimento ordenado e composição vertical." },
  { id: "painel-neon", nome: "Painel neon", familia: "neon", cor: "#46F0C2", fundo: "#07110F", prompt: "Painel futurista escuro com contornos verde-menta, dados grandes e barras que respondem ao tempo. Brilho localizado, sem excesso de elementos nem texto ilegível." },
  { id: "terminal-digital", nome: "Terminal digital", familia: "neon", cor: "#A4F17B", fundo: "#07100A", prompt: "Terminal cinematográfico com linhas curtas de texto surgindo em sequência, cursor piscante e verde fosforescente discreto. Interface fictícia, sem marcas reais." },
  { id: "espectro-sonoro", nome: "Espectro sonoro", familia: "neon", cor: "#F472B6", fundo: "#120B1B", prompt: "Espectro de áudio em barras verticais que pulsam com a batida, gradiente magenta e lilás e fundo quase preto. Sem logotipos, com movimento sincronizado." },
  { id: "colagem-de-papel", nome: "Colagem de papel", familia: "recorte", cor: "#F36F45", fundo: "#F3E8D8", prompt: "Colagem editorial de recortes coloridos com bordas irregulares, sombras de papel e formas que se sobrepõem. Movimento tátil de encaixe, preservando área limpa para o título." },
  { id: "explosao-comic", nome: "Explosão comic", familia: "recorte", cor: "#F5C542", fundo: "#FFF7E8", prompt: "Explosão gráfica de quadrinhos com raios, retícula e onomatopeia tipográfica grande. Cores primárias controladas e entrada com impacto, sem copiar personagens ou marcas." },
  { id: "cartoes-em-camadas", nome: "Cartões em camadas", familia: "recorte", cor: "#6A8DFF", fundo: "#EDF0F7", prompt: "Três cartões de papel com cores complementares deslizam, empilham e revelam uma mensagem. Bordas nítidas, sombras curtas e composição vertical organizada." },
] as const;

export type MotionStyleId = typeof MOTION_STYLES_15[number]["id"];

type Props = {
  id: MotionStyleId;
  inicio: number;
  fim: number;
  titulo: string;
  apoio?: string;
};

const Kinetica: React.FC<{ id: MotionStyleId; t: number; inicio: number; titulo: string; cor: string }> = ({ id, t, inicio, titulo, cor }) => {
  const palavras = titulo.split(/\s+/);
  if (id === "maquina-de-escrever") {
    const n = Math.floor(titulo.length * prog(t, inicio + 0.2, inicio + 1.55));
    return <div style={{ position: "absolute", top: "35%", left: 48, right: 48, color: "#FFFFFF", fontFamily: "monospace", fontSize: 58, fontWeight: 800, lineHeight: 1.15 }}>{titulo.slice(0, n)}<span style={{ color: cor, opacity: Math.floor(t * 3) % 2 }}>▍</span></div>;
  }
  if (id === "palavra-destacada") {
    const ativa = Math.min(palavras.length - 1, Math.floor(prog(t, inicio + 0.1, inicio + 1.6) * palavras.length));
    return <div style={{ position: "absolute", top: "34%", left: 34, right: 34, display: "flex", flexWrap: "wrap", justifyContent: "center", gap: 12, fontFamily, fontWeight: 900, fontSize: 60, color: "#FFFFFF" }}>
      {palavras.map((p, i) => <span key={i} style={{ padding: "3px 10px", borderRadius: 8, color: i === ativa ? "#07130F" : "#FFFFFF", background: i === ativa ? cor : "transparent", transform: "translateY(" + (i === ativa ? -8 : 0) + "px)" }}>{p}</span>)}
    </div>;
  }
  return <div style={{ position: "absolute", top: "34%", left: 38, right: 38, display: "flex", flexWrap: "wrap", justifyContent: "center", gap: "0 18px", fontFamily, fontWeight: 900, fontSize: 68, lineHeight: 0.98, color: "#FFFFFF", textAlign: "center" }}>
    {palavras.map((p, i) => {
      const s = mola(t, inicio + 0.12 + i * 0.13, { damping: 11, stiffness: 250 });
      return <span key={i} style={{ display: "inline-block", color: i === palavras.length - 1 ? cor : "#FFFFFF", opacity: Math.min(1, s * 1.4), transform: "translateY(" + ((1 - s) * 85) + "px) scale(" + (0.72 + 0.28 * s) + ")" }}>{p}</span>;
    })}
  </div>;
};

const Editorial: React.FC<{ id: MotionStyleId; t: number; inicio: number; titulo: string; apoio: string; cor: string }> = ({ id, t, inicio, titulo, apoio, cor }) => {
  const s = mola(t, inicio + 0.12, { damping: 16, stiffness: 180 });
  const serif = id === "capa-editorial";
  const split = id === "editorial-dividido";
  return <div style={{ position: "absolute", top: "25%", left: 44, right: 44, height: "48%", display: "flex", alignItems: "center", borderTop: "2px solid #18212B", borderBottom: "2px solid #18212B", overflow: "hidden", background: split ? "linear-gradient(90deg, #172A54 0 43%, #F2F4F7 43% 100%)" : "transparent" }}>
    <div style={{ position: "absolute", top: 18, left: 20, fontFamily, fontSize: 16, fontWeight: 800, letterSpacing: 4, color: split ? "#FFFFFF" : "#27313D" }}>{serif ? "CADERNO · IDEIAS" : split ? "ESTÚDIO / 03" : "LCA · MOVIMENTO"}</div>
    <div style={{ position: "absolute", top: 58, left: 22, color: cor, fontFamily: serif ? "Georgia, serif" : "Arial, Helvetica, sans-serif", fontSize: 114, fontWeight: 900, opacity: s, transform: "translateX(" + ((1 - s) * (split ? -120 : 90)) + "px)", lineHeight: 0.92, maxWidth: "95%", overflowWrap: "anywhere" }}>{titulo}</div>
    <div style={{ position: "absolute", bottom: 26, left: 24, right: 24, fontFamily: serif ? "Georgia, serif" : fontFamily, fontSize: 22, fontWeight: 600, color: split ? "#FFFFFF" : "#354052", opacity: prog(t, inicio + 0.65, inicio + 1) }}>{apoio}</div>
    <div style={{ position: "absolute", right: 20, top: 18, fontFamily, fontSize: 28, fontWeight: 900, color: split ? "#172A54" : "#1A2430" }}>15</div>
  </div>;
};

const Blueprint: React.FC<{ id: MotionStyleId; t: number; inicio: number; cor: string }> = ({ id, t, inicio, cor }) => {
  const p = prog(t, inicio + 0.1, inicio + 1.55);
  const rota = id === "rota-desenhada";
  const rede = id === "rede-de-nos";
  const d = rota ? "M70 330 L70 220 L180 220 L180 120 L320 120 L320 240 L470 240" : "M70 290 L160 290 L160 145 L310 145 L310 245 L460 245";
  return <div style={{ position: "absolute", top: "23%", left: 42, right: 42, height: "48%", border: "1px solid rgba(255,255,255,.18)", backgroundImage: "linear-gradient(rgba(255,255,255,.08) 1px, transparent 1px), linear-gradient(90deg, rgba(255,255,255,.08) 1px, transparent 1px)", backgroundSize: "28px 28px", overflow: "hidden" }}>
    <svg viewBox="0 0 520 380" width="100%" height="100%" preserveAspectRatio="xMidYMid meet">
      <path d={d} fill="none" stroke={cor} strokeWidth="8" strokeLinecap="round" strokeLinejoin="round" strokeDasharray="900" strokeDashoffset={900 * (1 - p)} />
      {rede ? <><path d="M90 300 L180 160 L300 250 L420 110" fill="none" stroke="#FFFFFF" strokeOpacity=".35" strokeWidth="3" /><circle cx="90" cy="300" r="16" fill={cor} opacity={p} /><circle cx="180" cy="160" r="16" fill={cor} opacity={p} /><circle cx="300" cy="250" r="16" fill={cor} opacity={p} /><circle cx="420" cy="110" r="16" fill={cor} opacity={p} /></> : null}
      {rota ? <><circle cx="70" cy="330" r="17" fill="#FFFFFF" /><circle cx="470" cy="240" r="22" fill={cor} opacity={p} /><circle cx={70 + 400 * p} cy={330 - 90 * p} r="12" fill="#FFFFFF" /></> : null}
      {!rota && !rede ? <><rect x="100" y="70" width="110" height="62" fill="none" stroke="#FFFFFF" strokeWidth="3" opacity={p} /><circle cx="310" cy="245" r="38" fill="none" stroke="#FFFFFF" strokeWidth="3" opacity={p} /><path d="M90 330 L440 330 M245 70 L245 330" stroke="#FFFFFF" strokeOpacity=".35" strokeWidth="2" /></> : null}
    </svg>
  </div>;
};

const Neon: React.FC<{ id: MotionStyleId; t: number; inicio: number; cor: string }> = ({ id, t, inicio, cor }) => {
  const p = prog(t, inicio + 0.12, inicio + 0.65);
  const terminal = id === "terminal-digital";
  const audio = id === "espectro-sonoro";
  return <div style={{ position: "absolute", top: "25%", left: 42, right: 42, height: "44%", border: "2px solid " + cor, boxShadow: "0 0 26px " + cor + "55, inset 0 0 28px " + cor + "20", padding: 22, color: "#E8FFF8", fontFamily: terminal ? "monospace" : fontFamily }}>
    <div style={{ fontSize: 16, letterSpacing: 3, color: cor, marginBottom: 22 }}>{terminal ? "LCA / RENDER.LOG" : audio ? "SINAL DE ÁUDIO" : "MOTION / STATUS"}</div>
    {terminal ? <div style={{ fontSize: 22, lineHeight: 1.7, opacity: p }}>{"$ iniciar composição"}<br />{"$ gerar quadros: 300"}<br />{"$ exportar mp4"}<br /><span style={{ color: cor }}>{"✓ render pronto"}</span></div> :
      audio ? <div style={{ display: "flex", height: "70%", alignItems: "center", justifyContent: "center", gap: 5 }}>{Array.from({ length: 38 }, (_, i) => {
        const h = 12 + 100 * Math.abs(Math.sin(i * 1.1 + t * 8)) * p;
        return <div key={i} style={{ width: 5, height: h, borderRadius: 8, background: i % 3 === 0 ? "#F472B6" : cor, boxShadow: "0 0 9px " + cor }} />;
      })}</div> :
      <><div style={{ display: "flex", gap: 10, marginBottom: 18 }}>{["IDEIA", "CENA", "RENDER"].map((x, i) => <div key={x} style={{ flex: 1, padding: 12, border: "1px solid " + cor, opacity: prog(t, inicio + i * 0.16, inicio + i * 0.16 + 0.3) }}>{x}<br /><b style={{ fontSize: 28 }}>{["01", "05", "✓"][i]}</b></div>)}</div><div style={{ height: 12, background: "#1F2937" }}><div style={{ width: (p * 100) + "%", height: "100%", background: cor }} /></div></>}
  </div>;
};

const Recorte: React.FC<{ id: MotionStyleId; t: number; inicio: number; titulo: string; cor: string }> = ({ id, t, inicio, titulo, cor }) => {
  const s = mola(t, inicio + 0.15, { damping: 12, stiffness: 220 });
  const comic = id === "explosao-comic";
  const cards = id === "cartoes-em-camadas";
  return <div style={{ position: "absolute", top: "25%", left: 54, right: 54, height: "40%" }}>
    {comic ? <svg viewBox="0 0 500 320" width="100%" height="100%"><path d="M250 4 L290 70 L370 34 L370 112 L480 120 L420 180 L480 245 L385 250 L360 315 L285 270 L220 318 L190 250 L90 282 L110 200 L12 160 L100 120 L70 50 L175 72 Z" fill={cor} stroke="#172033" strokeWidth="9" transform={"rotate(" + ((1 - s) * -8) + " 250 160) scale(" + (0.75 + 0.25 * s) + ")"} /></svg> : null}
    {cards ? <><div style={{ position: "absolute", inset: "20px 40px 20px 20px", background: "#E2B93B", border: "3px solid #172033", transform: "rotate(-8deg) translateY(" + ((1 - s) * 80) + "px)" }} /><div style={{ position: "absolute", inset: "8px 20px 40px 40px", background: "#6A8DFF", border: "3px solid #172033", transform: "rotate(5deg) translateY(" + ((1 - s) * 120) + "px)" }} /></> : null}
    {!comic && !cards ? <><div style={{ position: "absolute", left: "6%", top: "8%", width: "58%", height: "85%", background: "#F36F45", transform: "rotate(-5deg) translateY(" + ((1 - s) * 80) + "px)", boxShadow: "8px 12px 0 #172033" }} /><div style={{ position: "absolute", right: "4%", top: "18%", width: "44%", height: "70%", background: "#82B9A0", transform: "rotate(7deg) translateY(" + ((1 - s) * 110) + "px)", boxShadow: "8px 12px 0 #172033" }} /><div style={{ position: "absolute", left: "24%", top: "28%", width: "48%", padding: 16, background: "#FFFDF8", color: "#172033", fontFamily, fontSize: 26, fontWeight: 900, transform: "rotate(-2deg) scale(" + s + ")" }}>{titulo}</div></> : null}
    {comic ? <div style={{ position: "absolute", top: "26%", left: 0, right: 0, textAlign: "center", fontFamily, fontSize: 43, fontWeight: 1000, color: "#172033", transform: "scale(" + s + ") rotate(-4deg)", textShadow: "2px 2px #FFFFFF" }}>{titulo}</div> : null}
    {cards ? <div style={{ position: "absolute", top: "35%", left: 20, right: 20, textAlign: "center", fontFamily, fontSize: 40, fontWeight: 900, color: "#172033", transform: "scale(" + s + ")" }}>{titulo}</div> : null}
  </div>;
};

export const MotionStyleFrame: React.FC<Props> = ({ id, inicio, fim, titulo, apoio = "" }) => {
  const t = useT();
  const preset = MOTION_STYLES_15.find((x) => x.id === id) ?? MOTION_STYLES_15[0];
  if (t < inicio || t >= fim) return null;
  const s = mola(t, inicio, { damping: 15, stiffness: 170 });
  const apoioVisivel = prog(t, inicio + 0.6, inicio + 0.95);
  let arte: React.ReactNode = null;
  if (preset.familia === "kinetica") arte = <Kinetica id={id} t={t} inicio={inicio} titulo={titulo} cor={preset.cor} />;
  if (preset.familia === "editorial") arte = <Editorial id={id} t={t} inicio={inicio} titulo={titulo} apoio={apoio} cor={preset.cor} />;
  if (preset.familia === "blueprint") arte = <Blueprint id={id} t={t} inicio={inicio} cor={preset.cor} />;
  if (preset.familia === "neon") arte = <Neon id={id} t={t} inicio={inicio} cor={preset.cor} />;
  if (preset.familia === "recorte") arte = <Recorte id={id} t={t} inicio={inicio} titulo={titulo} cor={preset.cor} />;
  return <AbsoluteFill style={{ overflow: "hidden", background: preset.fundo, color: preset.familia === "editorial" || preset.familia === "recorte" ? "#172033" : "#FFFFFF", fontFamily, opacity: Math.min(1, s * 1.4) }}>
    <div style={{ position: "absolute", top: 54, left: 44, right: 44, display: "flex", justifyContent: "space-between", alignItems: "center", fontSize: 15, fontWeight: 800, letterSpacing: 3, color: preset.cor }}>
      <span>LCA · MOTION LAB</span><span>{preset.nome.toUpperCase()}</span>
    </div>
    <div style={{ position: "absolute", top: 104, left: 44, right: 44, height: 2, background: preset.cor, opacity: 0.7 }} />
    {arte}
    {preset.familia !== "kinetica" && preset.familia !== "editorial" && preset.familia !== "recorte" ? <div style={{ position: "absolute", top: "72%", left: 42, right: 42, fontSize: 55, lineHeight: 1.02, fontWeight: 900, textAlign: "center", color: "#FFFFFF", opacity: prog(t, inicio + 0.38, inicio + 0.7) }}>{titulo}</div> : null}
    {preset.familia !== "editorial" ? <div style={{ position: "absolute", top: "84%", left: 52, right: 52, fontSize: 21, lineHeight: 1.3, fontWeight: 600, textAlign: "center", color: preset.familia === "recorte" ? "#354052" : "#C8D3DF", opacity: apoioVisivel }}>{apoio}</div> : null}
    <div style={{ position: "absolute", left: 44, right: 44, bottom: 44, height: 5, background: "rgba(255,255,255,.2)" }}><div style={{ width: (prog(t, inicio, fim) * 100) + "%", height: "100%", background: preset.cor }} /></div>
  </AbsoluteFill>;
};
