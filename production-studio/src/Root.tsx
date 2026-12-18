import React from "react";
import {Composition} from "remotion";
import {InflationExplainer} from "./InflationExplainer";
import {TwoDInThreeD} from "./TwoDInThreeD";

export const Root:React.FC=()=>(
 <>
  <Composition id="InflationExplainer" component={InflationExplainer} durationInFrames={1080} fps={30} width={1080} height={1920}/>
  <Composition id="TwoDInThreeD" component={TwoDInThreeD} durationInFrames={450} fps={30} width={1080} height={1920}/>
 </>
);
