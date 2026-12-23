"use strict";
// ---------------------------------------------------------------- HUD, drawn on its own canvas over the picture.
// Placed like in Dark Souls: you top left, the boss along the bottom. Yours is a bone knife whose blade is your blood,
// his is a cold cut splinter. What a blow takes turns to sand and the wind carries it off.
const HUD={a:0,g:[],you:{},foe:{},dmg:0,dmgT:0,still:matchMedia('(prefers-reduced-motion: reduce)').matches,
 rnd(s){return()=>(s=(s*16807)%2147483647)/2147483647},
 pic(w,h,f){const c=document.createElement('canvas');c.width=Math.ceil(w*this.dpr);c.height=Math.ceil(h*this.dpr);const x=c.getContext('2d');x.scale(this.dpr,this.dpr);f(x);c.W=w;c.H=h;return c},
 path(p){const q=new Path2D();p.forEach((v,i)=>i?q.lineTo(...v):q.moveTo(...v));q.closePath();return q},
 /** outline of the blade: a slow upward curve, a chipped edge, the spine falling to the point */
 blade(L,h,o,bend,r){const n=64,a=[],b=[];for(let i=0;i<=n;i++){const t=i/n,y=bend*(.5*t-1.5*t*t),k=t>.80?1-((t-.80)/.20)**1.7:1,ch=r&&t>.04&&t<.9?r()**5*h*.42:0;a.push([t*(L+o*2.2)-(o?o*.6:0),y-(h+o)*k*(1-.10*t)]);b.push([t*(L+o*2.2)-(o?o*.6:0),y+(h+o-ch)*(1-.18*t)*(t>.93?1-((t-.93)/.07)**2:1)])}return this.path([...a,...b.reverse()])},
 fit(){const W=innerWidth,H_=innerHeight,d=Math.min(2,devicePixelRatio||1);if(this.W===W&&this.H===H_&&this.dpr===d)return;Object.assign(this,{W,H:H_,dpr:d});const c=this.c||(this.c=$('hc'));c.width=W*d;c.height=H_*d;this.x=c.getContext('2d');
  const u=this.u=clamp(Math.min(W/1280,H_/720),.66,1.7),y=this.you,f=this.foe,r=this.rnd(77);
  // sand and blood, once, as strips to cut from
  this.sand=this.pic(420*u,40*u,x=>{x.fillStyle='#cfa46a';x.fillRect(0,0,420*u,40*u);const q=this.rnd(5);for(let i=0;i<2600;i++){x.fillStyle=['#f0d5a2','#9a6c3d','#e0b97f','#7d5430'][q()*4|0];x.fillRect(q()*420*u,q()*40*u,1.1*u,1.1*u)}});
  const blood=(L,h,s)=>this.pic(L,h,x=>{const g=x.createLinearGradient(0,0,0,h);s.forEach((c,i)=>g.addColorStop(i/(s.length-1),c));x.fillStyle=g;x.fillRect(0,0,L,h);const q=this.rnd(9);for(let i=0;i<L/3;i++){x.fillStyle=q()<.5?'rgba(255,170,130,.07)':'rgba(30,0,0,.13)';x.fillRect(q()*L,q()*h,(10+q()*50)*u,1*u)}});
  // yours
  Object.assign(y,{X:92*u,Y:50*u,L:Math.min(390*u,W-128*u),h:7.5*u,bend:9*u});y.in=this.blade(y.L,y.h,0,y.bend);const rim=this.blade(y.L,y.h,3.6*u,y.bend,r);
  y.sL=y.L*.70;y.sin=this.blade(y.sL,2.6*u,0,y.bend*.50);const srim=this.blade(y.sL,2.6*u,1.5*u,y.bend*.50);y.sy=20.5*u;
  y.blood=blood(y.L+4,60*u,['#5b0c0a','#8f1712','#c02a1e','#9b1a14','#4d0908']);
  y.back=this.pic(y.X+y.L+30*u,110*u,x=>{x.translate(y.X,y.Y);x.shadowColor='rgba(20,7,3,.75)';x.shadowBlur=9*u*this.dpr;
   const bone=x.createLinearGradient(0,-14*u,0,14*u);bone.addColorStop(0,'#f3e8cd');bone.addColorStop(.5,'#cdb68d');bone.addColorStop(1,'#8f7550');x.fillStyle=bone;x.fill(rim);x.shadowBlur=0;x.save();x.clip(rim);const q=this.rnd(31);for(let i=0;i<70;i++){x.strokeStyle=q()<.5?'rgba(70,42,22,.34)':'rgba(255,250,232,.4)';x.lineWidth=.7*u;x.beginPath();const a=q()*y.L,b=(q()*28-14)*u;x.moveTo(a,b);x.lineTo(a+(8+q()*40)*u,b-1.2*u*q());x.stroke()}x.restore();x.lineWidth=1.3*u;x.strokeStyle='#23120a';x.stroke(rim);x.fillStyle='#1d0d08';x.fill(y.in);
   // grip: leather cord wound over bone
   x.save();x.shadowColor='rgba(20,7,3,.75)';x.shadowBlur=8*u*this.dpr;const gr=this.path([[-3*u,-8*u],[-3*u,8*u],[-26*u,8.5*u],[-50*u,12*u],[-53*u,3*u],[-28*u,-6*u]]);x.fillStyle='#4a2c1a';x.fill(gr);x.shadowBlur=0;x.clip(gr);for(let i=0;i<13;i++){const a=(-54+i*4.4)*u;x.strokeStyle=i%2?'#86745a':'#5f3b23';x.lineWidth=3*u;x.beginPath();x.moveTo(a,16*u);x.lineTo(a+6*u,-12*u);x.stroke();x.strokeStyle='rgba(20,8,3,.6)';x.lineWidth=.9*u;x.beginPath();x.moveTo(a+1.9*u,16*u);x.lineTo(a+7.9*u,-12*u);x.stroke()}x.restore();
   const gd=this.path([[-6*u,-13*u],[-1*u,-12*u],[1.5*u,0],[-1*u,12.5*u],[-6*u,14*u],[-4*u,0]]);x.fillStyle=bone;x.fill(gd);x.lineWidth=1.2*u;x.strokeStyle='#23120a';x.stroke(gd);x.beginPath();x.arc(-53*u,8*u,5*u,0,7);x.fillStyle=bone;x.fill();x.stroke();
   // breath
   x.translate(0,y.sy);x.fillStyle='#a8926b';x.fill(srim);x.lineWidth=1*u;x.stroke(srim);x.fillStyle='#17110a';x.fill(y.sin)});
  y.breath=blood(y.sL+4,30*u,['#56693f','#8aa062','#a3b878','#738a4f','#4c5d37']);
  // his
  const L=f.L=Math.min(780*u,W*(W>900?.62:.88)),h=f.h=6*u,e=26*u;f.X=(W-L)/2;f.Y=H_-40*u;f.in=this.path([[0,0],[e,-h],[L-e,-h],[L,0],[L-e,h],[e,h]]);const o=2.6*u,out=this.path([[-o*4,0],[e,-h-o],[L-e,-h-o],[L+o*4,0],[L-e,h+o],[e,h+o]]);
  f.blood=blood(L+2,h*2+2,['#3d0508','#7a0d12','#a5161b','#6b0a0f','#2f0406']);
  f.back=this.pic(L+40*u,50*u,x=>{x.translate(20*u,25*u);x.shadowColor='rgba(10,4,4,.8)';x.shadowBlur=10*u*this.dpr;x.fillStyle='#0c090b';x.fill(out);x.shadowBlur=0;x.lineWidth=1.1*u;x.strokeStyle='#d6d1cf';x.stroke(out)});
 },
 spill(x,y,n,s=1){if(this.still)return;for(let i=0;i<n&&this.g.length<260;i++)this.g.push({x:x+(R()-.5)*3*this.u,y:y+(R()-.5)*12*this.u*s,vx:(12+R()*46)*this.u,vy:(-14+R()*20)*this.u,t:0,l:.7+R()*1.1,s:(.9+R()*1.5)*this.u,c:R()*4|0})},
 /** remembers the last health; the lost piece stays a moment as sand, then crumbles from its end */
 lose(o,v,dt,at){if(o.v===undefined||v>o.v){o.s=o.v=v;o.w=0}const d=o.v-v;if(d>0){o.w=.50;o.v=v}if(o.w>0)o.w-=dt;else if(o.s>v){const a=o.s;o.s=Math.max(v,o.s-dt*(.10+(o.s-v)*2.6));o.n=(o.n||0)+(a-o.s)*o.L/this.u*.55;const n=o.n|0;o.n-=n;if(n)this.spill(...at(o.s),n)}return d},
 fill(o,strip,X,Y,L,v,s,h){const x=this.x;x.save();x.translate(X,Y);x.clip(o);if(s>v){x.drawImage(this.sand,0,0,this.sand.width,this.sand.height,v*L-1,-h,this.sand.W*Math.max(1,L/this.sand.W),h*2);x.fillStyle='#1d0d08';x.beginPath();const e=s*L;x.moveTo(L+9,-h);for(let i=0;i<=8;i++)x.lineTo(e-(((i*37)%11)/11)*7*this.u*(s-v>.01?1:0),-h+i*h/4);x.lineTo(L+9,h);x.fill()}const w=v*L;if(w>0){x.beginPath();x.rect(0,-h,w,h*2);x.clip();x.drawImage(strip,0,-h,strip.W,h*2);x.fillStyle='rgba(255,205,165,.5)';x.fillRect(w-1.4*this.u,-h,1.4*this.u,h*2)}x.restore()},
 text(t,X,Y,s,al,c='#f1e6d2'){const x=this.x;x.font=`${s}px "Palatino Linotype",Palatino,Georgia,serif`;x.textAlign=al;x.textBaseline='alphabetic';x.lineJoin='round';x.lineWidth=s*.2;x.strokeStyle='rgba(22,8,4,.72)';x.strokeText(t,X,Y);x.fillStyle=c;x.fillText(t,X,Y)},
 draw(dt){const live=G.mode==='fight'||G.mode==='pause';if(G.mode==='pause')dt=0;this.fit();const x=this.x,u=this.u,y=this.you,f=this.foe;this.a=damp(this.a,live?1:0,live?4:2.2,dt);
  if(G.mode==='intro'||G.mode==='menu'){y.v=f.v=undefined;this.dmg=this.dmgT=0;this.g.length=0}
  if(this.a<.01&&!this.g.length){if(!this.bare){x.setTransform(1,0,0,1,0,0);x.clearRect(0,0,this.c.width,this.c.height);this.bare=true}return}this.bare=false;
  x.setTransform(this.dpr,0,0,this.dpr,0,0);x.clearRect(0,0,this.W,this.H);
  const hv=clamp(H.hp/H.max),ev=clamp(E.hp/E.max),bow=t=>y.bend*(.5*t-1.5*t*t);
  this.lose(y,hv,dt,s=>[y.X+s*y.L,y.Y+bow(s)]);const d=this.lose(f,ev,dt,s=>[f.X+s*f.L,f.Y,.9])*E.max;if(d>0){this.dmg=(this.dmgT>0?this.dmg:0)+d;this.dmgT=2.4}this.dmgT-=dt;
  x.globalAlpha=this.a;
  // you
  if(hv<.3&&hv>0){const k=this.still?.6:.45+.35*Math.sin(S.time*5);x.save();x.globalAlpha=this.a*k;x.shadowColor='#e0301c';x.shadowBlur=22*u*this.dpr;x.fillStyle='#7a120c';x.translate(y.X,y.Y);x.fill(y.in);x.restore()}
  x.drawImage(y.back,0,0,y.back.W,y.back.H);this.fill(y.in,y.blood,y.X,y.Y,y.L,hv,y.s,22*u);
  this.st=damp(this.st??1,clamp(H.st/100),18,dt||.001);x.save();if(H.st<14)x.globalAlpha*=this.still?.7:.55+.45*Math.sin(S.time*16);this.fill(y.sin,y.breath,y.X,y.Y+y.sy,y.sL,this.st,0,9*u);x.restore();
  // him
  x.drawImage(f.back,f.X-20*u,f.Y-25*u,f.back.W,f.back.H);this.fill(f.in,f.blood,f.X,f.Y,f.L,ev,f.s,f.h);
  if(G.phase===1){const m=f.X+f.L/2;x.fillStyle='#0c090b';x.fillRect(m-2.4*u,f.Y-f.h-4.5*u,4.8*u,f.h*2+9*u);x.fillStyle='#d6d1cf';x.fillRect(m-1*u,f.Y-f.h-3.5*u,2*u,f.h*2+7*u)}
  this.text('Enemy',f.X+22*u,f.Y-15*u,20*u,'left');if(this.dmgT>0){x.save();x.globalAlpha*=clamp(this.dmgT*2.2);this.text(String(Math.max(1,Math.round(this.dmg))),f.X+f.L-22*u,f.Y-15*u,23*u,'right');x.restore()}
  // the mark on him: bone while you can guard, red when you cannot, a gold ring when he is open
  if(live&&E.hp>0){const p=xf(E.B,BI.chest,V.add(D.J[BI.chest],[0,-.12,.10])),v=[0,1,2,3].map(i=>VP[i]*p[0]+VP[i+4]*p[1]+VP[i+8]*p[2]+VP[i+12]);if(v[3]>.1){const X=(v[0]/v[3]*.5+.5)*this.W,Y=(.5-v[1]/v[3]*.5)*this.H,bad=E.s==='atk'&&E.m.warn===1,open=E.s==='stagger',r=(bad?5.6:3.6)*u;x.save();x.translate(X,Y);x.shadowColor=bad?'#ff3a1e':'#fff0d0';x.shadowBlur=11*u*this.dpr;x.fillStyle=bad?'#ff5638':'#fff6e2';x.beginPath();x.moveTo(0,-r*2.1);x.quadraticCurveTo(r*1.1,0,0,r*2.1);x.quadraticCurveTo(-r*1.1,0,0,-r*2.1);x.fill();if(open){x.strokeStyle='#f3c46a';x.lineWidth=2*u;x.beginPath();x.arc(0,0,15*u,0,7);x.stroke()}x.restore()}}
  // sand in the wind
  const C=['#f0d5a2','#b98a52','#e0b97f','#94683c'],wd=(40+190*G.storm)*u;for(const q of this.g){q.t+=dt;q.vx+=(wd-q.vx*.4)*dt*2;q.vy+=(58*u+Math.sin(S.time*6+q.x*.05)*70*u)*dt;q.x+=q.vx*dt;q.y+=q.vy*dt;x.globalAlpha=clamp((q.l-q.t)*2.2);x.fillStyle=C[q.c];x.fillRect(q.x,q.y,q.s,q.s)}this.g=this.g.filter(q=>q.t<q.l);x.globalAlpha=1}};
