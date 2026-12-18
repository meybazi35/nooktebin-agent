import React from "react";
import {AbsoluteFill, interpolate, useCurrentFrame, useVideoConfig} from "remotion";

const clamp={extrapolateLeft:"clamp" as const,extrapolateRight:"clamp" as const};
const scenes=[
  {title:"تصویر دوبعدی، حس سه‌بعدی",sub:"لایه‌ها در عمق حرکت می‌کنند",kind:0},
  {title:"حرکت دوربین در فضا",sub:"زاویه و پرسپکتیو، عمق می‌سازند",kind:1},
  {title:"عناصر شناور",sub:"اشیای تخت در چند فاصله قرار می‌گیرند",kind:2},
  {title:"پارالاکس",sub:"هر لایه با سرعت متفاوت حرکت می‌کند",kind:3},
  {title:"۲٫۵ بعدی؛ ترکیب دو دنیا",sub:"گرافیک دوبعدی با اجرای فضایی",kind:4}
];

const FloatingCard:React.FC<{x:number;y:number;z:number;rotate:number;color:string;scale?:number;label:string;frame:number}> =
({x,y,z,rotate,color,scale=1,label,frame})=>{
  const bob=Math.sin((frame/30)+(x/120))*16;
  return <div style={{position:"absolute",left:x,top:y,width:270,height:300,transform:`translate3d(0,${bob}px,${z}px) rotateY(${rotate}deg) scale(${scale})`,transformStyle:"preserve-3d",borderRadius:32,background:color,boxShadow:"0 28px 55px rgba(0,0,0,.38)",border:"3px solid rgba(255,255,255,.55)",display:"flex",alignItems:"center",justifyContent:"center",flexDirection:"column",color:"#10253a"}}>
    <div style={{width:110,height:110,borderRadius:28,background:"rgba(255,255,255,.72)",display:"flex",alignItems:"center",justifyContent:"center",fontSize:70,fontWeight:900}}>✦</div>
    <div style={{fontSize:30,fontWeight:900,marginTop:24}}>{label}</div>
  </div>;
};

export const TwoDInThreeD:React.FC=()=>{
 const frame=useCurrentFrame();
 const {fps}=useVideoConfig();
 const seconds=frame/fps;
 const index=Math.min(4,Math.floor(seconds/3));
 const local=frame-index*3*fps;
 const scene=scenes[index];
 const enter=interpolate(local,[0,18],[.82,1],clamp);
 const yaw=interpolate(local,[0,90],[12,-12],clamp);
 const camera=interpolate(frame,[0,450],[0,1],clamp);
 const depthShift=Math.sin(frame/42)*22;
 return <AbsoluteFill style={{background:"linear-gradient(145deg,#07172a 0%,#123b59 58%,#08192d 100%)",fontFamily:"Noto Naskh Arabic,serif",overflow:"hidden"}}>
   <div style={{position:"absolute",inset:0,backgroundImage:"radial-gradient(circle at 50% 42%,rgba(37,177,184,.24),transparent 48%)"}}/>
   <div style={{position:"absolute",top:54,left:0,right:0,textAlign:"center",color:"#bdeee9",fontSize:30,fontWeight:900,letterSpacing:2}}>نکته‌بین | آزمایش سبک بصری</div>
   <div style={{position:"absolute",left:0,right:0,top:250,bottom:390,perspective:1100,perspectiveOrigin:"50% 50%"}}>
    <div style={{position:"absolute",inset:0,transformStyle:"preserve-3d",transform:`rotateX(${-4+Math.sin(frame/70)*3}deg) rotateY(${yaw}deg) scale(${enter}) translateX(${depthShift}px)`}}>
      <div style={{position:"absolute",left:"10%",top:"16%",width:"80%",height:"66%",border:"2px solid rgba(151,235,229,.2)",borderRadius:50,transform:"translateZ(-220px) rotateX(58deg)",background:"linear-gradient(135deg,rgba(33,83,115,.18),rgba(8,24,44,.1))"}}/>
      <FloatingCard x={70} y={230} z={-80+camera*35} rotate={-14} color="#f0bd69" label="لایه عقب" frame={frame}/>
      <FloatingCard x={390} y={80} z={90+camera*60} rotate={8} color="#71d0c3" scale={1.12} label="لایه میانی" frame={frame}/>
      <FloatingCard x={720} y={250} z={-10-camera*30} rotate={16} color="#d89aaf" label="لایه جلو" frame={frame}/>
      <div style={{position:"absolute",left:"34%",top:"66%",width:330,height:10,background:"rgba(0,0,0,.28)",filter:"blur(18px)",transform:"translateZ(-120px)"}}/>
    </div>
   </div>
   <div style={{position:"absolute",bottom:170,left:54,right:54,textAlign:"center",padding:"28px 24px",borderRadius:28,background:"rgba(3,13,26,.88)",border:"1px solid rgba(113,208,195,.5)"}}>
    <div style={{fontSize:43,color:"#f0bd69",fontWeight:900,lineHeight:1.55}}>{scene.title}</div>
    <div style={{fontSize:32,color:"#f4f8fc",marginTop:10,lineHeight:1.6}}>{scene.sub}</div>
   </div>
   <div style={{position:"absolute",bottom:70,left:0,right:0,textAlign:"center",color:"rgba(221,240,248,.65)",fontSize:22}}>تست فنی ۱۵ ثانیه‌ای • ۲٫۵بعدی</div>
 </AbsoluteFill>;
};
