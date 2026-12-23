"use strict";
// ---------------------------------------------------------------- sound: recorded effects, voice and crowd; made in code only where a recording is missing
const SFX={swl:4,swh:3,clk:3,par:2,hit:3,rip:1,fal:2,stp:4,rol:2,wrn:1,hur:3,exh:3,vic:1,def:1};
const SND={ctx:null,on:true,last:{},dI:0,
 init(){if(this.ctx)return;const c=this.ctx=new(window.AudioContext||window.webkitAudioContext)();this.out=c.createGain();this.out.gain.value=.7;const cp=c.createDynamicsCompressor();this.out.connect(cp);cp.connect(c.destination);this.cp=cp;const v=this.vo=c.createGain(),e=c.createDelay(1),ef=c.createBiquadFilter(),eg=c.createGain(),fb=c.createGain();v.gain.value=1;e.delayTime.value=.21;ef.type='lowpass';ef.frequency.value=1700;eg.gain.value=.20;fb.gain.value=.30;v.connect(cp);v.connect(e);e.connect(ef);ef.connect(eg);eg.connect(cp);ef.connect(fb);fb.connect(e);if(REC.sum){const s=c.createBufferSource(),f=c.createBiquadFilter(),g=this.mur=c.createGain();s.buffer=REC.sum;s.loop=true;s.playbackRate.value=.94;f.type='lowpass';f.frequency.value=1500;g.gain.value=0;s.connect(f);f.connect(g);g.connect(this.out);s.start()}const n=this.nb=c.createBuffer(1,c.sampleRate*2,c.sampleRate),d=n.getChannelData(0);for(let i=0;i<d.length;i++)d[i]=Math.random()*2-1;
  const w=this.noise(1e9,'bandpass',320,.6,0,true);this.wind=w.g;this.windF=w.f;w.g.gain.value=.05;this.next=c.currentTime+.1;this.beat=0},
 noise(dur,type,f,q,vol,loop){const c=this.ctx,s=c.createBufferSource(),fl=c.createBiquadFilter(),g=c.createGain();s.buffer=this.nb;s.loop=true;fl.type=type;fl.frequency.value=f;fl.Q.value=q;g.gain.value=vol;s.connect(fl);fl.connect(g);g.connect(this.out);s.start(0,Math.random());if(!loop)s.stop(c.currentTime+dur);return{s,f:fl,g}},
 burst(dur,type,f0,f1,q,vol,t=0){if(!this.ctx)return;const n=this.noise(dur+t+.05,type,f0,q,0),T=this.ctx.currentTime+t;n.g.gain.setValueAtTime(0,T);n.g.gain.linearRampToValueAtTime(vol,T+dur*.2);n.g.gain.exponentialRampToValueAtTime(.0008,T+dur);n.f.frequency.setValueAtTime(f0,T);n.f.frequency.exponentialRampToValueAtTime(f1,T+dur)},
 tone(f0,f1,dur,vol,type='sine',t=0){if(!this.ctx)return;const c=this.ctx,o=c.createOscillator(),g=c.createGain(),T=c.currentTime+t;o.type=type;o.frequency.setValueAtTime(f0,T);o.frequency.exponentialRampToValueAtTime(f1,T+dur);g.gain.setValueAtTime(vol,T);g.gain.exponentialRampToValueAtTime(.0008,T+dur);o.connect(g);g.connect(this.out);o.start(T);o.stop(T+dur+.02)},
 /** one of the recorded takes, never the same twice in a row; false when there is none. at = place in the world */
 play(k,vol,o={}){const c=this.ctx,n=SFX[k];if(!c||!REC[k+0])return false;let i=Math.floor(Math.random()*n);if(n>1&&i===this.last[k])i=(i+1)%n;this.last[k]=i;const s=c.createBufferSource(),g=c.createGain(),p=c.createStereoPanner();let v=vol,pan=0;if(o.at&&VW){const d=V.sub([o.at[0],o.at[1],1],S.cam.p),l=Math.hypot(...d)||1;pan=clamp(V.dot(d,VW.r)/l,-1,1)*.6;v*=clamp(4.2/l,.25,1.15)}s.buffer=REC[k+i];const j=o.jit??.06;s.playbackRate.value=(o.rate||1)*(1-j+Math.random()*2*j);g.gain.value=v*(.88+Math.random()*.24);p.pan.value=pan;s.connect(g);g.connect(p);p.connect(this.out);s.start(c.currentTime+(o.t||0));return true},
 /** endless loop; the file carries .3 s of its own other end on both sides, so any 16 s inside it close perfectly */
 loop(k,vol,at=.15){const c=this.ctx;if(!c||!REC[k])return null;const s=c.createBufferSource(),g=c.createGain();s.buffer=REC[k];s.loop=true;s.loopStart=.15;s.loopEnd=16.15;g.gain.value=vol;s.connect(g);g.connect(this.out);s.start(0,at);return{s,g:g.gain}},
 drums(I){const T=this.ctx.currentTime;if(this.dr){this.dr.g.setTargetAtTime(0,T,.35);this.dr.s.stop(T+2.5);this.dr=null}this.dI=I;if(I){this.dr=this.loop(I>1?'dr2':'dr1',0,.3);if(this.dr)this.dr.g.setTargetAtTime(I>1?.42:.36,T,.12)}},
 swish(p=1,at,own){if(own&&(p<1||Math.random()<.35))this.play('exh',p<1?.30:.16,{jit:.04});if(this.play(p<1?'swh':'swl',p<1?.55:.34,{at}))return;this.burst(.20,'bandpass',500*p,2200*p,1.4,.30)},
 clack(at){if(this.play('clk',.62,{at}))return;this.burst(.05,'highpass',2500,1500,.7,.5);for(const f of[930,1480,2210])this.tone(f*(.97+Math.random()*.06),f*.9,.10,.10,'triangle')},
 parry(at){if(this.play('par',.72,{at,jit:.03})){this.tone(90,45,.35,.45);return}this.clack();for(const f of[1240,1870,2790])this.tone(f,f*.995,.9,.09,'sine');this.tone(90,45,.35,.5)},
 hit(h={},at,own){this.tone(150,48,.18,h.big?.6:.42);if(own)this.play('hur',.5,{t:.05,jit:.04});if(this.play(h.rip?'rip':'hit',h.rip?1:.8,{at,rate:h.big&&!h.rip?.86:1})){if(h.big&&!h.rip)this.play('rip',.45,{at,rate:1.1});return}this.burst(.12,'lowpass',1400,300,.6,.6)},
 fallen(){if(this.play('vic',.95,{jit:0}))return;for(const[f,v,t]of[[49,.55,0],[73.4,.34,.02],[146.8,.16,.05],[220,.09,.10],[293.7,.05,.16]])this.tone(f,f*.985,4.2,v,'sine',t);this.burst(2.6,'lowpass',420,90,.4,.35)},
 defeat(){this.play('def',.9,{jit:0})},
 roll(at){if(!this.play('rol',.42,{at}))this.burst(.3,'lowpass',900,300,.5,.25)},
 fade(v,t){if(this.ctx){const g=this.out.gain;g.cancelScheduledValues(this.ctx.currentTime);g.setTargetAtTime(v,this.ctx.currentTime,t)}},
 fall(at){this.tone(80,34,.35,.5);if(this.play('fal',.85,{at}))return;this.burst(.4,'lowpass',700,120,.5,.5)},
 step(at,run){if(this.play('stp',run?.24:.13,{at,jit:.10}))return;this.burst(.09,'lowpass',900,300,.5,.10)},
 warn(){if(this.play('wrn',.62,{jit:.03}))return;this.tone(196,185,.5,.16,'sawtooth');this.tone(98,92,.5,.2,'triangle')},
 /** a line of the opponent; everything else steps back while he talks */
 voice(k,rate,pan){const c=this.ctx,b=REC[k];if(!c||!b)return;if(this.cur)try{this.cur.stop()}catch(e){}const s=this.cur=c.createBufferSource(),p=c.createStereoPanner();s.buffer=b;s.playbackRate.value=rate;p.pan.value=pan;s.connect(p);p.connect(this.vo);s.start();const T=c.currentTime,o=this.out.gain;o.cancelScheduledValues(T);o.setTargetAtTime(k==='urgh'?.55:.34,T,.06);o.setTargetAtTime(.7,T+b.duration/rate,.25)},
 crowd(v=.25){G.cheerT=Math.max(G.cheerT||0,v*3.2);if(!this.ctx)return;if(REC.dav){const c=this.ctx,s=c.createBufferSource(),g=c.createGain(),T=c.currentTime,L=Math.min(6.6,1.5+v*9),off=v>.45?0:Math.random()*(6.9-L);s.buffer=REC.dav;s.playbackRate.value=.96+Math.random()*.08;g.gain.setValueAtTime(0,T);g.gain.linearRampToValueAtTime(v*1.5,T+.18);g.gain.setValueAtTime(v*1.5,T+L*.45);g.gain.linearRampToValueAtTime(0,T+L);s.connect(g);g.connect(this.out);s.start(T,off,L+.1);return}this.burst(1.4,'bandpass',520,760,.8,v);this.burst(1.1,'bandpass',900,620,1.2,v*.6,.08)},
 drum(f,v,t){this.tone(f,f*.45,.32,v,'sine',t);this.burst(.05,'lowpass',1200,300,.5,v*.3,t)},
 tick(I,storm){if(!this.ctx)return;const c=this.ctx;if(this.mur)this.mur.gain.setTargetAtTime(I>1?.10:I>0?.075:.03,c.currentTime,.8);if(I!==this.dI)this.drums(I);if(!this.lw){this.lw=this.loop('wind',0);this.ls=this.loop('storm',0)}if(this.lw){this.lw.g.setTargetAtTime(.16,c.currentTime,.6);this.ls.g.setTargetAtTime(.34*storm,c.currentTime,.6)}this.wind.gain.setTargetAtTime(this.lw?.012+.03*storm:.035+.09*storm,c.currentTime,.5);this.windF.frequency.setTargetAtTime(300+260*storm+90*Math.sin(c.currentTime*.7),c.currentTime,.3);while(this.next<c.currentTime+.15){const t=Math.max(0,this.next-c.currentTime),b=this.beat++%16,st=I>1?.145:.175;if(I>0&&!this.dr){if([0,3,6,10,12].includes(b))this.drum(b?74:58,b?.26:.42,t);if(I>1&&[2,5,8,11,14,15].includes(b))this.drum(132,.13,t);if(b===0&&this.beat%32<2)this.tone(73.4,73,3.2,.07,'sawtooth',t)}this.next+=st}}};
