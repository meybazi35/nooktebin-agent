import React from "react";
import {AbsoluteFill, interpolate, useCurrentFrame} from "remotion";

type NinjaProps={color:string;accent:string;kind:"fire"|"storm"|"shadow";x:number;y:number;scale?:number;delay?:number;pose?:number};
const clamp={extrapolateLeft:"clamp" as const,extrapolateRight:"clamp" as const};
const Ninja:React.FC<NinjaProps>=({color,accent,kind,x,y,scale=1,delay=0,pose=0})=>{
 const f=useCurrentFrame();
 const t=Math.max(0,f-delay);
 const bob=Math.sin((f-delay)*0.12)*10;
 const jump=pose===1?Math.abs(Math.sin(t*0.16))*95:0;
 const lean=pose===2?Math.sin(t*0.14)*18:pose===1?Math.sin(t*0.22)*12:0;
 const swing=Math.sin(t*(pose===0?0.08:0.28))* (pose===0?8:42);
 const kick=Math.sin(t*0.28)*(pose===1?32:pose===2?18:5);
 const weaponAngle=(kind==="fire"?-38:kind==="storm"?24:-52)+Math.sin(t*0.3)*(pose===0?4:38);
 return <div style={{position:"absolute",left:x,top:y-bob-jump,transform:`translate(-50%,-50%) scale(${scale}) rotate(${lean}deg)`,width:150,height:220,filter:"drop-shadow(0 18px 12px #0009)"}}>
  <div style={{position:"absolute",left:32,top:4,width:86,height:76,borderRadius:"48% 48% 42% 42%",background:color,border:"5px solid #101827"}}/>
  <div style={{position:"absolute",left:20,top:31,width:110,height:25,background:accent,transform:"rotate(-5deg)",border:"3px solid #101827",borderRadius:8}}/>
  <div style={{position:"absolute",left:45,top:40,width:17,height:8,background:"#fff",borderRadius:"50%"}}/>
  <div style={{position:"absolute",left:88,top:40,width:17,height:8,background:"#fff",borderRadius:"50%"}}/>
  <div style={{position:"absolute",left:60,top:41,width:7,height:7,background:"#101827",borderRadius:"50%"}}/>
  <div style={{position:"absolute",left:103,top:41,width:7,height:7,background:"#101827",borderRadius:"50%"}}/>
  <div style={{position:"absolute",left:37,top:78,width:76,height:82,background:color,border:"5px solid #101827",borderRadius:"25px 25px 18px 18px"}}/>
  <div style={{position:"absolute",left:20,top:88,width:35,height:19,background:color,border:"4px solid #101827",borderRadius:12,transform:`rotate(${-30+swing}deg)`}}/>
  <div style={{position:"absolute",left:95,top:88,width:43,height:18,background:color,border:"4px solid #101827",borderRadius:12,transform:`rotate(${25-swing*1.25}deg)`}}/>
  <div style={{position:"absolute",left:40,top:150,width:25,height:58,background:color,border:"4px solid #101827",borderRadius:12,transform:`rotate(${12+kick}deg)`}}/>
  <div style={{position:"absolute",left:82,top:150,width:25,height:58,background:color,border:"4px solid #101827",borderRadius:12,transform:`rotate(${-12-kick}deg)`}}/>
  <div style={{position:"absolute",left:5,top:102,width:140,height:8,background:accent,borderRadius:8,transform:`rotate(${weaponAngle}deg)`,opacity:.9}}/>
  <div style={{position:"absolute",left:kind==="fire"?117:kind==="storm"?124:118,top:kind==="fire"?-4:kind==="storm"?55:0,width:kind==="storm"?12:8,height:kind==="storm"?155:kind==="fire"?115:100,background:accent,border:"3px solid #101827",borderRadius:8,transform:`rotate(${kind==="storm"?28+Math.sin(t*.3)*35:42+Math.sin(t*.3)*35}deg)`}}/>
  <div style={{position:"absolute",left:kind==="fire"?110:kind==="storm"?105:105,top:kind==="fire"?-18:kind==="storm"?44:-14,width:25,height:25,background:accent,transform:"rotate(45deg)",border:"3px solid #101827",borderRadius:5}}/>
 </div>;
};
const SceneTitle:React.FC<{tag:string;title:string;sub:string}>=({tag,title,sub})=>{
 const f=useCurrentFrame();
 const op=interpolate(f,[0,12],[0,1],clamp);
 return <div style={{position:"absolute",top:110,left:65,right:65,textAlign:"center",opacity:op,fontFamily:"Noto Naskh Arabic, sans-serif",color:"white",textShadow:"0 4px 16px #000"}}>
  <div style={{fontSize:24,letterSpacing:5,color:"#8be9ff",fontWeight:800}}>{tag}</div>
  <div style={{fontSize:62,fontWeight:900,lineHeight:1.3}}>{title}</div>
  <div style={{fontSize:28,color:"#d6e5ff"}}>{sub}</div>
 </div>;
};
const Stage:React.FC<{children:React.ReactNode;accent:string}>=({children,accent})=>{
 const f=useCurrentFrame();
 return <AbsoluteFill style={{background:"radial-gradient(ellipse at 50% 40%, #243d66 0%, #111a34 50%, #080d1d 100%)",perspective:1000,overflow:"hidden"}}>
  <div style={{position:"absolute",inset:"58% -20% -30%",transform:"rotateX(68deg)",background:"repeating-linear-gradient(90deg, transparent 0 95px,#ffffff12 97px 100px),repeating-linear-gradient(0deg, transparent 0 95px,#ffffff12 97px 100px)",borderTop:"2px solid #ffffff22"}}/>
  {Array.from({length:18},(_,i)=><div key={i} style={{position:"absolute",left:(i*173)%1080,top:((i*97)%820)+90,width:3,height:3,borderRadius:"50%",background:accent,opacity:.35+Math.abs(Math.sin(f*.04+i))*.5,boxShadow:`0 0 16px ${accent}`}}/>)}
  {children}
 </AbsoluteFill>;
};
const Burst:React.FC<{color:string;at:number}>=({color,at})=>{
 const f=useCurrentFrame(),p=Math.max(0,f-at),s=interpolate(p,[0,18],[.2,2.4],clamp),o=interpolate(p,[0,4,22],[0,.8,0],clamp);
 return <div style={{position:"absolute",left:"50%",top:"52%",width:180,height:180,borderRadius:"50%",border:`9px solid ${color}`,transform:`translate(-50%,-50%) scale(${s})`,opacity:o,boxShadow:`0 0 55px ${color}`}}/>;
};

