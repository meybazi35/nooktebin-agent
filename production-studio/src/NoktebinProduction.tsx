import React, {useRef} from "react";
import {AbsoluteFill, Audio, interpolate, staticFile, useCurrentFrame, useVideoConfig} from "remotion";
import {Canvas, useFrame, useThree} from "@react-three/fiber";
import type {Mesh} from "three";

type SceneBeat = {start:number;end:number;heading:string;caption:string;direction?:{cameraMove?:string;depthTreatment?:string;actionEvent?:string}};
export type ProductionProps = {title:string;durationSeconds:number;scenes:SceneBeat[];narrationText:string};

const FloatingShape: React.FC<{position:[number,number,number];color:string;speed:number;scale:number}> = ({position,color,speed,scale}) => {
  const ref = useRef<Mesh>(null);
  useFrame(({clock}) => {
    if (ref.current) {
      ref.current.rotation.x = clock.getElapsedTime()*speed;
      ref.current.rotation.y = clock.getElapsedTime()*speed*.7;
      ref.current.position.y = position[1]+Math.sin(clock.getElapsedTime()*speed)*.18;
    }
  });
  return <mesh ref={ref} position={position} scale={scale}>
    <icosahedronGeometry args={[1,1]}/>
    <meshStandardMaterial color={color} metalness={.42} roughness={.32}/>
  </mesh>;
};

const SceneCamera: React.FC<{sceneIndex:number;progress:number}> = ({sceneIndex,progress}) => {
  const {camera} = useThree();
  useFrame(() => {
    const direction = sceneIndex % 4;
    const targetX = [0,-.34,.34,0][direction];
    const targetY = [0,.16,-.12,0][direction] + Math.sin(progress*Math.PI)*.12;
    const targetZ = 8 - (progress < .55 ? progress*.65 : (1-progress)*.65);
    camera.position.x += (targetX-camera.position.x)*.035;
    camera.position.y += (targetY-camera.position.y)*.035;
    camera.position.z += (targetZ-camera.position.z)*.035;
    camera.lookAt(0,0,0);
  });
  return null;
};

const MotionWorld: React.FC<{sceneIndex:number;progress:number}> = ({sceneIndex,progress}) => {
  const accent = ["#17c6d3","#f4b84b","#5977aa","#b17be8","#37c995"][sceneIndex % 5];
  return <>
    <ambientLight intensity={1.3}/>
    <directionalLight position={[4,6,8]} intensity={2}/>
    <mesh position={[0,0,-3]} scale={[18,24,1]}><planeGeometry/><meshBasicMaterial color="#101a31"/></mesh>
    <FloatingShape position={[-3,1,-1]} color={accent} speed={.5 + sceneIndex*.035} scale={1.15}/>
    <FloatingShape position={[3,-1,-.5]} color="#f4b84b" speed={.38 + sceneIndex*.025} scale={1.5}/>
    <FloatingShape position={[0,3,-2]} color="#5977aa" speed={.28} scale={.8}/>
    <mesh position={[0,-2.5,-.8]} rotation={[.35,progress*.7,0]}>
      <torusGeometry args={[1.15,.035,12,80]}/>
      <meshStandardMaterial color={accent} metalness={.55} roughness={.3}/>
    </mesh>
    <SceneCamera sceneIndex={sceneIndex} progress={progress}/>
  </>;
};

export const NoktebinProduction: React.FC<ProductionProps> = (props) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const seconds = frame/fps;
  const sceneIndex = Math.max(0, props.scenes.findIndex(s => seconds>=s.start && seconds<s.end));
  const active = props.scenes[sceneIndex] ?? props.scenes[props.scenes.length-1];
  const durationFrames = Math.max(1,Math.round(((active?.end ?? props.durationSeconds)-(active?.start ?? 0))*fps));
  const localFrame = Math.max(0, Math.round((seconds-(active?.start ?? 0))*fps));
  const sceneProgress = Math.min(1, localFrame/durationFrames);
  const fadeInEnd = Math.min(8, Math.max(1, Math.floor(durationFrames/4)));
  const fadeOutStart = Math.max(fadeInEnd+1, durationFrames-fadeInEnd);
  const opacity = interpolate(localFrame,[0,fadeInEnd,fadeOutStart,durationFrames],[0,1,1,0],{extrapolateLeft:"clamp",extrapolateRight:"clamp"});
  return <AbsoluteFill style={{backgroundColor:"#101a31"}}>
    <Canvas dpr={1} camera={{position:[0,0,8],fov:42}} gl={{antialias:true,alpha:false}}>
      <MotionWorld sceneIndex={sceneIndex} progress={sceneProgress}/>
    </Canvas>
    <AbsoluteFill style={{padding:"12% 8%",justifyContent:"space-between",pointerEvents:"none"}}>
      <div style={{display:"flex",justifyContent:"space-between",alignItems:"center"}}>
        <div style={{color:"#f5f7fb",fontSize:30,fontWeight:900,letterSpacing:2}}>NOKTEBIN</div>
        <div style={{color:"#17c6d3",fontSize:20}}>فناوری • تحلیل • آگاهی</div>
      </div>
      <div style={{opacity,transform:`translateY(${(1-opacity)*24}px)`,textAlign:"center",padding:"36px 22px",background:"rgba(8,15,30,.76)",border:"1px solid rgba(23,198,211,.45)",borderRadius:28}}>
        <div style={{color:"#f4b84b",fontSize:28,fontWeight:800,marginBottom:24}}>{active?.heading ?? props.title}</div>
        <div style={{color:"#fff",fontSize:43,fontWeight:800,lineHeight:1.55}}>{active?.caption ?? props.title}</div>
      </div>
      <div>
        <div style={{height:7,background:"rgba(255,255,255,.15)",borderRadius:9,overflow:"hidden"}}>
          <div style={{height:"100%",width:`${Math.min(100,seconds/props.durationSeconds*100)}%`,background:"#17c6d3"}}/>
        </div>
        <div style={{display:"flex",justifyContent:"space-between",marginTop:16,color:"#b9c9e6",fontSize:19}}>
          <span>{props.title}</span><span>{seconds.toFixed(1)} / {props.durationSeconds}s</span>
        </div>
      </div>
    </AbsoluteFill>
    <Audio src={staticFile("audio/farid-narration.mp3")} volume={1}/>
    <Audio src={staticFile("audio/scene-sfx.wav")} volume={0.55}/>
    <Audio src={staticFile("audio/background-music.wav")} volume={0.18}/>
  </AbsoluteFill>;
};