// ---------------------------------------------------------------- moves. seg: clip, first frame, last frame, speed. hits: seg, from, to, damage, flags
const seg=(c,a,b,r)=>({c,a,b,r});
const MV={
 l1:{s:[seg('atkA',2,13,1.25),seg('recA',4,29,1.7)],h:[{s:0,a:6,b:9,d:5}],chain:[0,9],next:'l2',st:11},
 l2:{s:[seg('atkB',2,16,1.2),seg('recB',2,31,1.8)],h:[{s:0,a:6.4,b:9,d:6}],chain:[0,10],next:'l3',st:12},
 l3:{s:[seg('atkC',0,24,1.45),seg('atkC',24,60,1.8)],h:[{s:0,a:3,b:8,d:4},{s:0,a:18.6,b:22,d:10,big:1}],chain:[1,34],next:'l1',st:18},
 hv:{s:[seg('heavy',2,10,1.0),seg('heavy',10,17,1.05),seg('heavy',17,42,1.6)],h:[{s:1,a:11.4,b:15,d:14,big:1,brk:1}],lunge:2.6,chain:[2,30],next:'l1',st:30},
 rip:{s:[seg('heavy',4,10,1.5),seg('heavy',10,17,.9),seg('heavy',17,42,1.6)],h:[{s:1,a:11.4,b:15,d:26,big:1,rip:1}],lunge:3,chain:[2,30],next:'l1',st:0},
 e1:{s:[seg('atkA',0,5,.36),seg('atkA',5,13,1.05),seg('recA',2,29,1.15)],h:[{s:1,a:6,b:9,d:11}],chain:[1,12]},
 e2:{s:[seg('atkB',0,5.5,.55),seg('atkB',5.5,16,1.05),seg('recB',0,31,1.15)],h:[{s:1,a:6.4,b:9,d:11}],chain:[1,15]},
 e3:{s:[seg('atkC',0,17.5,.95),seg('atkC',17.5,24,1.05),seg('atkC',24,60,1.05)],h:[{s:0,a:3,b:8,d:8},{s:1,a:18.6,b:22,d:16,big:1}],chain:[2,58]},
 eh:{s:[seg('heavy',0,9.5,.30),seg('heavy',9.5,17,1.05),seg('heavy',17,46,.85)],h:[{s:1,a:11.4,b:15.5,d:27,big:1,unb:1,kn:1}],lunge:4.2,armor:1,warn:1,chain:[2,44]},
 ed:{s:[seg('dash',0,5.5,.27),seg('dash',5.5,14,1.0),seg('dash',14,47,1.1)],h:[{s:1,a:7,b:12.5,d:18,big:1,kn:1}],free:1,warn:2,chain:[2,45]}};
