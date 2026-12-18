import React from "react";
import {Composition} from "remotion";
import {NoktebinProduction, ProductionProps} from "./NoktebinProduction";
import {InflationExplainer} from "./InflationExplainer";

const defaults: ProductionProps = {
  title: "نکته‌بین",
  durationSeconds: 15,
  narrationText: "",
  scenes: [
    {start:0,end:3,heading:"سؤال اصلی",caption:"اصل ماجرا چیست؟"},
    {start:3,end:6,heading:"واقعیت",caption:"ادعا را از واقعیت جدا کنیم."},
    {start:6,end:9,heading:"بررسی",caption:"شواهد و جزئیات را بررسی کنیم."},
    {start:9,end:12,heading:"نتیجه",caption:"پیش از تصمیم‌گیری، منبع را بسنجید."},
    {start:12,end:15,heading:"نکته‌بین",caption:"آگاهی، قبل از انتخاب."}
  ]
};

export const Root: React.FC = () => <>
  <Composition
    id="InflationExplainer"
    component={InflationExplainer}
    durationInFrames={1080}
    fps={30}
    width={1080}
    height={1920}
  />
  <Composition
  id="NoktebinProduction"
  component={NoktebinProduction}
  durationInFrames={450}
  fps={30}
  width={1080}
  height={1920}
  defaultProps={defaults}
  calculateMetadata={({props}) => ({
    durationInFrames: Math.max(1, Math.round(props.durationSeconds * 30))
  })}
  />
</>;
