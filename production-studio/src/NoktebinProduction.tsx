import React from "react";
import {AbsoluteFill, Audio, interpolate, staticFile, useCurrentFrame, useVideoConfig} from "remotion";

type SceneBeat = {start:number;end:number;heading:string;caption:string;purpose?:string};
export type ProductionProps = {title:string;durationSeconds:number;scenes:SceneBeat[];narrationText:string};

const clamp = {extrapolateLeft:"clamp" as const, extrapolateRight:"clamp" as const};
const fade = (frame:number, length:number, fps:number) =>
  interpolate(frame,[0,Math.max(1,Math.round(.28*fps)),Math.max(2,length-Math.round(.28*fps)),length],[0,1,1,0],clamp);

const BrandMark: React.FC<{size?:number}> = ({size=88}) => (
  <svg width={size} height={size} viewBox="0 0 100 100">
    <circle cx="50" cy="50" r="44" fill="#12c6c8"/>
    <circle cx="50" cy="50" r="31" fill="#10203a"/>
    <path d="M22 51 Q50 19 78 51 Q50 82 22 51Z" fill="none" stroke="#fff" strokeWidth="5"/>
    <circle cx="50" cy="51" r="10" fill="#f4bd55"/>
    <circle cx="50" cy="51" r="4" fill="#10203a"/>
    <path d="M75 23 L82 14 M82 14 L86 25" stroke="#f4bd55" strokeWidth="4" strokeLinecap="round"/>
  </svg>
);

const PhoneFeed: React.FC<{frame:number}> = ({frame}) => {
  const lift = interpolate(frame,[0,18,75,89],[55,0,0,-18],clamp);
  const pulse = 1 + .025*Math.sin(frame/5);
  return <g transform={`translate(540 820) translate(0 ${lift}) scale(${pulse})`}>
    <defs><clipPath id="phone-feed-screen"><rect x="-220" y="-385" width="440" height="770" rx="42"/></clipPath></defs>
    <rect x="-250" y="-420" width="500" height="840" rx="64" fill="#0b1426" stroke="#e8f4ff" strokeWidth="9"/>
    <rect x="-220" y="-385" width="440" height="770" rx="42" fill="#f6f8fc"/>
    <g clipPath="url(#phone-feed-screen)">
    <rect x="-70" y="-370" width="140" height="14" rx="7" fill="#26334b"/>
    <circle cx="-165" cy="-315" r="25" fill="#13bfc5"/>
    <text x="-125" y="-305" fontSize="27" fill="#15233b" fontWeight="700">ویدئوی وایرال</text>
    <rect x="-190" y="-270" width="380" height="360" rx="24" fill="#182c4d"/>
    <rect x="-165" y="-245" width="330" height="310" rx="18" fill="#26476b"/>
    <circle cx="0" cy="-95" r="72" fill="#f3b84e" opacity=".96"/>
    <path d="M-22 -133 L-22 -57 L43 -95Z" fill="#13233c"/>
    <rect x="-150" y="115" width="260" height="18" rx="9" fill="#243550"/>
    <rect x="-150" y="150" width="320" height="13" rx="6" fill="#a9b5c7"/>
    <circle cx="-150" cy="220" r="18" fill="#ef6a76"/>
    <circle cx="-88" cy="220" r="18" fill="#13bfc5"/>
    <circle cx="-26" cy="220" r="18" fill="#f3b84e"/>
    <rect x="70" y="205" width="100" height="28" rx="14" fill="#dbe3ee"/>
    <text x="0" y="300" fontSize="22" textAnchor="middle" fill="#52627a">ادعاهای پربازدید</text>
    </g>
  </g>;
};

const PauseAndInspect: React.FC<{frame:number}> = ({frame}) => {
  const scale = interpolate(frame,[90,105,205,209],[.72,1,1,1.08],clamp);
  const ring = interpolate(frame,[90,130,205],[.65,1,1.15],clamp);
  const turn = interpolate(frame,[90,205],[0,18],clamp);
  return <g transform={`translate(540 770) scale(${scale})`}>
    <rect x="-300" y="-255" width="600" height="510" rx="38" fill="#172945" stroke="#2b496d" strokeWidth="3"/>
    <text x="0" y="-155" fontSize="38" fill="#fff" textAnchor="middle" fontWeight="700">یک ادعا دیدی؟</text>
    <rect x="-190" y="-105" width="380" height="92" rx="22" fill="#223b5d"/>
    <text x="0" y="-45" fontSize="31" fill="#f5c15d" textAnchor="middle">قبل از باور...</text>
    <circle cx="-125" cy="100" r="65" fill="#11bec5" opacity=".18"/>
    <rect x="-148" y="60" width="22" height="82" rx="7" fill="#f4bd55"/>
    <rect x="-92" y="60" width="22" height="82" rx="7" fill="#f4bd55"/>
    <g transform={`translate(110 95) rotate(${turn})`}>
      <circle r={112*ring} fill="none" stroke="#12c6c8" strokeWidth="12" opacity=".9"/>
      <circle r={77*ring} fill="none" stroke="#f4bd55" strokeWidth="4" opacity=".55"/>
      <path d="M78 78 L155 155" stroke="#12c6c8" strokeWidth="24" strokeLinecap="round"/>
    </g>
    <text x="0" y="220" fontSize="30" fill="#fff" textAnchor="middle" fontWeight="700">مکث کن • بررسی کن</text>
  </g>;
};

