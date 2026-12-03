import React, { useRef } from "react";
import { AbsoluteFill, Audio, interpolate, staticFile, useCurrentFrame } from "remotion";
import { Canvas, useFrame } from "@react-three/fiber";
import * as THREE from "three";

const clamp = { extrapolateLeft: "clamp" as const, extrapolateRight: "clamp" as const };
function Character({x=0,z=0,color="#16b8ca",hair="#252525",name="Kai",reach=false,react=false}:{x?:number;z?:number;color?:string;hair?:string;name?:string;reach?:boolean;react?:boolean}) {
 const root=useRef<THREE.Group>(null), frame=useCurrentFrame();
 useFrame(()=>{
  if(!root.current)return;
  const t=frame/30;
  root.current.position.y=0.04*Math.sin(t*5+(x*2));
  root.current.rotation.y=react?0.12*Math.sin(t*8):0;
 });
 return <group ref={root} position={[x,0,z]}>
  <mesh position={[0,1.65,0]} castShadow><boxGeometry args={[0.72,0.72,0.62]}/><meshStandardMaterial color="#e6b98e"/></mesh>
  <mesh position={[0,2.03,-0.015]} castShadow><boxGeometry args={[0.78,0.24,0.68]}/><meshStandardMaterial color={hair}/></mesh>
  <mesh position={[-0.16,1.69,0.315]}><sphereGeometry args={[0.045,12,12]}/><meshBasicMaterial color="#171717"/></mesh>
  <mesh position={[0.16,1.69,0.315]}><sphereGeometry args={[0.045,12,12]}/><meshBasicMaterial color="#171717"/></mesh>
  <mesh position={[0,1.49,0.323]}><boxGeometry args={[0.13,0.025,0.025]}/><meshBasicMaterial color="#7b2929"/></mesh>
  <mesh position={[0,0.98,0]} castShadow><boxGeometry args={[0.82,0.72,0.48]}/><meshStandardMaterial color={color}/></mesh>
  <mesh position={[-0.48,1.03,0]} rotation={[0,0,reach?-.95:.08]} castShadow><boxGeometry args={[0.22,0.72,0.24]}/><meshStandardMaterial color={color}/></mesh>
  <mesh position={[0.48,1.03,0]} rotation={[0,0,reach?.95:-.08]} castShadow><boxGeometry args={[0.22,0.72,0.24]}/><meshStandardMaterial color={color}/></mesh>
  <mesh position={[-0.22,0.34,0]} castShadow><boxGeometry args={[0.28,0.58,0.3]}/><meshStandardMaterial color="#27344b"/></mesh>
  <mesh position={[0.22,0.34,0]} castShadow><boxGeometry args={[0.28,0.58,0.3]}/><meshStandardMaterial color="#27344b"/></mesh>
 </group>;
}
function GoldenKey({floating=false}:{floating?:boolean}) {
 const ref=useRef<THREE.Group>(null),frame=useCurrentFrame();
 useFrame(()=>{
  if(!ref.current)return;
  const t=frame/30;
  ref.current.position.y=(floating?2.25:1.25)+(floating?0.18*Math.sin(t*5):0);
  ref.current.rotation.z=floating?0.25*Math.sin(t*2):0.2;
  ref.current.rotation.y=0.25*Math.sin(t*1.6);
 });
 const mat=<meshStandardMaterial color="#ffc928" metalness={0.85} roughness={0.2} emissive="#d88b00" emissiveIntensity={0.55}/>;
 return <group ref={ref} position={[0,1.25,0]} rotation={[0,0,.2]}>
  <mesh position={[-.27,0,0]}>{<torusGeometry args={[.22,.075,12,28]}/ >}{mat}</mesh>
  <mesh position={[.2,0,0]}><boxGeometry args={[.68,.12,.12]}/>{mat}</mesh>
  <mesh position={[.48,-.09,0]}><boxGeometry args={[.12,.2,.12]}/>{mat}</mesh>
  <mesh position={[.28,-.09,0]}><boxGeometry args={[.12,.2,.12]}/>{mat}</mesh>
 </group>;
}
function Desk({x=0,z=0}:{x?:number;z?:number}) {
 return <group position={[x,0,z]}>
  <mesh position={[0,1.05,0]} castShadow><boxGeometry args={[2.2,.16,1.1]}/><meshStandardMaterial color="#9b6338"/></mesh>
  {[-.9,.9].map(a=>[-.4,.4].map(b=><mesh key={a+":"+b} position={[a,.5,b]}><boxGeometry args={[.12,1,.12]}/><meshStandardMaterial color="#654126"/></mesh>))}
 </group>;
}
function Room({frame}:{frame:number}) {
 const camera=useRef<THREE.PerspectiveCamera>(null);
 useFrame(()=>{
  if(!camera.current)return;
  const t=frame/30;
  let pos:THREE.Vector3,look:THREE.Vector3;
  if(t<2.2){pos=new THREE.Vector3(3.8,3.1,7.8);look=new THREE.Vector3(-.4,1.05,0);}
  else if(t<4.2){pos=new THREE.Vector3(1.6,2.35,5.1);look=new THREE.Vector3(-.35,1.45,.2);}
  else if(t<7){pos=new THREE.Vector3(4.1,2.5,6.2);look=new THREE.Vector3(0,1.3,0);}
  else {pos=new THREE.Vector3(0.4,2.9,7.3);look=new THREE.Vector3(0,1.45,0);}
  const k=interpolate(frame,[0,300],[0,1],clamp);
  camera.current.position.lerp(pos,Math.min(1,.18+k*.04));
  camera.current.lookAt(look);
 });
 return <perspectiveCamera ref={camera} makeDefault position={[3.8,3.1,7.8]} fov={37}/>;
}
function World({frame}:{frame:number}) {
 const floating=frame>=210;
 return <>
  <Room frame={frame}/>
  <color attach="background" args={["#9cc8e8"]}/>
  <ambientLight intensity={1.05}/>
  <directionalLight position={[ -3,7,5]} intensity={2.2} castShadow shadow-mapSize-width={2048} shadow-mapSize-height={2048}/>
  <mesh rotation={[-Math.PI/2,0,0]} position={[0,-.03,0]} receiveShadow><planeGeometry args={[22,22]}/><meshStandardMaterial color="#d6d9df"/></mesh>
  <mesh position={[0,2.4,-4.2]}><boxGeometry args={[12,4.8,.18]}/><meshStandardMaterial color="#e9edf3"/></mesh>
  <mesh position={[0,2.1,-4.05]}><boxGeometry args={[3.2,1.35,.08]}/><meshStandardMaterial color="#277c91"/></mesh>
  <Desk x={-.5} z={-.3}/><Desk x={-3.1} z={-1.5}/><Desk x={3.0} z={-1.6}/>
  <Character x={-1.15} z={1.15} color="#12b8c9" hair="#20242e" name="Kai" react={frame>210}/>
  <Character x={1.1} z={1.0} color="#d83e4b" hair="#211d1c" name="Steve" reach={frame>126&&frame<210} react={frame>210}/>
  <Character x={2.5} z={-1.0} color="#ad69d8" hair="#34252d" name="Mia" react={frame>126}/>
  <group position={[-1.05,0,1.35]}>
   <GoldenKey floating={floating}/>
  </group>
  {frame>=126&&frame<210?<pointLight position={[-1.1,2,1.4]} color="#ffcf39" intensity={18} distance={5}/>:null}
  {floating?<pointLight position={[0,2.5,1]} color="#ffc928" intensity={24} distance={7}/>:null}
 </>;
}
export const GoldenKey:React.FC=()=>{
 const frame=useCurrentFrame();
 const shot=frame<66?0:frame<126?1:frame<210?2:3;
 const captions=["KAI FOUND A STRANGE KEY","IT STARTED GLOWING!","STEVE TRIED TO GRAB IT…","THEN IT FLOATED BY ITSELF!"];
 const caption= captions[shot];
 return <AbsoluteFill style={{backgroundColor:"#101a2b"}}>
  <Canvas shadows gl={{antialias:true}} dpr={1} camera={{position:[3.8,3.1,7.8],fov:37}}>
   <World frame={frame}/>
  </Canvas>
  <AbsoluteFill style={{justifyContent:"flex-end",alignItems:"center",paddingBottom:220,pointerEvents:"none"}}>
   <div style={{fontFamily:"Arial Black, Arial",fontWeight:900,fontSize:58,lineHeight:1.12,textAlign:"center",color:"white",textShadow:"0 5px 0 #101a2b, 3px 7px 12px #000",padding:"22px 34px",background:"rgba(8,18,35,.72)",border:"3px solid #ffc928",borderRadius:24,maxWidth:930}}>{caption}</div>
   <div style={{fontFamily:"Arial",fontWeight:800,fontSize:30,color:"#ffc928",marginTop:20,letterSpacing:5}}>BLOXORA</div>
  </AbsoluteFill>
  <Audio src={staticFile("narration.wav")} volume={1}/>
 </AbsoluteFill>;
};