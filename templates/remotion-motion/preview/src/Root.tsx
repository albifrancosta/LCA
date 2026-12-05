import React from "react";
import { Composition } from "remotion";
import { Showcase10s } from "./Showcase10s";

export const RemotionRoot: React.FC = () => (
  <Composition id="LcaMotion10s" component={Showcase10s} durationInFrames={300} fps={30} width={720} height={1280} />
);
