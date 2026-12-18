import React from "react";
import {AbsoluteFill, Audio, interpolate, staticFile, useCurrentFrame, useVideoConfig} from "remotion";

const clamp={extrapolateLeft:"clamp" as const,extrapolateRight:"clamp" as const};
const fade=(f:number,n:number)=>interpolate(f,[0,12,Math.max(13,n-12),n],[0,1,1,0],clamp);

const Wallet:React.FC<{f:number}> = ({f}) => {
  const lift=interpolate(f,[0,35,110],[65,0,-18],clamp);
  const coins=interpolate(f,[20,65,110],[0,1,1],clamp);
  return <g transform={"translate(540 "+(790+lift)+")"}>
    <rect x="-270" y="-170" width="540" height="360" rx="55" fill="#294968" stroke="#82ded7" strokeWidth="9"/>
    <path d="M-270 -50 Q0 20 270 -50" fill="none" stroke="#a8eee6" strokeWidth="7"/>
    <rect x="80" y="5" width="220" height="120" rx="32" fill="#17334f" stroke="#eabd64" strokeWidth="7"/>
    <circle cx="185" cy="65" r="15" fill="#eabd64"/>
    {[-145,0,145].map((x,i)=><g key={i} transform={"translate("+x+" "+(-235-i*8)+")"} opacity={coins}>
      <circle r="48" fill="#eabd64" stroke="#fff0bd" strokeWidth="6"/>
      <circle r="32" fill="none" stroke="#9c702e" strokeWidth="4"/>
      <text y="15" textAnchor="middle" fontSize="42" fill="#805a25" fontWeight="900">ت</text>
    </g>)}
  </g>;
};

const Basket:React.FC<{f:number}> = ({f}) => {
  const size=interpolate(f,[0,60,130],[1,1,.68],clamp);
  return <g transform="translate(540 800)">
    <rect x="-245" y="-345" width="490" height="90" rx="28" fill="#173b59" stroke="#eabd64" strokeWidth="4"/>
    <text x="0" y="-285" textAnchor="middle" fill="#ffe1a0" fontSize="46" fontWeight="900">۱۰۰ واحد پول</text>
    <g transform={"translate(0 60) scale("+size+")"}>
      <path d="M-260 -75 L260 -75 L205 245 Q0 320 -205 245Z" fill="#214967" stroke="#78d8d1" strokeWidth="12"/>
      <path d="M-175 -80 Q-145 -260 0 -260 Q145 -260 175 -80" fill="none" stroke="#78d8d1" strokeWidth="18"/>
      <rect x="-195" y="-120" width="115" height="150" rx="22" fill="#e87578"/>
      <circle cx="0" cy="-145" r="78" fill="#eabd64"/>
      <path d="M65 -85 Q155 -180 220 -80 L205 30 L90 20Z" fill="#65b99c"/>
      <rect x="-85" y="-25" width="115" height="115" rx="18" fill="#a28ed6"/>
    </g>
    <text x="0" y="470" textAnchor="middle" fill="#dceaf5" fontSize="34">قدرت خرید می‌تواند کمتر شود</text>
  </g>;
};

const PriceChart:React.FC<{f:number}> = ({f}) => {
  const p=interpolate(f,[0,65,150],[0,1,1],clamp);
  const heights=[150,220,305,420];
  return <g transform="translate(540 800)">
    {heights.map((h,i)=><g key={i} transform={"translate("+(-255+i*170)+" 0)"}>
      <rect x="-48" y={280-h*p} width="96" height={h*p} rx="17" fill={i===3?"#eabd64":"#1dbbb6"}/>
      <text y="335" textAnchor="middle" fill="#dceaf5" fontSize="27">{["اول","بعد","سپس","امروز"][i]}</text>
    </g>)}
    <path d="M-330 285 H330" stroke="#7894aa" strokeWidth="5"/>
    <text x="0" y="-390" textAnchor="middle" fill="#fff" fontSize="48" fontWeight="900">قیمت‌ها افزایش می‌یابند</text>
    <rect x="-210" y="410" width="420" height="65" rx="24" fill="#51402e" stroke="#eabd64" strokeWidth="3"/>
    <text x="0" y="454" textAnchor="middle" fill="#ffe1a0" fontSize="27">نمایش مفهومی؛ نه آمار واقعی</text>
  </g>;
};

const Inflation:React.FC<{f:number}> = ({f}) => {
  const angle=interpolate(f,[0,180],[0,360],clamp);
  return <g transform="translate(540 790)">
    <circle r="235" fill="#153b59" stroke="#1dbbb6" strokeWidth="9"/>
    <circle r="175" fill="none" stroke="#eabd64" strokeWidth="7" strokeDasharray="17 17" transform={"rotate("+angle+")"}/>
    <text x="0" y="-25" textAnchor="middle" fill="#fff" fontSize="70" fontWeight="900">تورم</text>
    <text x="0" y="75" textAnchor="middle" fill="#eabd64" fontSize="58">↑</text>
    <text x="0" y="355" textAnchor="middle" fill="#dceaf5" fontSize="34">افزایش سطح عمومی قیمت‌ها</text>
  </g>;
};

