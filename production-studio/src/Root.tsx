import React from "react";
import {Composition} from "remotion";
import {InflationExplainer} from "./InflationExplainer";
import {TwoDInThreeD} from "./TwoDInThreeD";
import {CameraAngles2D3D} from "./CameraAngles2D3D";
import {NinjaStickerTest} from "./NinjaStickerTest";
import {FlameDragonSolo} from "./FlameDragonSolo";

export const Root:React.FC=()=>(
 <>
  <Composition id="InflationExplainer" component={InflationExplainer} durationInFrames={1080} fps={30} width={1080} height={1920}/>
  <Composition id="TwoDInThreeD" component={TwoDInThreeD} durationInFrames={450} fps={30} width={1080} height={1920}/>
  <Composition id="CameraAngles2D3D" component={CameraAngles2D3D} durationInFrames={540} fps={30} width={1080} height={1920}/>
  <Composition id="NinjaStickerTest" component={NinjaStickerTest} durationInFrames={900} fps={30} width={1080} height={1920}/>
  <Composition id="FlameDragonSolo" component={FlameDragonSolo} durationInFrames={450} fps={30} width={1080} height={1920}/>
 </>
);
