import React from "react";
import {AbsoluteFill, Img, interpolate, staticFile, useCurrentFrame} from "remotion";

type NinjaId = "flame" | "lightning" | "earth" | "shadow";
type NinjaSpec = {id:NinjaId;name:string;file:string;glow:string;order:number[]};

const ninjas:NinjaSpec[] = [
 {id:"flame",name:"FLAME DRAGON",file:"1797650671521.png",glow:"#ff8a42",order:[0,2,3,4,6,8,9,12]},
 {id:"lightning",name:"LIGHTNING STORM",file:"1797650674522.png",glow:"#55dfff",order:[0,2,3,4,5,7,8,12]},
 {id:"earth",name:"EARTH JADE",file:"1797650677969.png",glow:"#72d69a",order:[0,2,3,4,5,6,7,12]},
 {id:"shadow",name:"SHADOW WIND",file:"1797650680413.png",glow:"#b59aff",order:[0,2,3,4,5,6,7,12]}
];
const raw=(file:string)=>staticFile(`ninjas/${file}`);

const SpriteNinja:React.FC<{spec:NinjaSpec;x:number;y:number;size:number;delay?:number;hero?:boolean}> = ({spec,x,y,size,delay=0,hero=false})=>{
 const f=useCurrentFrame();
 const local=Math.max(0,f-delay);
 const poseStep=18;
 const posePhase=local%poseStep;
 const stepIndex=Math.floor(local/poseStep)%spec.order.length;
 const index=spec.order[stepIndex];
 const nextIndex=spec.order[(stepIndex+1)%spec.order.length];
 const transition=interpolate(posePhase,[poseStep-6,poseStep-1],[0,1],{extrapolateLeft:"clamp",extrapolateRight:"clamp"});
 const bob=Math.sin(local*.12)*(hero?9:4);
 const tilt=Math.sin(local*.075)*(hero?2.2:1);
 const pulse=1+Math.sin(local*.09)*.012;
 const frame=String(index).padStart(2,"0");
 return <div style={{position:"absolute",left:x,top:y-bob,width:size,height:size,transform:`translate(-50%,-50%) rotate(${tilt}deg) scale(${pulse})`,filter:`drop-shadow(0 12px 18px #0009) drop-shadow(0 0 16px ${spec.glow}55)`}}>
   <Img src={staticFile(`ninjas/sprites/${spec.file.replace(".png","")}/frame-${frame}.png`)} style={{position:"absolute",inset:0,width:"100%",height:"100%",objectFit:"contain",opacity:1-transition}}/>
   <Img src={staticFile(`ninjas/sprites/${spec.file.replace(".png","")}/frame-${String(nextIndex).padStart(2,"0")}.png`)} style={{position:"absolute",inset:0,width:"100%",height:"100%",objectFit:"contain",opacity:transition}}/>
 </div>;
};

const Title:React.FC<{tag:string;title:string;sub:string}> = ({tag,title,sub})=>{
 const f=useCurrentFrame();
 const opacity=interpolate(f%150,[0,12,138,150],[0,1,1,0],{extrapolateLeft:"clamp",extrapolateRight:"clamp"});
 return <div style={{position:"absolute",top:105,left:40,right:40,textAlign:"center",fontFamily:"Arial,sans-serif",color:"#fff",opacity,textShadow:"0 4px 18px #000"}}>
  <div style={{fontSize:25,letterSpacing:6,color:"#9feaff",fontWeight:800}}>{tag}</div>
  <div style={{fontSize:58,fontWeight:900,marginTop:16}}>{title}</div>
  <div style={{fontSize:24,color:"#dce9ff",marginTop:12}}>{sub}</div>
 </div>;
};