const EndCard:React.FC<{f:number}> = ({f}) => {
  const s=interpolate(f,[0,28,90],[.82,1,1],clamp);
  return <g transform={"translate(540 760) scale("+s+")"}>
    <circle r="190" fill="#153b59" stroke="#1dbbb6" strokeWidth="8"/>
    <path d="M-95 0 Q0 -105 95 0 Q0 105 -95 0Z" fill="none" stroke="#fff" strokeWidth="13"/>
    <circle r="32" fill="#eabd64"/>
    <text x="0" y="285" textAnchor="middle" fill="#fff" fontSize="78" fontWeight="900">نکته‌بین</text>
    <text x="0" y="355" textAnchor="middle" fill="#c6dce9" fontSize="32">عدد پول کافی نیست؛ قدرت خرید مهم است.</text>
    <rect x="-205" y="425" width="410" height="88" rx="44" fill="#1dbbb6"/>
    <text x="0" y="482" textAnchor="middle" fill="#0b2338" fontSize="42" fontWeight="900">دنبال کنید</text>
  </g>;
};

export const InflationExplainer:React.FC = () => {
  const frame=useCurrentFrame();
  const {fps}=useVideoConfig();
  const t=frame/fps;
  const scenes=[
    {a:0,b:6,title:"چرا با همان پول، کمتر می‌خریم؟",sub:"تا حالا این تجربه را داشته‌ای؟"},
    {a:6,b:13,title:"سبد خرید کوچک‌تر می‌شود",sub:"بودجه ثابت است؛ اما خرید تغییر می‌کند."},
    {a:13,b:20,title:"قیمت‌ها افزایش پیدا می‌کنند",sub:"این نمودار فقط یک نمایش مفهومی است."},
    {a:20,b:28,title:"به این پدیده تورم می‌گویند",sub:"افزایش سطح عمومی قیمت‌ها، قدرت خرید را کاهش می‌دهد."},
    {a:28,b:36,title:"قدرت خرید مهم است",sub:"عدد پول تنها بخشی از ماجراست."}
  ];
  const idx=Math.max(0,scenes.findIndex(s=>t>=s.a&&t<s.b));
  const scene=scenes[idx]||scenes[4];
  const local=frame-Math.round(scene.a*fps);
  const opacity=fade(local,Math.round((scene.b-scene.a)*fps));
  return <AbsoluteFill style={{background:"linear-gradient(155deg,#091629 0%,#102b47 58%,#0a192d 100%)",fontFamily:"Noto Sans Arabic, sans-serif"}}>
    <AbsoluteFill style={{justifyContent:"flex-start",alignItems:"center",paddingTop:70}}>
      <div style={{fontSize:32,color:"#c8f6f1",fontWeight:900}}>نکته‌بین</div>
    </AbsoluteFill>
    <svg width="1080" height="1920" viewBox="0 0 1080 1920" style={{position:"absolute",inset:0}}>
      <defs><radialGradient id="glow"><stop offset="0%" stopColor="#245777" stopOpacity=".65"/><stop offset="100%" stopColor="#0b1628" stopOpacity="0"/></radialGradient></defs>
      <circle cx="540" cy="790" r="650" fill="url(#glow)"/>
      <g opacity={opacity}>
        {idx===0&&<Wallet f={local}/>}
        {idx===1&&<Basket f={local}/>}
        {idx===2&&<PriceChart f={local}/>}
        {idx===3&&<Inflation f={local}/>}
        {idx===4&&<EndCard f={local}/>}
      </g>
    </svg>
    <div style={{position:"absolute",left:58,right:58,bottom:175,padding:"30px 26px",borderRadius:28,background:"rgba(4,13,27,.9)",border:"1px solid rgba(29,187,182,.5)",textAlign:"center",opacity}}>
      <div style={{fontSize:40,color:"#eabd64",fontWeight:900,marginBottom:12,lineHeight:1.5}}>{scene.title}</div>
      <div style={{fontSize:33,color:"#f5f8fc",fontWeight:700,lineHeight:1.6}}>{scene.sub}</div>
    </div>
    <Audio src={staticFile("audio/farid-narration.mp3")} volume={1}/>
    <Audio src={staticFile("audio/scene-sfx.wav")} volume={0.2}/>
    <Audio src={staticFile("audio/background-music.wav")} volume={0.05}/>
  </AbsoluteFill>;
};
