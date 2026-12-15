import React from 'react';
import {AbsoluteFill,Composition,registerRoot,useCurrentFrame,useVideoConfig,Easing,interpolate,spring} from 'remotion';
import land from './land.json';
const theme={sea:'#123f5d',deep:'#071d35',land:'#f29a71',paper:'#ffeac1',lead:'#ffce46',ink:'#11213a',line:'#9edbd7',red:'#ee552a',ease:Easing.bezier(.35,.04,.57,1),snap:{damping:15,stiffness:155,mass:.7}};
const route=[[105,628],[116,643],[132,669],[157,702],[186,738],[214,773],[267,827],[313,886],[350,946],[398,1035],[457,1111],[527,1186],[605,1228],[663,1222],[726,1186],[798,1113],[880,1040],[944,973],[976,950],[995,925],[1007,876],[1000,815],[999,781]];
const l=[0];for(let i=1;i<route.length;i++)l.push(l[i-1]+Math.hypot(route[i][0]-route[i-1][0],route[i][1]-route[i-1][1]));
const Map=()=>{const f=useCurrentFrame(),{fps,durationInFrames:d}=useVideoConfig();
const mix=(a,b,v,w)=>interpolate(f,[a,b],[v,w],{easing:theme.ease,extrapolateLeft:'clamp',extrapolateRight:'clamp'});
const r=mix(0,d-9,0,l.at(-1));let n=Math.max(1,l.findIndex(x=>x>=r)); const u=(r-l[n-1])/(l[n]-l[n-1]); const pt=route[n].map((x,k)=>route[n-1][k]+(x-route[n-1][k])*u);
const pop=(a)=>spring({frame:f-a,fps,config:theme.snap});
return <AbsoluteFill style={{background:theme.sea}}><svg viewBox="0 0 1080 1920"><defs>
<radialGradient id="v"><stop stopColor={theme.sea}/><stop offset="100%" stopColor={theme.deep}/></radialGradient>
<pattern id="g" width="84" height="112" patternUnits="userSpaceOnUse"><path d="M84 0H0V112" fill="none" strokeWidth="2.6" stroke={theme.line} opacity=".24"/></pattern>
<filter id="t"><feTurbulence type="fractalNoise" baseFrequency=".38" numOctaves="3" stitchTiles="stitch"/></filter></defs>
<rect width="1080" height="1920" fill="url(#v)"/><g transform={`translate(540 960) scale(${mix(0,d,1.02,.998)}) translate(-540 -960)`}>
<g transform="translate(0 12)" fill={theme.line} stroke={theme.ink} strokeWidth="6"><path d={land.filter(p=>parseFloat(p.split(" ")[1])<1360).join(' ')}/></g><path d={land.filter(p=>parseFloat(p.split(" ")[1])<1360).join(' ')} stroke={theme.ink} strokeWidth="3.5" fill={theme.land}/>
<rect width="1080" height="1920" fill="url(#g)"/>
<g transform="translate(540 435)" fill={theme.paper} fontFamily="Georgia,serif" textAnchor="middle" stroke={theme.ink} strokeWidth="13" paintOrder="stroke" fontWeight="900" fontSize="130"><text>1833</text></g>
<polyline points={route.map(p=>p.join(',')).join(' ')} fill="none" stroke={theme.ink} strokeWidth={15} strokeLinecap="round" strokeDasharray={`${r} 10000`}/>
<polyline points={route.map(p=>p.join(',')).join(' ')} fill="none" stroke={theme.lead} strokeWidth={8} strokeLinecap="round" strokeDasharray={`${r} 10000`}/>
{[[105,628,'BOSTON',171,0],[998,781,'CALCUTTA',-153,27]].map(([x,y,txt,dx,delay],i)=><g key={i} transform={`translate(${x} ${y}) scale(${pop(delay-3)})`}><circle r="15" fill={theme.red} stroke={theme.paper} strokeWidth={7}/><text x={dx} y={-35} textAnchor="middle" fontFamily="DejaVu Sans" fontWeight="900" fill={theme.paper} stroke={theme.ink} strokeWidth="11" fontSize="43" paintOrder="stroke">{txt}</text></g>)}
<g transform={`translate(${pt[0]} ${pt[1]}) rotate(${8*Math.sin(f*.45)}) scale(${1-mix(d-10,d-3,0,1)})`} stroke={theme.ink} strokeLinejoin="round" strokeWidth="6"><path d="M-56 -27 L53 -27 30 0H-32Z" fill={theme.red}/><path d="M0 -27V-126M9 -118Q46 -98 45 -38H9ZM-8 -101Q-31 -84 -48 -38H-8Z" fill={theme.paper}/></g></g>
<rect width={1080} height={1920} filter="url(#t)" opacity=".26" style={{mixBlendMode:'screen'}}/></svg></AbsoluteFill>};
registerRoot(()=> <Composition id="Passage" component={Map} width={1080} height={1920} durationInFrames={64} fps={24}/>);
