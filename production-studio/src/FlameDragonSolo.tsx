import React from "react";
import {AbsoluteFill, Audio, Img, Sequence, interpolate, staticFile, useCurrentFrame} from "remotion";

const flameFile = "1797650671521.jpg";
const voiceFile = "audio/flame-dragon-voice.wav";

const FireParticles:React.FC = () => {
  const f = useCurrentFrame();
  return <AbsoluteFill style={{pointerEvents:"none"}}>
    {Array.from({length:34},(_,i)=>{
      const cycle = (f* (1.1 + (i%5)*0.17) + i*83) % 520;
      const x = 250 + ((i*137)%580) + Math.sin(f*.035+i)*34;
      const y = 1160 - cycle;
      const size = 5 + (i%4)*3;
      const opacity = interpolate(cycle,[0,45,390,520],[0,.9,.65,0],{extrapolateLeft:"clamp",extrapolateRight:"clamp"});
      return <div key={i} style={{position:"absolute",left:x,top:y,width:size,height:size*1.8,borderRadius:"70% 30% 65% 35%",transform:"rotate(35deg)",background:i%3===0?"#fff1a8":i%3===1?"#ffb347":"#ff6638",opacity,filter:"blur(1px)",boxShadow:"0 0 18px #ff7b32"}}/>;
    })}
  </AbsoluteFill>;
};

const FlameNinjaHero:React.FC = () => {
  const f = useCurrentFrame();
  const enter = interpolate(f,[0,78],[1180,540],{extrapolateLeft:"clamp",extrapolateRight:"clamp"});
  const fade = interpolate(f,[0,12,440,450],[0,1,1,0],{extrapolateLeft:"clamp",extrapolateRight:"clamp"});
  const speaking = f>=96 && f<218;
  const spin = interpolate(f,[218,280,330],[0,360,540],{extrapolateLeft:"clamp",extrapolateRight:"clamp"});
  const tilt = f<218 ? Math.sin(f*.07)*2 : f<340 ? Math.sin((f-218)*.11)*7 : 0;
  const bob = Math.sin(f*.13)*8;
  const scale = interpolate(f,[0,75,280,450],[.68,1,1.08,1.02],{extrapolateLeft:"clamp",extrapolateRight:"clamp"});
  const order=[0,1,2,3,7,11,15,14,13,12,8,4,5,6,10,9];
  const pose=order[Math.floor(f/7)%order.length];
  const col=pose%4,row=Math.floor(pose/4);
  const aura = f>=215 && f<360;
  return <AbsoluteFill style={{opacity:fade}}>
    <div style={{position:"absolute",left:enter,top:980,width:570,height:570,transform:`translate(-50%,-50%) rotate(${tilt+spin}deg) scale(${scale}) translateY(${bob}px)`,borderRadius:42,overflow:"hidden",background:"#f7f5ef",border:"5px solid #fff",boxShadow:"0 25px 90px #000b, 0 0 65px #ff8a42aa"}}>
      <Img src={staticFile(`ninjas/${flameFile}`)} style={{position:"absolute",width:"400%",height:"400%",maxWidth:"none",left:`-${col*100}%`,top:`-${row*100}%`,objectFit:"fill"}}/>
    </div>
    {aura&&<div style={{position:"absolute",left:"50%",top:980,width:680,height:680,borderRadius:"50%",border:"12px solid #ff9a45",transform:`translate(-50%,-50%) rotate(${f*3}deg) scale(${interpolate(f,[215,270,340,360],[.55,1.1,1.35,.8],{extrapolateLeft:"clamp",extrapolateRight:"clamp"})})`,boxShadow:"0 0 45px #ff7b32, inset 0 0 38px #ffb347",opacity:interpolate(f,[215,245,340,360],[0,.9,.8,0],{extrapolateLeft:"clamp",extrapolateRight:"clamp"})}}/>}
    {aura&&<FireParticles/>}
    {speaking&&<div style={{position:"absolute",top:310,left:95,right:95,padding:"34px 30px",borderRadius:34,background:"#fffaf0",border:"4px solid #ff9a45",color:"#30170e",fontFamily:"Arial,sans-serif",fontSize:43,fontWeight:900,textAlign:"center",lineHeight:1.25,boxShadow:"0 14px 42px #0008"}}>
      {f<150?"I AM FLAME DRAGON.":"FEEL THE HEAT!"}
      <div style={{position:"absolute",bottom:-24,left:"48%",width:38,height:38,background:"#fffaf0",borderRight:"4px solid #ff9a45",borderBottom:"4px solid #ff9a45",transform:"rotate(45deg)"}}/>
    </div>}
  </AbsoluteFill>;
};

export const FlameDragonSolo:React.FC = () => {
  const f=useCurrentFrame();
  const titleOpacity=interpolate(f,[0,18,65,85],[0,1,1,0],{extrapolateLeft:"clamp",extrapolateRight:"clamp"});
  const endingOpacity=interpolate(f,[365,390,445,450],[0,1,1,0],{extrapolateLeft:"clamp",extrapolateRight:"clamp"});
  return <AbsoluteFill style={{background:"radial-gradient(ellipse at 50% 48%,#59301f 0%,#211526 48%,#080d1b 100%)",overflow:"hidden"}}>
    <div style={{position:"absolute",inset:"63% -20% -25%",transform:"rotateX(65deg)",background:"repeating-linear-gradient(90deg,transparent 0 95px,#ffffff14 97px 100px),repeating-linear-gradient(0deg,transparent 0 95px,#ffffff14 97px 100px)"}}/>
    <div style={{position:"absolute",top:120,left:0,right:0,textAlign:"center",fontFamily:"Arial,sans-serif",color:"#ffd9ae",fontSize:25,fontWeight:900,letterSpacing:8,opacity:titleOpacity}}>THE FIRE NINJA</div>
    <FlameNinjaHero/>
    <div style={{position:"absolute",bottom:85,left:0,right:0,textAlign:"center",fontFamily:"Arial,sans-serif",fontSize:23,letterSpacing:5,color:"#ffe1c6",opacity:endingOpacity,textShadow:"0 3px 20px #ff6b25"}}>FLAME DRAGON • AWAKENED</div>
    <Sequence from={96}><Audio src={staticFile(voiceFile)} volume={1}/></Sequence>
  </AbsoluteFill>;
};
