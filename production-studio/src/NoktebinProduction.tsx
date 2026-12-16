import React from "react";
import {AbsoluteFill,Audio,interpolate,staticFile,useCurrentFrame,useVideoConfig} from "remotion";
import "@fontsource/vazirmatn/400.css";
import "@fontsource/vazirmatn/700.css";
import "@fontsource/vazirmatn/900.css";
import "@fontsource/anton/400.css";
import "@fontsource/inter/700.css";
type Shot={shot_id:string;start:number;end:number;shot_size?:string;camera_angle?:string;camera_move?:string;visual_focus?:string};
type SceneBeat={start:number;end:number;heading:string;caption:string;purpose?:string;shots?:Shot[];direction?:{cameraMove?:string;depthTreatment?:string;actionEvent?:string}};
export type ProductionProps={title:string;durationSeconds:number;scenes:SceneBeat[];narrationText:string;hookText?:string};
const clamp=(n:number)=>Math.max(0,Math.min(1,n));
const SceneGraphic:React.FC<{scene:SceneBeat;index:number;progress:number;frame:number}>=({scene,index,progress,frame})=>{
 const label=(scene.heading+" "+(scene.purpose??"")).toLowerCase(),hook=index===0||/هوک|سؤال|ادعا/.test(label),evidence=/شواهد|داده|نمودار|منبع|سند|بررسی|راستی/.test(label),end=/نتیجه|جمع.?بندی|پایان|حکم/.test(label);
 const accent=hook?"#ffb547":evidence?"#39d8c5":end?"#91e0a1":"#82aaff";
 const y=interpolate(progress,[0,.2],[55,0],{extrapolateRight:"clamp"}),scale=interpolate(progress,[0,.3],[.88,1],{extrapolateRight:"clamp"});
 return <div style={{position:"absolute",inset:"20% 7% 22%",display:"flex",alignItems:"center",justifyContent:"center",perspective:1200}}>
 {hook?<div style={{width:"100%",transform:`translateY(${y}px) scale(${scale})`,background:"linear-gradient(145deg,#172b4c,#0c1428)",border:"2px solid "+accent,borderRadius:34,padding:"54px 38px",boxShadow:"0 30px 90px #0009"}}>
 <div style={{display:"inline-block",background:accent,color:"#10182a",fontWeight:900,fontSize:27,padding:"10px 22px",borderRadius:9,marginBottom:35}}>ادعا یا واقعیت؟</div><div style={{fontSize:66,lineHeight:1.45,fontWeight:900,color:"white",textAlign:"right"}}>{scene.caption}</div><div style={{height:9,width:`${Math.max(12,progress*100)}%`,background:accent,borderRadius:20,marginTop:42}}/></div>
 :evidence?<div style={{width:"100%",transform:`translateY(${y}px) scale(${scale}) rotateY(${interpolate(progress,[0,1],[-10,0])}deg)`,display:"grid",gap:22}}>
 <div style={{background:"#f5f2e9",color:"#152039",borderRadius:20,padding:"28px 32px",boxShadow:"0 24px 70px #0008",transform:"rotate(-1deg)"}}><div style={{fontSize:24,fontWeight:900,color:"#51627c",borderBottom:"2px solid #d5d9df",paddingBottom:15}}>برگه بررسی • منبع و شواهد</div><div style={{fontSize:39,fontWeight:900,lineHeight:1.5,marginTop:24}}>{scene.caption}</div><div style={{height:13,background:"#dce2e9",borderRadius:20,marginTop:24,overflow:"hidden"}}><div style={{height:"100%",width:`${progress*100}%`,background:accent}}/></div></div>
 <div style={{display:"flex",gap:15,justifyContent:"flex-end"}}>{["ادعا","منبع","شاهد"].map((x,i)=><div key={x} style={{background:i===2?accent:"#263b5d",color:"white",fontSize:27,fontWeight:900,padding:"17px 26px",borderRadius:14,transform:`translateY(${(1-clamp(progress*2-i*.28))*25}px)`}}>{x}</div>)}</div></div>
 :end?<div style={{width:"100%",transform:`translateY(${y}px) scale(${scale})`,textAlign:"center"}}><div style={{width:150,height:150,borderRadius:100,border:"9px solid "+accent,display:"inline-flex",alignItems:"center",justifyContent:"center",fontSize:88,color:accent,fontWeight:900,marginBottom:30}}>✓</div><div style={{fontSize:59,fontWeight:900,lineHeight:1.5,color:"white"}}>{scene.caption}</div></div>
 :<div style={{width:"100%",transform:`translateY(${y}px) scale(${scale}) rotateY(${interpolate(progress,[0,1],[12,0])}deg)`,background:"linear-gradient(135deg,#20375d,#111d35)",borderLeft:"12px solid "+accent,borderRadius:24,padding:"45px 38px",boxShadow:"0 28px 75px #0008"}}><div style={{fontSize:27,color:accent,fontWeight:900,marginBottom:22}}>{scene.heading}</div><div style={{fontSize:53,color:"white",fontWeight:900,lineHeight:1.55}}>{scene.caption}</div><div style={{display:"flex",gap:12,marginTop:35}}>{[0,1,2].map(n=><div key={n} style={{height:7,flex:1,borderRadius:8,background:progress>(n+1)/3?accent:"#52627a"}}/>)}</div></div>}
 </div>
};
export const NoktebinProduction:React.FC<ProductionProps>=(props)=>{
 const frame=useCurrentFrame(),{fps}=useVideoConfig(),seconds=frame/fps;
 const idx=Math.max(0,props.scenes.findIndex(s=>seconds>=s.start&&seconds<s.end)),active=props.scenes[idx]??props.scenes[props.scenes.length-1];
 const span=Math.max(.1,(active?.end??props.durationSeconds)-(active?.start??0)),progress=clamp((seconds-(active?.start??0))/span);
 const shot=active?.shots?.find(s=>seconds>=s.start&&seconds<s.end)??active?.shots?.[0],move=shot?.camera_move??"push",angle=shot?.camera_angle??"eye_level";
 const zoom=move.includes("quick")?1.12:move.includes("push")?1.055:move.includes("pull")?.96:1,tilt=angle.includes("top")?5:angle.includes("low")?-4:angle.includes("three")?2:0;
 const transform=`scale(${interpolate(progress,[0,1],[1,zoom])}) rotateX(${tilt}deg) translateX(${move.includes("lateral")?interpolate(progress,[0,1],[22,-22]):0}px)`;
 const fade=interpolate(frame,[0,10,props.durationSeconds*fps-18,props.durationSeconds*fps],[0,1,1,0],{extrapolateLeft:"clamp",extrapolateRight:"clamp"}),ending=seconds>=props.durationSeconds-1.7;
 return <AbsoluteFill style={{background:"radial-gradient(ellipse at 50% 40%,#203657 0%,#101a31 55%,#080e1b 100%)",fontFamily:"Vazirmatn,sans-serif",overflow:"hidden"}}>
 <AbsoluteFill style={{opacity:fade,transform,transformOrigin:"50% 45%"}}>
 <div style={{position:"absolute",top:"8%",left:"8%",right:"8%",display:"flex",justifyContent:"space-between",alignItems:"center"}}><div style={{fontFamily:"Anton,Inter,sans-serif",fontSize:42,letterSpacing:3,color:"white"}}>NOKTEBIN</div><div style={{fontSize:22,fontWeight:700,color:"#b9c9e6"}}>فناوری • تحلیل • آگاهی</div></div>
 {active&&<SceneGraphic scene={active} index={idx} progress={progress} frame={frame}/>}
 <div style={{position:"absolute",bottom:"11%",left:"8%",right:"8%"}}><div style={{height:7,background:"#ffffff22",borderRadius:8,overflow:"hidden"}}><div style={{height:"100%",width:`${seconds/props.durationSeconds*100}%`,background:"#39d8c5"}}/></div><div style={{display:"flex",justifyContent:"space-between",marginTop:13,color:"#b9c9e6",fontSize:18}}><span>{props.title}</span><span>{seconds.toFixed(1)}s</span></div></div></AbsoluteFill>
 {ending&&<AbsoluteFill style={{background:"rgba(7,13,25,.94)",alignItems:"center",justifyContent:"center",opacity:interpolate(seconds,[props.durationSeconds-1.7,props.durationSeconds-1.2],[0,1],{extrapolateLeft:"clamp",extrapolateRight:"clamp"})}}><div style={{fontFamily:"Anton,Inter,sans-serif",fontSize:66,color:"#39d8c5",letterSpacing:4}}>NOKTEBIN</div><div style={{fontSize:43,fontWeight:900,color:"white",marginTop:22}}>قبل از باور، بررسی کن.</div><div style={{fontSize:25,color:"#b9c9e6",marginTop:16}}>نکته‌بین | فناوری، تحلیل، آگاهی</div></AbsoluteFill>}
 <Audio src={staticFile("audio/farid-narration.mp3")} volume={1}/><Audio src={staticFile("audio/scene-sfx.wav")} volume={0.38}/><Audio src={staticFile("audio/background-music.wav")} volume={0.12}/>
 </AbsoluteFill>
};