const ActionFX:React.FC<{color:string;phase:number;kind:"slash"|"spin"|"dash"|"team"}>=({color,phase,kind})=>{
 const f=useCurrentFrame(),p=f-phase;
 const sweep=interpolate(p,[0,8,24,42],[0,1.15,1.65,2.1],clamp);
 const opacity=interpolate(p,[0,4,20,38,48],[0,.95,.7,.25,0],clamp);
 const rotation=kind==="spin"?p*19:kind==="dash"?-18:kind==="team"?p*3:-32+p*2.8;
 return <div style={{position:"absolute",left:"50%",top:kind==="dash"?"55%":"53%",width:kind==="team"?520:kind==="spin"?420:350,height:kind==="spin"?260:kind==="team"?190:150,transform:`translate(-50%,-50%) rotate(${rotation}deg) scale(${sweep})`,opacity, pointerEvents:"none"}}>
  <div style={{position:"absolute",inset:"15% 2%",borderTop:`12px solid ${color}`,borderRadius:"50%",filter:`drop-shadow(0 0 18px ${color}) blur(1px)`}}/>
  <div style={{position:"absolute",left:"15%",right:"15%",top:"48%",height:5,background:`linear-gradient(90deg,transparent,${color},#fff,transparent)`,boxShadow:`0 0 24px ${color}`}}/>
  {Array.from({length:9},(_,i)=><div key={i} style={{position:"absolute",left:`${10+i*10}%`,top:`${20+(i%3)*25}%`,width:5,height:26,background:color,borderRadius:8,transform:`rotate(${i*41+p*4}deg)`,boxShadow:`0 0 12px ${color}`}}/>)}
 </div>;
};
const LightStone:React.FC=()=>{
 const f=useCurrentFrame(),glow=.55+Math.sin(f*.16)*.25;
 return <div style={{position:"absolute",left:"50%",top:"47%",width:150,height:190,transform:`translate(-50%,-50%) rotate(45deg) scale(${1+Math.sin(f*.12)*.045})`,background:"linear-gradient(135deg,#fff8bd,#ffe16a 45%,#ff9e38)",clipPath:"polygon(50% 0,100% 28%,82% 100%,18% 100%,0 28%)",filter:`drop-shadow(0 0 24px #ffe16a) drop-shadow(0 0 ${38*glow}px #fff2a8)`,opacity:.95}}/>
};

