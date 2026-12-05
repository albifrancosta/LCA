import React from "react";
import { Easing, interpolate, spring, useCurrentFrame } from "remotion";

export const FPS = 30;
export const W = 1080;
export const H = 1920;
export const fontFamily = "Arial, Helvetica, sans-serif";

const limites = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;

/** Tempo absoluto em segundos, compatível com os componentes de motion do LCA. */
export const useT = () => useCurrentFrame() / FPS;

/** Progresso 0–1 entre dois tempos, com saída suave. */
export const prog = (t: number, inicio: number, fim: number, easing = Easing.out(Easing.cubic)) =>
  interpolate(t, [inicio, fim], [0, 1], { ...limites, easing });

/** Entrada com mola calculada em segundos. */
export const mola = (t: number, inicio: number, config = { damping: 14, stiffness: 160 }) =>
  t < inicio ? 0 : spring({ frame: (t - inicio) * FPS, fps: FPS, config });