const BrandReveal: React.FC<{frame:number}> = ({frame}) => {
  const s = interpolate(frame,[210,230,299],[.65,1,1],clamp);
  const glow = .3 + .2*Math.sin(frame/7);
  return <g transform={`translate(540 760) scale(${s})`}>
    <circle r="245" fill="#12c6c8" opacity={glow*.22}/>
    <circle r="190" fill="none" stroke="#f4bd55" strokeWidth="3" opacity=".8"/>
    <g transform="translate(-100 -120)"><BrandMark size={200}/></g>
    <text x="0" y="165" fontSize="72" fill="#fff" fontWeight="900" textAnchor="middle">نکته‌بین</text>
    <text x="0" y="235" fontSize="30" fill="#b9d8e8" textAnchor="middle">جایی برای نگاه دقیق‌تر</text>
    <path d="M-220 300 H220" stroke="#12c6c8" strokeWidth="5" strokeLinecap="round"/>
  </g>;
};

const FollowEnd: React.FC<{frame:number}> = ({frame}) => {
  const bob = Math.sin(frame/5)*8;
  return <g transform={`translate(540 ${750+bob})`}>
    <g transform="translate(-90 -105)"><BrandMark size={180}/></g>
    <text x="0" y="165" fontSize="70" fill="#fff" fontWeight="900" textAnchor="middle">نکته‌بین</text>
    <rect x="-210" y="225" width="420" height="100" rx="50" fill="#12c6c8"/>
    <text x="0" y="290" fontSize="46" fill="#10203a" fontWeight="900" textAnchor="middle">دنبال کنید</text>
    <text x="0" y="390" fontSize="29" fill="#c6d7e9" textAnchor="middle">قبل از باور، بررسی کن.</text>
  </g>;
};

export const NoktebinProduction: React.FC<ProductionProps> = (props) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const seconds = frame/fps;
  const sceneIndex = Math.max(0, props.scenes.findIndex(s => seconds>=s.start && seconds<s.end));
  const active = props.scenes[sceneIndex] ?? props.scenes[props.scenes.length-1];
  const localFrame = Math.max(0,Math.round((seconds-(active?.start ?? 0))*fps));
  const length = Math.max(1,Math.round(((active?.end ?? props.durationSeconds)-(active?.start ?? 0))*fps));
  const opacity = fade(localFrame,length,fps);
  const sceneStart = active?.start ?? 0;
  return <AbsoluteFill style={{background:"linear-gradient(160deg,#0c172b 0%,#142b49 58%,#0b172a 100%)",fontFamily:"Noto Sans Arabic, sans-serif"}}>
    <AbsoluteFill style={{justifyContent:"flex-start",alignItems:"center",paddingTop:82}}>
      <div style={{display:"flex",alignItems:"center",gap:18}}>
        <BrandMark size={54}/>
        <div style={{color:"#fff",fontSize:34,fontWeight:900,letterSpacing:1}}>نکته‌بین</div>
      </div>
    </AbsoluteFill>
    <svg width="1080" height="1920" viewBox="0 0 1080 1920" style={{position:"absolute",inset:0}}>
      <defs>
        <radialGradient id="halo"><stop offset="0%" stopColor="#1c5470" stopOpacity=".6"/><stop offset="100%" stopColor="#10203a" stopOpacity="0"/></radialGradient>
      </defs>
      <circle cx="540" cy="790" r="570" fill="url(#halo)"/>
      <g opacity={opacity}>
        {sceneIndex===0 && <PhoneFeed frame={frame}/>}
        {sceneIndex===1 && <PauseAndInspect frame={frame}/>}
        {sceneIndex===2 && <BrandReveal frame={frame}/>}
        {sceneIndex>=3 && <FollowEnd frame={frame}/>}
      </g>
    </svg>
    <AbsoluteFill style={{justifyContent:"flex-end",alignItems:"center",padding:"0 72px 210px",pointerEvents:"none"}}>
      <div style={{width:"100%",textAlign:"center",opacity:Math.min(1,opacity*1.15),padding:"26px 28px",background:"rgba(5,13,27,.78)",border:"1px solid rgba(18,198,200,.42)",borderRadius:28}}>
        <div style={{color:"#f4bd55",fontSize:37,fontWeight:800,marginBottom:14}}>{active?.heading}</div>
        <div style={{color:"#fff",fontSize:49,fontWeight:900,lineHeight:1.45}}>{active?.caption}</div>
      </div>
    </AbsoluteFill>
    <Audio src={staticFile("audio/farid-narration.mp3")} volume={1}/>
    <Audio src={staticFile("audio/scene-sfx.wav")} volume={0.28}/>
    <Audio src={staticFile("audio/background-music.wav")} volume={0.08}/>
  </AbsoluteFill>;
};