export const NinjaStickerTest:React.FC=()=>{
 const f=useCurrentFrame();
 const section=Math.floor(f/150);
 const flash=interpolate(f%150,[0,8,18],[0,.65,0],clamp);
 return <Stage accent={section===1?"#ff784f":section===2?"#58d8ff":"#b58cff"}>
  <AbsoluteFill style={{background:"#fff",opacity:flash,pointerEvents:"none"}}/>
  {section===0&&<><SceneTitle tag="MYTHIC STICKER SQUAD" title="سه نگهبان افسانه‌ای" sub="سه نگهبان برای بیدار کردن سنگِ نور گرد هم می‌آیند"/><Ninja color="#ed493e" accent="#ffb24c" kind="fire" x={330} y={1050} scale={1.05}/><Ninja color="#258bd8" accent="#7df2ff" kind="storm" x={540} y={1000} scale={1.12}/><Ninja color="#7548b9" accent="#d5a5ff" kind="shadow" x={760} y={1050} scale={1.05}/></>}
  {section===1&&<><ActionFX color="#ff9a42" phase={160} kind="slash"/><SceneTitle tag="01 / FIRE" title="جهش شعله" sub="نگهبان آتش، مُهر نخست را فعال می‌کند"/><Ninja color="#ed493e" accent="#ffb24c" kind="fire" x={540+Math.sin(f*.1)*120} y={1000} scale={1.5} pose={1}/><Burst color="#ff9a42" at={170}/></>}
  {section===2&&<><ActionFX color="#62eaff" phase={310} kind="spin"/><SceneTitle tag="02 / STORM" title="چرخش رعد" sub="نیزه‌ی رعد، موج دوم را آزاد می‌کند"/><Ninja color="#258bd8" accent="#7df2ff" kind="storm" x={540} y={1010} scale={1.5} pose={2}/><Burst color="#62eaff" at={320}/></>}
  {section===3&&<><ActionFX color="#b98aff" phase={460} kind="dash"/><SceneTitle tag="03 / SHADOW" title="لغزش سایه" sub="نینجای سایه از میان شکاف‌ها عبور می‌کند"/><Ninja color="#7548b9" accent="#d5a5ff" kind="shadow" x={540+Math.sin(f*.18)*210} y={1000} scale={1.45} pose={1}/><Burst color="#b98aff" at={470}/></>}
  {section===4&&<><ActionFX color="#fff0a0" phase={610} kind="team"/><SceneTitle tag="TEAM COMBO" title="مُهر سه‌گانه" sub="سه نیرو هم‌زمان، سپر نور را روشن می‌کنند"/><Ninja color="#ed493e" accent="#ffb24c" kind="fire" x={330} y={1010} scale={1.05} pose={1}/><Ninja color="#258bd8" accent="#7df2ff" kind="storm" x={540} y={980} scale={1.1} pose={2}/><Ninja color="#7548b9" accent="#d5a5ff" kind="shadow" x={750} y={1010} scale={1.05} pose={1}/><Burst color="#fff0a0" at={620}/></>}
  {section===5&&<><LightStone/><SceneTitle tag="NEXT CHAPTER" title="سنگِ نور بیدار شد" sub="NINJA STICKER TEST"/><Ninja color="#ed493e" accent="#ffb24c" kind="fire" x={330} y={1010} scale={1.0}/><Ninja color="#258bd8" accent="#7df2ff" kind="storm" x={540} y={980} scale={1.05}/><Ninja color="#7548b9" accent="#d5a5ff" kind="shadow" x={750} y={1010} scale={1.0}/></>}
  <div style={{position:"absolute",bottom:45,left:0,right:0,textAlign:"center",fontFamily:"Arial,sans-serif",fontSize:19,letterSpacing:5,color:"#b9c9e8"}}>2D STICKERS  ×  2.5D CINEMATIC WORLD</div>
 </Stage>;
};