const DEG=Math.PI/180,FWD=y=>[Math.sin(y),-Math.cos(y)],YAW=(x,y)=>Math.atan2(x,-y);
const conj=q=>[-q[0],-q[1],-q[2],q[3]];
// metres covered by one full step cycle (left + right) at which the planted foot does not slide; g = quick guard walk
// trot and run are motion capture of a real runner (CMU 16_36, 16_46). walk, run = speed in the free walk, m/s
const GAIT={g:2.07,w:1.43,t:2.05,r:2.56,walk:1.45,run:4.5};
const arcQ=(a,b)=>{const c=V.cross(a,b),w=V.len(a)*V.len(b)+V.dot(a,b),l=Math.hypot(...c,w)||1;return[c[0]/l,c[1]/l,c[2]/l,w/l]};
/** swings one solved bone: turn q about the point a, which moves to b */
const swing=(B,i,q,a,b)=>{const n=i*12;for(let k=0;k<4;k++){let v=[B[n+k],B[n+4+k],B[n+8+k]];v=k<3?qrot(q,v):V.add(b,qrot(q,V.sub(v,a)));for(let r=0;r<3;r++)B[n+r*4+k]=v[r]}};
class Fighter{
 constructor(ch,x,y,yaw,hp){this.ch=ch;this.max=hp;this.scale=D.chars[ch].scale;this.blade=D.chars[ch].blade||D.blade;this.B=new Float32Array(204);this.pose=newPose();this.from=newPose();this.tmp=newPose();this.leg=newPose();this.sway=[.05,0,0];this.tint=[1,1,1];this.trailC=[1,1,1];this.reset(x,y,yaw)}
 reset(x,y,yaw){this.p=[x,y];this.v=[0,0];this.yaw=yaw;this.hp=this.max;this.st=100;this.stW=0;this.s='move';this.t=0;this.lt=0;this.bk=1;this.bl=.1;this.push=[0,0];this.trail=[];this.flash=0;this.want=[0,0];this.run=false;this.foot=[1,1];this.block=false;this.hitSet=0;this.m=null;this.streak=0;this.mk=0;this.ma=0;this.free=false;this.fc=this.fp=null;this.rel=this.lean=this.pit=this.jg=this.tr=this.rn=0;this.upz=undefined;sample(this.pose,'idle',0,true)}
 set(s,bl=.10){this.from.q.set(this.pose.q);this.from.p.set(this.pose.p);this.bk=0;this.bl=bl;this.s=s;this.t=0}
 attack(k,bl=.07){this.set('atk',bl);this.mn=k;this.m=MV[k];this.si=0;this.fr=this.m.s[0].a;this.hitSet=0;this.queue=null;this.sw=0}
 get inv(){return this.s==='roll'&&this.t<.50||this.s==='knock'||this.s==='getup'||this.s==='dead'}
 dir(o){return[o.p[0]-this.p[0],o.p[1]-this.p[1]]}
 dist(o){return Math.hypot(o.p[0]-this.p[0],o.p[1]-this.p[1])}
 face(o,rate,dt){const d=this.dir(o);this.yaw+=clamp(angd(this.yaw,YAW(d[0],d[1])),-rate*dt,rate*dt)}
 root(clip,f0,f1,o,free){const c=CLIPS[clip],g=(f,e)=>{const i=Math.min(Math.floor(f),c.n-1),j=Math.min(i+1,c.n-1);return lerp(c.p[i*3+e],c.p[j*3+e],f-i)};let fw=-(g(f1,1)-g(f0,1))*this.scale;const sd=(g(f1,0)-g(f0,0))*this.scale;const w=FWD(this.yaw);if(o&&fw>0){const room=this.dist(o)-(free?.95:1.05);fw=Math.min(fw,Math.max(room,0))}this.p[0]+=w[0]*fw-w[1]*sd;this.p[1]+=w[1]*fw+w[0]*sd}
 update(dt,o,G){this.t+=dt;this.lt+=dt;this.flash=Math.max(0,this.flash-dt*7);this.stW-=dt;if(this.stW<0&&!this.block)this.st=Math.min(100,this.st+dt*34);else if(this.stW<0)this.st=Math.min(100,this.st+dt*9);
  const P=this.pose;let k;const old=[...this.p];
  if(this.s==='move'){this.locomote(dt,o,P)}
  else{this.v=[damp(this.v[0],0,10,dt),damp(this.v[1],0,10,dt)];this.mk=0;this.jg=this.tr=this.rn=0}
  if(this.s==='atk'){const m=this.m;let s=m.s[this.si];const f0=this.fr;this.fr+=30*s.r*dt*(this.speed||1);const f1=Math.min(this.fr,s.b);this.root(s.c,f0,f1,o,m.free);
   const first=m.h[0],before=this.si<first.s||(this.si===first.s&&this.fr<first.a);if(o&&before)this.face(o,this.ch==='yska'?9:m.free&&this.si>0?.6:5,dt);
   if(o&&this.si<=first.s&&this.fr<first.b&&!m.free&&(m.lunge||this.si>0||this.ch==='yska')){const room=this.dist(o)-1.15,sp=m.lunge?(this.si===first.s?m.lunge:0):2.2;if(room>0&&room<3){const w=FWD(this.yaw),q=Math.min(room,sp*dt);this.p[0]+=w[0]*q;this.p[1]+=w[1]*q}}
   sample(P,s.c,f1/30,false);P.p[0]=P.p[1]=0;
   m.h.forEach((h,i)=>{if(h.s!==this.si)return;if(this.fr>h.a-2.2&&this.sw<=i){this.sw=i+1;SND.swish(h.big?.75:1,this.p,this===H)}if(o&&this.fr>=h.a&&this.fr<=h.b+.5&&!(this.hitSet>>i&1)&&G.tryHit(this,o,h))this.hitSet|=1<<i});
   this.cut=m.h.some(h=>h.s===this.si&&this.fr>h.a-1.5&&this.fr<h.b+1.5);
   if(this.fr>=s.b){this.si++;if(this.si>=m.s.length){this.set('move',.18)}else this.fr=m.s[this.si].a}
   if(this.s==='atk'&&(this.si>m.chain[0]||(this.si===m.chain[0]&&this.fr>=m.chain[1]))){if(this.queue){const q=this.queue;this.queue=null;q()}else if(this.want[0]||this.want[1])if(this.si>=m.s.length-1&&this.fr>m.s[this.si].a+8)this.set('move',.2)}}
  else this.cut=false;
  if(this.s==='block'){if(o)this.face(o,8,dt);const f=this.t*30*1.6;sample(P,'block',(f<8?f:8+2.5*(1-Math.cos((f-8)*.09)))/30,false);if(this.jolt>0){this.jolt-=dt;pre(P,BI.chest,qx(-.25*Math.sin(this.jolt*20)))}P.p[0]=P.p[1]=0;if(!this.block)this.set('move',.14)}
  if(this.s==='roll'){const T=.72,k=this.t/T,sp=(this.t<.52?5.6:1.6)*(1-.3*k),w=FWD(this.ry);this.yaw+=angd(this.yaw,this.ry)*Math.min(1,dt*22);this.p[0]+=w[0]*sp*dt;this.p[1]+=w[1]*sp*dt;sample(P,'roll',lerp(3,40,k)/30,false);P.p[0]=P.p[1]=0;if(R()<dt*30)FX.dust([...this.p,0],1,.8);if(k>=1)this.set('move',.16)}
  if(this.s==='hit'){sample(P,this.hc,this.t*30*.8/30,false);P.p[0]=P.p[1]=0;pre(P,BI.spine,qx(.28*Math.sin(Math.min(this.t/.32,1)*Math.PI)));if(this.t>(this.hl||.36))this.set('move',.12)}
  if(this.s==='stagger'){sample(P,'stagger',this.t*.62,false);P.p[0]=P.p[1]=0;if(this.t>this.hl)this.set('move',.2)}
  if(this.s==='knock'){sample(P,'knock',this.t,false);P.p[0]=P.p[1]=0;if(!this.landed&&this.t>.3){this.landed=1;SND.fall(this.p);FX.dust([...this.p,0],16,1.3);decal(this.p[0],this.p[1],this.yaw,.28,.7,.7)}if(this.t>1.05)this.set('getup',.12)}
  if(this.s==='getup'){sample(P,'getup',this.t*1.5,false);P.p[0]=P.p[1]=0;if(this.t*1.5>1.5)this.set('move',.15)}
  if(this.s==='dead'){const f=this.t*30;this.root('death',Math.max(0,f-dt*30),f);sample(P,'death',this.t,false);P.p[0]=P.p[1]=0;if(!this.landed&&this.t>1.1){this.landed=1;SND.fall(this.p);FX.dust([...this.p,0],22,1.4)}}
  // pushed around, kept apart, kept in the ring
  for(const e of[0,1]){this.p[e]+=this.push[e]*dt;this.push[e]*=Math.exp(-7*dt)}
  if(o&&this.s!=='roll'&&o.s!=='roll'&&o.s!=='dead'&&this.s!=='dead'){const d=this.dir(o),l=Math.hypot(...d)||1,mn=.85;if(l<mn){const q=(mn-l)*.5;this.p[0]-=d[0]/l*q;this.p[1]-=d[1]/l*q;o.p[0]+=d[0]/l*q;o.p[1]+=d[1]/l*q}}
  const ds=this===H?E:H;if(ds&&ds.s==='dead'&&this.s!=='dead'){const f=FWD(ds.yaw);for(const u of[-1.1,-.6,0,.5]){const x=this.p[0]-ds.p[0]-f[0]*u,y=this.p[1]-ds.p[1]-f[1]*u,l=Math.hypot(x,y)||1;if(l<.62){this.p[0]+=x/l*(.62-l)*.15;this.p[1]+=y/l*(.62-l)*.15}}}
  const r=Math.hypot(...this.p);if(r>12){this.p[0]*=12/r;this.p[1]*=12/r}
  if(this.bk<1){this.bk=Math.min(1,this.bk+dt/this.bl);k=ss(0,1,this.bk);if(k<1){this.tmp.q.set(P.q);this.tmp.p.set(P.p);P.q.set(this.from.q);P.p.set(this.from.p);mix(P,this.tmp,k)}}
  this.z=height(this.p[0],this.p[1]);solve(P,[...this.p,this.z],this.yaw,this.scale,this.B);this.pin=damp(this.pin??1,this.s==='roll'||this.s==='knock'||this.s==='getup'||this.s==='dead'?0:1,14,dt);{let lo=9;for(const b of[13,16])for(const y of[.05,-.17])lo=Math.min(lo,xf(this.B,b,[D.J[b][0],D.J[b][1]+y,D.ground])[2]);let up=(lo-this.z)*this.pin;if(up>0)up*=1-.95*this.jg*this.mk;up=this.upz=this.upz===undefined?up:damp(this.upz,up,32,dt);for(let i=0;i<NB;i++){this.B[i*12+11]-=up;_T[i][2]-=up}}
  this.plant(dt);
  // footprints
  [13,16].forEach((b,i)=>{const t=_T[b],low=t[2]-this.z<(.11-D.ground)*this.scale+.035;if(low&&!this.foot[i]&&this.s!=='roll'){const f=_R[b];const d=qrot(f,[0,-1,0]);decal(t[0]+d[0]*.05,t[1]+d[1]*.05,Math.atan2(d[1],d[0])+Math.PI/2,.055*this.scale,.14*this.scale,.75);SND.step(this.p,Math.hypot(...this.v)>3);FX.dust([t[0],t[1],0],2,.35)}this.foot[i]=low});
  // blade trail
  this.trail.forEach(q=>q.k-=dt*7.5);while(this.trail.length&&this.trail[0].k<=0)this.trail.shift();if(this.cut&&this.trail.length<180)this.trail.push({a:xf(this.B,BI.handR,this.blade[0]),b:xf(this.B,BI.handR,this.blade[1]),k:1});
  const vx=(this.p[0]-old[0])/dt,vy=(this.p[1]-old[1])/dt,W=.05+.10*G.storm;this.sway[0]=damp(this.sway[0],clamp(W-vx*.045,-.3,.3),7,dt);this.sway[1]=damp(this.sway[1],clamp(-vy*.045,-.3,.3),7,dt);this.sway[2]=damp(this.sway[2],Math.min(.08,Math.hypot(vx,vy)*.012),7,dt)}
 /** a foot that stands on the ground stays where it stepped; hip and knee make up the difference */
 plant(dt){const on=this.s==='move';this.fc=this.fc||[[0,0],[0,0]];this.fp=this.fp||[null,null];
  for(const f of[0,1]){const h=11+f*3,k=h+1,a=h+2,c=this.fc[f],pt=[.05,-.06,-.17].map(y=>xf(this.B,a,[D.J[a][0],D.J[a][1]+y,D.ground])),i=pt[0][2]<pt[2][2]?(pt[1][2]<pt[0][2]+.004?1:0):pt[1][2]<pt[2][2]+.004?1:2,w=on?ss(.055,.022,pt[i][2]-this.z):0,o=this.fp[f];
   if(o){const dx=pt[i][0]-o[i][0],dy=pt[i][1]-o[i][1];if(Math.hypot(dx,dy)<.2){c[0]-=dx*w;c[1]-=dy*w}}this.fp[f]=pt;const e=Math.exp(-dt*lerp(10,.6,w)),l=Math.hypot(...c)*e,m=l>.13?.13/l*e:e;c[0]*=m;c[1]*=m;if(l<.0015)continue;
   const H0=_T[h],K0=_T[k],A0=_T[a],L1=V.len(V.sub(K0,H0)),L2=V.len(V.sub(A0,K0));let A1=[A0[0]+c[0],A0[1]+c[1],A0[2]],n=V.sub(A1,H0),d=V.len(n);n=V.mul(n,1/d);const mx=Math.max((L1+L2)*.9985,Math.min(V.len(V.sub(A0,H0)),L1+L2-1e-5));if(d>mx){d=mx;A1=V.add(H0,V.mul(n,d))}
   const u=(L1*L1-L2*L2+d*d)/(2*d),q=Math.sqrt(Math.max(0,L1*L1-u*u)),fw=FWD(this.yaw);let b=V.sub(K0,H0);b=V.sub(b,V.mul(n,V.dot(b,n)));b=V.add(b,[fw[0]*.004,fw[1]*.004,0]);b=V.norm(V.sub(b,V.mul(n,V.dot(b,n))));const K1=V.add(H0,V.add(V.mul(n,u),V.mul(b,q)));
   swing(this.B,h,arcQ(V.sub(K0,H0),V.sub(K1,H0)),H0,H0);swing(this.B,k,arcQ(V.sub(A0,K0),V.sub(A1,K1)),K0,K1);swing(this.B,a,[0,0,0,1],A0,A1);_T[k]=K1;_T[a]=A1}}
 locomote(dt,o,P){const w=this.want,l=Math.hypot(...w),fr=this.free,mx=this.run?GAIT.run:fr?GAIT.walk:this.slow||2.5,ac=fr?7:11;const tx=l?w[0]/Math.max(1,l)*mx:0,ty=l?w[1]/Math.max(1,l)*mx:0;this.v[0]=damp(this.v[0],tx,ac,dt);this.v[1]=damp(this.v[1],ty,ac,dt);this.p[0]+=this.v[0]*dt;this.p[1]+=this.v[1]*dt;const sp=Math.hypot(...this.v),my=YAW(this.v[0],this.v[1]),fw0=FWD(this.yaw),ac0=((tx-this.v[0])*fw0[0]+(ty-this.v[1])*fw0[1])*ac;
  // after the duel he drops his guard: whole-body walk, turns where he goes, leans into the bend
  this.rel=damp(this.rel,fr?1:0,2.6,dt);let turn=0;if(fr){if(sp>.2){turn=clamp(angd(this.yaw,my)*9,-7,7);this.yaw+=turn*dt}}else if(this.run&&sp>2)this.yaw+=clamp(angd(this.yaw,my),-12*dt,12*dt);else if(o)this.face(o,10,dt);
  this.lean=damp(this.lean,clamp(turn*sp*.016,-.13,.13),6,dt);this.pit=damp(this.pit,clamp(ac0*.0055,-.16,.15),7,dt);sample(P,'idle',this.lt,true);if(this.rel>.005){sample(this.tmp,'stand',this.lt,true);mix(P,this.tmp,this.rel)}const kk=ss(.15,1.1,sp);this.mk=damp(this.mk,kk,14,dt);if(this.mk<.01)return;
  let a=angd(this.yaw,my),bw=1;if(fr)a*=.4;else if(Math.abs(a)>105*DEG){a=a>0?a-Math.PI:a+Math.PI;bw=-1}a=clamp(a,-62*DEG,62*DEG);this.ma+=clamp(angd(this.ma,a),-9*dt,9*dt);const tr=this.tr=damp(this.tr,ss(1.7,2.4,sp)*(bw>0?1:.3),12,dt),jog=this.rn=damp(this.rn,ss(2.9,3.9,sp)*(bw>0?1:.3),12,dt),wk=lerp(GAIT.g,GAIT.w,this.rel);this.jg=Math.max(tr,jog);this.ph=(this.ph||0)+dt*bw*sp/(lerp(lerp(wk,GAIT.t,tr),GAIT.r,jog)*this.scale/.97);
  const L=this.leg,add=(k,w)=>{if(w<.002)return;sample(this.tmp,k,this.ph*CLIPS[k].dur,true);mix(L,this.tmp,w)};sample(L,'walk',this.ph*CLIPS.walk.dur,true);add('trot',tr);add('run',jog);
  const up=[BI.spine],q=i=>P.q.subarray(i*4,i*4+4),wq=qmul(q(0),q(1));pre(L,0,qz(this.ma));const Q0=this.pq||(this.pq=newPose());Q0.q.set(P.q);for(const i of[0,11,12,13,14,15,16])mixBone(P,L,this.mk,i);for(let e=0;e<3;e++)P.p[e]=lerp(P.p[e],L.p[e],this.mk);
  // chest keeps looking at the opponent while the hips turn with the step
  if(jog<1){const ns=qmul(conj(q(0)),wq);const s0=[...q(1)];Q0.q.set(ns,4);mixBone(P,Q0,1,1);const half=newHalf(s0,ns);P.q.set(half,4);const rest=qmul(conj(half),ns);P.q.set(qmul(rest,q(2)),8)}
  const up2=Math.max(jog,this.rel);if(up2>0)for(let i=1;i<11;i++)mixBone(P,L,up2*this.mk*(i>4?lerp(.9,1,this.rel):1),i);if(Math.abs(this.lean)>.002)pre(P,0,qy(this.lean));if(Math.abs(this.pit)>.002)pre(P,0,qx(this.pit*this.mk))}
}
const newHalf=(a,b)=>{let d=0;for(let i=0;i<4;i++)d+=a[i]*b[i];const s=d<0?-1:1,r=[0,1,2,3].map(i=>a[i]+b[i]*s),l=Math.hypot(...r)||1;return r.map(x=>x/l)};
