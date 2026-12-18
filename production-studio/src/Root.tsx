// Dedicated economic motion-graphics entry point.
import React from "react";
import {Composition} from "remotion";
import {InflationExplainer} from "./InflationExplainer";

export const Root:React.FC = () => (
  <Composition
    id="InflationExplainer"
    component={InflationExplainer}
    durationInFrames={1080}
    fps={30}
    width={1080}
    height={1920}
  />
);