const Backdrop:React.FC<{accent:string;children?:React.ReactNode}> = ({accent,children})=>{
 const f=useCurrentFrame();
 return <AbsoluteFill style={{background:"radial-gradient(ellipse at 50% 42%, #30496c 0%, #14213c 48%, #080e1d 100%)",overflow:"hidden"}}>
  <div style={{position:"absolute",inset:"60% -20% -30%",transform:"rotateX(66deg)",background:"repeating-linear-gradient(90deg,transparent 0 95px,#ffffff12 97px 100px),repeating-linear-gradient(0deg,transparent 0 95px,#ffffff12 97px 100px)"}}/>
  {Array.from({length:24},(_,i)=><div key={i} style={{position:"absolute",left:(i*173)%1080,top:100+((i*97)%1500),width:4,height:4,borderRadius:"50%",background:accent,opacity:.35+Math.abs(Math.sin(f*.05+i))*.5,boxShadow:`0 0 15px ${accent}`}}/>)}
  {children}
 </AbsoluteFill>;
};

const Ring:React.FC<{color:string}> = ({color})=>{
 const f=useCurrentFrame(),scale=interpolate(f%60,[0,60],[.65,1.8]);
 const opacity=interpolate(f%60,[0,12,60],[0,.8,0]);
 return <div style={{position:"absolute",left:"50%",top:"57%",width:340,height:340,borderRadius:"50%",border:`9px solid ${color}`,transform:`translate(-50%,-50%) scale(${scale})`,opacity,boxShadow:`0 0 45px ${color}`}}/>;
};

export const NinjaStickerTest:React.FC=()=>{
 const f=useCurrentFrame();
 const section=Math.min(5,Math.floor(f/150));
 const active=section===1?ninjas[0]:section===2?ninjas[1]:section===3?ninjas[2]:section===4?ninjas[3]:null;
 const accent=active?.glow??"#9be8ff";
 return <Backdrop accent={accent}>
  <AbsoluteFill style={{background:"linear-gradient(180deg,#07101c22,transparent 55%,#05091488)"}}/>
  {section===0&&<>
   <Title tag="FOUR CHIBI NINJAS" title="THE TEAM ARRIVES" sub="Four original characters • 16 illustrated poses each"/>
   {ninjas.map((n,i)=><SpriteNinja key={n.id} spec={n} x={150+i*260} y={1170+(i%2)*35} size={245} delay={i*8}/>)}
  </>}
  {section===1&&<><Ring color={ninjas[0].glow}/><Title tag="01 / FLAME DRAGON" title="FLAME AWAKENS" sub="A lively entrance and a confident hero pose"/><SpriteNinja spec={ninjas[0]} x={540} y={1080} size={520} hero/></>}
  {section===2&&<><Ring color={ninjas[1].glow}/><Title tag="02 / LIGHTNING STORM" title="A SPARK OF ENERGY" sub="Quick pose changes, turns and a bright electric aura"/><SpriteNinja spec={ninjas[1]} x={540} y={1080} size={520} hero/></>}
  {section===3&&<><Ring color={ninjas[2].glow}/><Title tag="03 / EARTH JADE" title="SOLID AS JADE" sub="Grounded movement and a strong finishing stance"/><SpriteNinja spec={ninjas[2]} x={540} y={1080} size={520} hero/></>}
  {section===4&&<><Ring color={ninjas[3].glow}/><Title tag="04 / SHADOW WIND" title="THE WIND MOVES" sub="A smooth entrance, turns and a flowing final pose"/><SpriteNinja spec={ninjas[3]} x={540} y={1080} size={520} hero/></>}
  {section===5&&<>
   <Ring color="#fff0a0"/><Title tag="ONE TEAM" title="FOUR NINJAS • ONE SQUAD" sub="Original reference sheets preserved"/>
   {ninjas.map((n,i)=><SpriteNinja key={n.id} spec={n} x={150+i*260} y={1150+(i%2)*25} size={245} delay={i*7}/>)}
  </>}
  <div style={{position:"absolute",bottom:45,left:0,right:0,textAlign:"center",fontFamily:"Arial,sans-serif",fontSize:18,letterSpacing:4,color:"#c4d5ef"}}>REFERENCE-BASED 2D SPRITES  ×  2.5D MOTION</div>
 </Backdrop>;
};
