import React from "react";
import { AbsoluteFill } from "remotion";
import { MotionStyleFrame } from "../../estilos15";

export const DURACAO_10S = 10;

const CENAS = [
  { inicio: 0, fim: 2, id: "impacto-tipografico" as const, titulo: "DÊ VIDA À IDEIA", apoio: "Tipografia cinética · entrada em batida" },
  { inicio: 2, fim: 4, id: "grade-swiss" as const, titulo: "CLAREZA EM CADA CENA", apoio: "Design editorial · grade e hierarquia" },
  { inicio: 4, fim: 6, id: "rota-desenhada" as const, titulo: "DO PONTO A AO PONTO B", apoio: "Traçado vetorial · movimento contínuo" },
  { inicio: 6, fim: 8, id: "painel-neon" as const, titulo: "DADOS EM MOVIMENTO", apoio: "Painel neon · barras e indicadores" },
  { inicio: 8, fim: 10, id: "colagem-de-papel" as const, titulo: "IDEIAS QUE SE ENCAIXAM", apoio: "Colagem vetorial · camadas com textura visual" },
];

export const Showcase10s: React.FC = () => (
  <AbsoluteFill style={{ background: "#07111F" }}>
    {CENAS.map((cena) => <MotionStyleFrame key={cena.id} id={cena.id} inicio={cena.inicio} fim={cena.fim} titulo={cena.titulo} apoio={cena.apoio} />)}
  </AbsoluteFill>
);
