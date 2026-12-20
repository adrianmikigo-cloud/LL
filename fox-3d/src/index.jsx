import React, {useMemo} from 'react';
import {Composition, registerRoot, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import {useLoader} from '@react-three/fiber';
import * as THREE from 'three';
const images=Array.from({length:20},(_,i)=>staticFile(`fox/${String(i+1).padStart(2,'0')}.jpg`));
function Stage() {
  const frame=useCurrentFrame(); const {durationInFrames}=useVideoConfig();
  const textures=useLoader(THREE.TextureLoader,images);
  const cursor=(frame/(durationInFrames-1))*19;
  const idx=Math.min(18,Math.floor(cursor)); let u=cursor-idx; u=u*u*(3-2*u);
  for (const texture of textures) {texture.colorSpace=THREE.SRGBColorSpace;}
  const dots=useMemo(()=>Array.from({length:30},(_,i)=>({x:Math.sin(i*12.54)*1.12,y:Math.sin(i*5.83)*1.95,z:.18+(i%4)*.05,r:.008+(i%3)*.004,phase:i*2.2})),[]);
  const drift=Math.sin(frame/105)*.035; const push=1+frame/durationInFrames*.035;
  return <>
    <color attach="background" args={['#171429']}/><ambientLight intensity={1.5}/>
    <group position={[drift,Math.sin(frame/130)*.025,0]} scale={push}>
      <mesh position={[0,0,0]}><planeGeometry args={[2.75,4.89]}/><meshBasicMaterial map={textures[idx]} toneMapped={false}/></mesh>
      <mesh position={[0,0,.001]}><planeGeometry args={[2.75,4.89]}/><meshBasicMaterial map={textures[idx+1]} transparent opacity={u} toneMapped={false} depthWrite={false}/></mesh>
      {dots.map((d,i)=><mesh key={i} position={[d.x+Math.sin(frame/40+d.phase)*.03,d.y+Math.sin(frame/35+d.phase)*.04,d.z]}><sphereGeometry args={[d.r,8,6]}/><meshBasicMaterial color="#ffe5a0" transparent opacity={.25+.45*(.5+.5*Math.sin(frame/15+d.phase))} toneMapped={false}/></mesh>)}
    </group>
  </>;
}
function FoxShort(){const {width,height}=useVideoConfig();return <ThreeCanvas width={width} height={height} camera={{position:[0,0,6],fov:40,near:.1,far:100}}><Stage/></ThreeCanvas>}
function Root(){return <Composition id="FoxShort" component={FoxShort} durationInFrames={360} fps={24} width={720} height={1280}/>}
registerRoot(Root);
