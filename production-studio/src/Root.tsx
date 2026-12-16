import React from "react";
import {Composition} from "remotion";
import {NoktebinProduction, ProductionProps} from "./NoktebinProduction";

const defaults: ProductionProps = {
  title: "نکته‌بین",
  durationSeconds: 45,
  narrationText: "",
  scenes: [
    {start:0,end:7,heading:"سؤال اصلی",caption:"اصل ماجرا چیست؟"},
    {start:7,end:17,heading:"واقعیت",caption:"ادعا را از واقعیت جدا کنیم."},
    {start:17,end:31,heading:"بررسی",caption:"شواهد و جزئیات را بررسی کنیم."},
    {start:31,end:40,heading:"نتیجه",caption:"پیش از تصمیم‌گیری، منبع را بسنجید."},
    {start:40,end:45,heading:"نکته‌بین",caption:"آگاهی، قبل از انتخاب."}
  ]
};
export const Root: React.FC = () => <Composition
  id="NoktebinProduction"
  component={NoktebinProduction}
  durationInFrames={1350}
  fps={30}
  width={1080}
  height={1920}
  defaultProps={defaults}
/>;
