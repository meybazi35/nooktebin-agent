import React from "react";
import {AbsoluteFill, Audio, Img, interpolate, staticFile, useCurrentFrame, useVideoConfig} from "remotion";

type ElementKind="fire"|"ice"|"shadow"|"lightning";
type HeroData={name:string;fa:string;element:ElementKind;color:string;glow:string;prop:string};
const heroes:HeroData[]=[
 {name:"EMBER",fa:"شعلهٔ آغاز",element:"fire",color:"#ff633e",glow:"#ffb347",prop:"SUNFLARE ORB"},
 {name:"GLACIER",fa:"قدرت یخ",element:"ice",color:"#4bd9f4",glow:"#d6fbff",prop:"FROST PRISM"},
 {name:"VIOLET",fa:"سایه‌ای در حرکت",element:"shadow",color:"#a67aff",glow:"#e3c9ff",prop:"ECHO RIBBON"},
 {name:"SPARK",fa:"نیروی رعد",element:"lightning",color:"#ffe15b",glow:"#fff7b2",prop:"GLOW LOOP"}
];
const clamp={extrapolateLeft:"clamp" as const,extrapolateRight:"clamp" as const};
const Hero:React.FC<{data:HeroData;index:number;group?:boolean}> = ({data,index,group=false})=>{
 const f=useCurrentFrame();
 const bob=Math.sin(f*.11+index*1.7)*13;
 const turn=Math.sin(f*.045+index)*5;
 const pulse=.94+Math.sin(f*.16+index)*.045;
 const accent=data.color;
 return <div style={{position:"absolute",left:"50%",top:"53%",width:group?230:430,height:group?410:720,transform:`translate(-50%,-50%) translateY(${bob}px) rotate(${turn}deg) scale(${group?.72:1})`,transformOrigin:"center",filter:`drop-shadow(0 24px 24px #0009) drop-shadow(0 0 34px ${data.glow}55)`}}>
  <div style={{position:"absolute",left:"50%",top:"8%",width:"82%",height:"38%",transform:"translateX(-50%)",borderRadius:"48% 48% 43% 43%",background:`radial-gradient(circle at 35% 25%,#fff9,${data.glow} 12%,${accent} 46%,#17182e 100%)`,border:"8px solid #11162b",boxShadow:`inset -16px -20px 30px #090e20aa,0 0 45px ${accent}77`}}/>
  <div style={{position:"absolute",left:"22%",top:"22%",width:"19%",height:"7%",borderRadius:"50%",background:"#fff",boxShadow:"0 0 10px #fff"}}/>
  <div style={{position:"absolute",right:"22%",top:"22%",width:"19%",height:"7%",borderRadius:"50%",background:"#fff",boxShadow:"0 0 10px #fff"}}/>
  <div style={{position:"absolute",left:"29%",top:"23%",width:"7%",height:"5%",borderRadius:"50%",background:"#172039"}}/>
  <div style={{position:"absolute",right:"29%",top:"23%",width:"7%",height:"5%",borderRadius:"50%",background:"#172039"}}/>
  <div style={{position:"absolute",left:"43%",top:"31%",width:"14%",height:"3%",borderBottom:"5px solid #172039",borderRadius:"50%"}}/>
  <div style={{position:"absolute",left:"50%",top:"43%",width:"65%",height:"35%",transform:"translateX(-50%)",clipPath:"polygon(20% 0,80% 0,100% 80%,50% 100%,0 80%)",background:`linear-gradient(135deg,${data.glow},${accent} 45%,#20213b)`,border:"7px solid #11162b",boxShadow:`0 0 35px ${accent}66`}}/>
  <div style={{position:"absolute",left:"4%",top:"48%",width:"30%",height:"13%",borderRadius:28,background:accent,border:"7px solid #11162b",transform:`rotate(${-28+Math.sin(f*.13+index)*18}deg)`}}/>
  <div style={{position:"absolute",right:"4%",top:"48%",width:"30%",height:"13%",borderRadius:28,background:accent,border:"7px solid #11162b",transform:`rotate(${28-Math.sin(f*.13+index)*18}deg)`}}/>
  <div style={{position:"absolute",left:"24%",top:"74%",width:"22%",height:"24%",borderRadius:22,background:"#252b48",border:"7px solid #11162b",transform:`rotate(${Math.sin(f*.15+index)*12}deg)`}}/>
  <div style={{position:"absolute",right:"24%",top:"74%",width:"22%",height:"24%",borderRadius:22,background:"#252b48",border:"7px solid #11162b",transform:`rotate(${-Math.sin(f*.15+index)*12}deg)`}}/>
  <div style={{position:"absolute",left:"50%",top:"-8%",width:"48%",height:"20%",transform:`translateX(-50%) rotate(${f*1.1}deg) scale(${pulse})`}}>
   {data.element==="fire"&&<><div style={{position:"absolute",inset:"15% 20%",background:"linear-gradient(140deg,#fff7a6,#ff5b32 65%,transparent)",clipPath:"polygon(50% 0,90% 55%,70% 100%,30% 100%,10% 55%)",filter:"drop-shadow(0 0 25px #ff8a36)"}}/><div style={{position:"absolute",left:"38%",top:"38%",width:"24%",height:"24%",borderRadius:"50%",background:"#fff5b0",boxShadow:"0 0 30px #ffb347"}}/></>}
   {data.element==="ice"&&<><div style={{position:"absolute",inset:"5% 22%",background:"linear-gradient(135deg,#fff,#63eaff 55%,#1984bc)",clipPath:"polygon(50% 0,100% 30%,82% 100%,18% 100%,0 30%)",filter:"drop-shadow(0 0 24px #73eaff)"}}/><div style={{position:"absolute",left:"48%",top:"10%",width:5,height:"85%",background:"#fff",transform:"rotate(25deg)"}}/></>}
   {data.element==="shadow"&&<><div style={{position:"absolute",inset:"8% 15%",border:"12px solid #c9a7ff",borderRadius:"50%",transform:"rotate(-28deg)",boxShadow:"0 0 28px #a67aff"}}/><div style={{position:"absolute",left:"10%",top:"50%",width:"80%",height:10,background:"linear-gradient(90deg,transparent,#d8baff,transparent)",transform:"rotate(22deg)"}}/></>}
   {data.element==="lightning"&&<><div style={{position:"absolute",left:"32%",top:"0",width:"45%",height:"100%",background:"linear-gradient(90deg,#fff,#ffe15b)",clipPath:"polygon(55% 0,5% 58%,42% 58%,20% 100%,95% 38%,58% 38%)",filter:"drop-shadow(0 0 25px #ffe15b)"}}/></>}
  </div>
  <div style={{position:"absolute",left:"50%",top:"57%",transform:"translateX(-50%)",fontFamily:"Arial,sans-serif",fontWeight:900,fontSize:group?24:35,letterSpacing:group?2:5,color:"#fff",textShadow:"0 3px 12px #000",whiteSpace:"nowrap"}}>{data.name}</div>
 </div>;
};
const Particles:React.FC<{color:string;seed:number}> = ({color,seed})=>{
 const f=useCurrentFrame();
 return <>{Array.from({length:34},(_,i)=>{const x=(i*97+seed*137)%1080;const y=(i*173+seed*71)%1920;const drift=(f*(.4+(i%4)*.12)+i*31)%210;return <div key={i} style={{position:"absolute",left:x,top:(y-drift+1920)%1920,width:i%7===0?8:4,height:i%7===0?8:4,borderRadius:i%3===0?"2px":"50%",background:color,opacity:.18+Math.abs(Math.sin(f*.07+i))*.55,boxShadow:`0 0 16px ${color}`,transform:`rotate(${f+i*13}deg)`}}/>})}</>;
};
const SceneTitle:React.FC<{tag:string;fa:string;color:string;small?:boolean}> = ({tag,fa,color,small=false})=>{
 const f=useCurrentFrame(),op=interpolate(f,[0,12],[0,1],clamp);
 return <div style={{position:"absolute",top:175,left:55,right:55,textAlign:"center",opacity:op,fontFamily:"Arial,sans-serif"}}>
  <div style={{fontSize:small?27:34,fontWeight:900,letterSpacing:8,color,textShadow:`0 0 22px ${color}`}}>{tag}</div>
  <div style={{fontSize:small?52:68,fontWeight:900,color:"#fff",marginTop:18,textShadow:"0 6px 24px #000"}}>{fa}</div>
 </div>;
};
export const MeelliToonPromo:React.FC=()=>{
 const f=useCurrentFrame(),{fps}=useVideoConfig();
 const s=f<105?0:f<210?1:f<315?2:3;
 const active=heroes[s];
 const group=f>=315;
 const intro=interpolate(f,[0,18],[0,1],clamp);
 const end=interpolate(f,[425,449],[1,0],clamp);
 const title=group?"چهار نیرو، یک ماجراجویی":active.fa;
 const colors=group?"#ffe17b":active.color;
 return <AbsoluteFill style={{background:"radial-gradient(ellipse at 50% 44%,#27375b 0%,#11182f 48%,#070b18 100%)",overflow:"hidden",opacity:end}}>
  <div style={{position:"absolute",inset:0,background:"linear-gradient(145deg,#ffffff08,transparent 35%,#0005)"}}/>
  <div style={{position:"absolute",left:"-25%",right:"-25%",top:"62%",height:"65%",transform:"perspective(500px) rotateX(63deg)",background:"repeating-linear-gradient(90deg,transparent 0 89px,#ffffff12 91px 93px),repeating-linear-gradient(0deg,transparent 0 89px,#ffffff12 91px 93px)",borderTop:"2px solid #ffffff25"}}/>
  <Particles color={colors} seed={s}/>
  <div style={{position:"absolute",top:65,left:0,right:0,textAlign:"center",fontFamily:"Arial,sans-serif",fontWeight:900,fontSize:23,letterSpacing:9,color:"#cbd8f6",opacity:intro}}>MEELLITOON ORIGINAL</div>
  {!group&&<><SceneTitle tag={active.name} fa={active.fa} color={active.glow}/><Hero data={active} index={s}/><div style={{position:"absolute",bottom:260,left:0,right:0,textAlign:"center",fontFamily:"Arial,sans-serif",fontSize:22,letterSpacing:5,color:active.glow,opacity:.9}}>{active.prop}</div></>}
  {group&&<><SceneTitle tag="MEELLITOON • ELEMENTAL SQUAD" fa="چهار نیرو، یک ماجراجویی" color="#ffe17b" small/><div style={{position:"absolute",left:0,right:0,top:"49%",height:3,background:"linear-gradient(90deg,transparent,#fff8a8,transparent)",boxShadow:"0 0 45px #ffe17b"}}/>{heroes.map((h,i)=><div key={h.name} style={{position:"absolute",left:`${12+i*25.5}%`,top:"58%",width:"25%",height:"38%"}}><Hero data={h} index={i} group/></div>)}<div style={{position:"absolute",bottom:135,left:0,right:0,textAlign:"center",fontFamily:"Arial,sans-serif",fontSize:34,fontWeight:900,letterSpacing:6,color:"#fff",textShadow:"0 4px 20px #000"}}>WELCOME TO MEELLITOON</div></>}
  <div style={{position:"absolute",bottom:45,left:0,right:0,textAlign:"center",fontFamily:"Arial,sans-serif",fontSize:18,letterSpacing:6,color:"#aebcda"}}>A NEW ELEMENTAL ADVENTURE</div>
 </AbsoluteFill>;
};
