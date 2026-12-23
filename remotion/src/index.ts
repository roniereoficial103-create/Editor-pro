import React from 'react';
import {AbsoluteFill, Composition, registerRoot, useCurrentFrame, useVideoConfig, spring, interpolate, Easing} from 'remotion';

type Props={title:string; subtitle:string; accent:string; frames:number};
const Motion: React.FC<Props> = ({title,subtitle,accent}) => {
  const frame=useCurrentFrame();
  const {fps,durationInFrames}=useVideoConfig();
  const enter=spring({frame,fps,config:{damping:18,stiffness:95,mass:1}});
  const exit=interpolate(frame,[durationInFrames-12,durationInFrames-1],[1,0],{extrapolateLeft:'clamp',extrapolateRight:'clamp',easing:Easing.inOut(Easing.cubic)});
  const reveal=interpolate(frame,[5,22],[0,1],{extrapolateLeft:'clamp',extrapolateRight:'clamp'});
  return React.createElement(AbsoluteFill,{style:{backgroundColor:'transparent',justifyContent:'flex-end',padding:'0 150px 650px',fontFamily:'Arial, sans-serif'}},
    React.createElement('div',{style:{opacity:exit,transform:`translateY(${(1-enter)*90}px)`}},
      React.createElement('div',{style:{width:160*reveal,height:10,background:accent,marginBottom:35}}),
      React.createElement('div',{style:{fontSize:128,fontWeight:800,letterSpacing:-5,lineHeight:1.02,color:'white',textShadow:'0 4px 24px #0008',opacity:enter}},title),
      React.createElement('div',{style:{fontSize:64,fontWeight:500,color:'white',marginTop:30,opacity:reveal,textShadow:'0 3px 18px #0009'}},subtitle)));
};
const Root=()=>React.createElement(Composition,{id:'Motion',component:Motion,width:2160,height:3840,fps:30,durationInFrames:120,
  defaultProps:{title:'Título',subtitle:'Informação complementar',accent:'#D9F542',frames:120},
  calculateMetadata:({props})=>({durationInFrames:Math.max(30,Math.min(900,Math.round(props.frames)))})});
registerRoot(Root);
