import React from "react";
import { Composition } from "remotion";
import { GoldenKey } from "./video";

export const Root: React.FC = () => <Composition id="GoldenKey" component={GoldenKey} durationInFrames={300} fps={30} width={1080} height={1920} />;
