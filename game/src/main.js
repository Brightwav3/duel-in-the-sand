"use strict";
const $=s=>document.getElementById(s);
const S={cam:{p:[0,-9,3],t:[0,0,1],fov:.8},ents:[],storm:0,time:0,hurt:0,fade:0,desat:0};
let H,E;const START=[[0,-2.6,Math.PI],[0,2.6,0]];
// what the opponent says: subtitle, seconds, pause before he may repeat it
const LINES={konec:['This will be your end, worm!',2.03,0],vstavej:['Get up! We are just getting started!',2.71,11],vse:['That\'s it?',1.04,16],kdo:['Who\'s next?',1.12,0],nikdo:['No one?',1.0,0],ja:['Me.',.52,0,'You'],urgh:['Urgh!',.65,1.5],rev:['Raaaaaaaaaaaagh!',1.9,0]};
const G={mode:'menu',ts:1,slow:0,stop:0,shake:0,storm:0,ca:Math.PI/2,phase:1,combo:0,ai:{},auto:false,perfect:0,won:false,
 msg(t,sub='',d=1.6,c=''){const m=$('msg');m.innerHTML='';const a=document.createElement('b'),b=document.createElement('span');a.textContent=t;b.textContent=sub;m.append(a,b);m.className='on '+c;clearTimeout(this.mt);this.mt=setTimeout(()=>m.className='',d*1000)},
 start(){this.sceneOff();SND.fade(.7,.1);this.out=0;$('fell').className='';this.sayT=this.subT=this.cheerT=0;this.sayC={};this.spoke=false;$('sub').className='';H.reset(...START[0]);E.reset(...START[1]);Object.assign(this,{mode:'intro',it:0,phase:1,ts:1,slow:0,stop:0,shake:0,ca:Math.PI/2,over:0});this.ai={wait:1.2,side:1,plan:null,blk:0,sideT:1};this.ts2=0;parts.length=0;S.hurt=S.desat=0;$('menu').classList.remove('on');$('end').classList.remove('on');$('hud').className=''},
 // ------------------------------------------------------------ the scene before the duel: he finishes someone else, asks for the next one, the crowd parts
 scene(){this.start();this.mode='scene';this.seen=true;this.T=0;this.ev=0;this.shot=-1;document.body.classList.add('cine');
  if(!CHARS.chal){CHARS.chal={scale:CHARS.lidB.scale,parts:[...CHARS.lidB.parts,...CHARS.yska.parts.filter(p=>p.name==='knife')]};D.chars.chal={...D.chars.lidB,blade:D.chars.yska.blade}}
  this.X=new Fighter('chal',-4.95,5.4,YAW(1,0),100);this.X.tint=[.98,.80,.68];E.reset(-3.3,5.4,YAW(-1,0));H.reset(0,-11.8,YAW(0,1));H.free=true;H.rel=1;S.ents=[H,E,this.X];
  // people at the south edge; the middle ones hide the hero until they step aside
  const K=['lidA','lidB','lidC'],C=['fold','stand','talk','stand'];this.xt=[];for(let i=0;i<15;i++){const mid=i>8,j=i-9,a=mid?0:(250+i*5+(i>4?1.5:-1.5))*DEG,x=mid?[-1.15,-.42,.36,1.1,-.75,.72][j]:Math.cos(a)*13.2,y=mid?(j>3?-10.35:-10.8-.12*(j%2)):Math.sin(a)*13.2;this.xt.push({ch:K[(i*2+(i>>2))%3],pos:[x,y,height(x,y)],yaw:Math.atan2(-x*.3,y),clip:C[i%4],t:i*.7,B:new Float32Array(204),tint:(k=>[k,k*.82,k*.70])(.86+(i*7%5)*.05),s:.97+(i*3%4)*.02,ph:i,sit:0,to:mid?[(x<0?-1:1)*(2.0+(j>3?1.1:0)+Math.abs(x)*.75),-11.3+(j>3?.5:0)-.25*(j%2)]:null,go:12.5+(j%3)*.22})}crowd.push(...this.xt)},
 sceneOff(){document.body.classList.remove('cine');if(this.xt){for(const c of this.xt){const i=crowd.indexOf(c);if(i>=0)crowd.splice(i,1)}this.xt=null}},
 /** the loser stays where he fell; a skipped scene lays him down at once */
 sceneEnd(){const X=this.X;if(X.s!=='dead')X.set('dead',.01);X.landed=1;X.hp=0;const m=SND.ctx;SND.ctx=null;for(let i=0;i<100;i++)X.update(1/30,null,this.SG);SND.ctx=m;X.trail=[];if(SND.cur)try{SND.cur.stop()}catch(e){}this.start();this.it=2.6;this.cut=-1},
 SG:{storm:0,tryHit(a,d,h){const f=FWD(a.yaw);if(a.dist(d)>1.9)return false;const at=[lerp(a.p[0],d.p[0],.62),lerp(a.p[1],d.p[1],.62),1.25];if(d.s==='block'){SND.parry(at);FX.sparks(at,26,[3.4,2.6,1.4],5);G.shake=.5;G.stop=.05;a.push=[-f[0]*1.6,-f[1]*1.6];return true}
  d.flash=.3;d.landed=0;d.set('dead',.08);d.push=[f[0]*2.6,f[1]*2.6];SND.hit(h,at,false);FX.chips(at,16,[.42,.05,.03]);G.stop=.12;G.slow=.9;G.shake=.8;SND.crowd(.5);return true}},
 EV:[[.35,g=>g.X.attack('l1')],[.45,()=>{E.set('block',.08);E.block=true}],[1.35,g=>g.X.attack('l2')],[2.0,()=>{E.block=false}],[2.15,g=>{g.X.set('stagger',.12);g.X.hl=1.2}],[2.3,()=>E.attack('hv')],
  [3.96,()=>{E.free=true;E.rel=1}],[4.9,g=>g.say('vse',{force:1})],[6.7,()=>{E.reset(-1.6,4.2,YAW(.25,-1));E.free=true;E.rel=1}],[8.0,g=>g.say('kdo',{force:1})],[10.7,g=>g.say('nikdo',{force:1})],[13.0,()=>SND.crowd(.12)],[14.95,g=>g.say('ja',{force:1})]],
 play(dt){const T=this.T+=dt,X=this.X;while(this.ev<this.EV.length&&this.EV[this.ev][0]<=T)this.EV[this.ev++][1](this);
  H.want=E.want=X.want=[0,0];H.run=E.run=false;if(T>6.7&&T<9.2)E.want=[.12,-.62];if(T>15.9)H.want=[0,.95];
  for(const c of this.xt){if(!c.to||T<c.go)continue;const x=c.to[0]-c.pos[0],y=c.to[1]-c.pos[1],l=Math.hypot(x,y),w=YAW(x,y);if(l>.06){c.clip='walk';c.pos[0]+=x/l*dt*1.15;c.pos[1]+=y/l*dt*1.15;c.pos[2]=height(c.pos[0],c.pos[1]);c.yaw+=angd(c.yaw,w)*(1-Math.exp(-7*dt))}else{if(c.clip==='walk'){c.clip='stand';c.t=c.ph}c.yaw+=angd(c.yaw,YAW(-c.pos[0],3))*(1-Math.exp(-4*dt))}}
  H.update(dt,null,this.SG);E.update(dt,T<4?X:null,this.SG);X.update(dt,T<2.9&&X.s!=='dead'?E:null,this.SG);if(T>18.6)this.sceneEnd()},
 sceneCam(){const T=this.T,X=this.X,hd=(F,o)=>xf(F.B,BI.head,V.add(D.J[BI.head],o||[0,-.05,.07])),u=(a,b)=>ss(a,b,T);let n,p,q,f;
  if(T<3.95){n=0;const k=u(0,3.9);p=[-4.6+k*.9,1.75+k*.35,1.45-k*.25];q=[-4.25,5.4,1.05-.15*u(2.8,3.9)];f=.78}
  else if(T<6.7){n=1;const k=(T-3.95)/2.75;p=[X.p[0]-2.5,X.p[1]-1.5+k*.22,.92];q=[E.p[0]-.55,E.p[1]-.05,.92];f=.80}
  else if(T<9.55){n=2;const h=hd(E),k=(T-6.7)/2.85;p=[h[0]+1.05-k*.5,h[1]-2.2+k*.55,h[2]-.32+k*.1];q=[h[0]+.05,h[1],h[2]-.16];f=.62}
  else if(T<12.1){n=3;const k=(T-9.55)/2.55;p=[E.p[0]-.75-k*.12,E.p[1]+2.0-k*.25,1.72];q=[E.p[0]+.85,E.p[1]-6,1.05];f=.66}
  else if(T<14.45){n=4;const k=u(12.1,14.45);p=[.25-k*.25,-5.6-k*1.6,1.3];q=[0,-11.8,1.12];f=.62}
  else if(T<15.8){n=5;const h=hd(H),k=(T-14.45)/1.35;p=[h[0]+.42-k*.06,h[1]+1.45-k*.16,h[2]-.06];q=[h[0]+.05,h[1],h[2]-.05];f=.52}
  else{n=6;const k=(T-15.8)/2.8;p=[H.p[0]+1.5,H.p[1]+3.4-k*.2,.75+k*.15];q=[H.p[0]+.1,H.p[1],1.12];f=.72}
  const cut=n!==this.shot;this.shot=n;return[p,q,f,cut]},
 fight(){this.mode='fight';$('hud').className='on';this.msg('Fight','',1.1);SND.crowd(.3)},
 pause(v){if(v&&this.mode==='fight'){this.mode='pause';if(SND.ctx)SND.ctx.suspend();$('pause').classList.add('on')}else if(!v&&this.mode==='pause'){this.mode='fight';if(SND.ctx)SND.ctx.resume();$('pause').classList.remove('on')}},
 /** he speaks: grunts never cut a sentence, a sentence may cut a grunt */
 say(k,o={}){const L=LINES[k],t=S.time,r=o.rate||1;if(!o.force&&(t<(this.sayT||0)&&!(this.sayK==='urgh'&&k!=='urgh')||t<(this.sayC[k]||0)))return false;this.sayK=k;this.sayT=t+L[1]/r;this.sayC[k]=t+L[1]+L[2];const v=V.sub(E.p.length>2?E.p:[...E.p,0],S.cam.p),l=Math.hypot(...v)||1;SND.voice(k,r,VW?clamp(V.dot(v,VW.r)/l,-1,1)*.5:0);$('sub').firstChild.textContent=(L[3]||'Enemy')+':';$('sub').lastChild.textContent=L[0];$('sub').className='on';this.subT=t+L[1]/r+(k==='urgh'?.1:.7);(this.said=this.said||[]).push(k);return true},
 // ------------------------------------------------------------ hits
 tryHit(a,d,h){const D2=a.dir(d),l=Math.hypot(...D2),w=FWD(a.yaw);if(l>(h.reach||1.62)||(D2[0]*w[0]+D2[1]*w[1])/l<.45)return false;if(d.inv){if(d.s==='roll'&&d===H&&this.perfect<=0){this.perfect=.6;this.slow=.30;H.st=Math.min(100,H.st+25)}return d.s!=='roll'}
  const n=[D2[0]/l,D2[1]/l],at=[lerp(a.p[0],d.p[0],.62),lerp(a.p[1],d.p[1],.62),1.2*d.scale],df=FWD(d.yaw),front=-(n[0]*df[0]+n[1]*df[1])>.25;
  if(d.s==='block'&&front&&!h.unb&&!h.rip){if(d===H&&d.t<.20){this.parry(a,at,n);return true}
   d.st-=h.d*(h.brk?3.2:1.7);d.stW=.8;d.jolt=.2;d.hp=Math.max(1,d.hp-h.d*.12);d.push=[n[0]*2.4,n[1]*2.4];SND.clack(at);FX.sparks(at,10,[2.4,1.9,1.2],3);this.stop=.05;this.shake=Math.max(this.shake,.25);if(d===E){this.ai.blk++;if(d.st>0)this.say('vse')}if(d.st<=0){d.st=0;d.set('stagger',.08);d.hl=1.3;d.block=false;SND.parry(at);this.msg(d===H?'Guard broken':'Enemy guard broken','',.9)}return true}
  d.hp-=h.d;d.flash=.30;d.block=false;d.push=[n[0]*(h.big?4.5:2.6),n[1]*(h.big?4.5:2.6)];this.stop=h.rip?.14:h.big?.10:.06;this.shake=Math.max(this.shake,h.big?.8:.4);SND.hit(h,at,d===H);FX.chips(at,h.big?12:6,[.20,.03,.03]);FX.dust([d.p[0],d.p[1],0],h.big?8:3,.9);if(d===H){S.hurt=Math.min(1,.45+h.d*.025);this.combo=0}else{this.combo++;this.cT=2}
  if(h.big)SND.crowd(.22);
  if(d===E)this.say('urgh',d.hp<=0?{force:1,rate:.82}:{rate:.94+R()*.12});if(d.hp<=0){d.hp=0;d.landed=0;d.set('dead',.08);this.finish(d===E);return true}
  if(d===E&&this.phase===1&&d.hp<=d.max*.5){this.phase=2;this.ai.plan=null;this.ai.wait=1.4;d.set('stagger',.1);d.hl=1.2;this.msg('The storm is rising','He is faster now',2.6,'big');SND.warn();SND.crowd(.35);this.say('rev',{force:1});return true}
  if(h.kn){if(d===H)this.say('vstavej');d.landed=0;d.set('knock',.06);d.push=[n[0]*8,n[1]*8]}else if(d.s==='atk'&&d.m.armor&&!h.rip){}else{d.hc=R()<.5?'hitA':'hitB';d.hl=h.rip?.7:h.big?.5:d===E?.42:.34;d.set('hit',.05);if(d===E){d.streak++;this.ai.plan=null;this.ai.wait=Math.max(this.ai.wait,.2);if(!h.rip&&d.streak>=(this.phase===2?2:3)){d.streak=0;this.ai.wait=0;d.set('move',.1);if(R()<.5){const v=YAW(n[0],n[1])+(R()<.5?.7:-.7);d.set('roll',.06);d.ry=v;this.ai.plan=['ed']}else{this.ai.plan=null;d.attack('e2',.08);d.si=0;d.fr=2;d.t0=S.time}}}}return true},
 parry(a,at,n){SND.parry(at);FX.sparks(at,34,[3.4,2.6,1.4],5.5);this.stop=.12;this.slow=.45;this.shake=.7;a.set('stagger',.07);a.hl=1.75;a.push=[-n[0]*3,-n[1]*3];H.st=Math.min(100,H.st+30);this.ai.plan=null;this.ai.wait=.3;this.msg('Parried','Strike now',.9);H.set('move',.12);H.block=false},
 finish(win){this.won=win;this.over=0;this.mode='over';this.slow=1.6;$('hud').className='';SND.crowd(win?.6:.2);if(!win)SND.defeat();this.lost=win?0:S.time+1.1},
 // ------------------------------------------------------------ after a win: a quiet walk round the yard, then lights out
 walk(){this.ca+=.9+this.over*.16;this.cp=.17;this.mode='walk';this.wt=this.out=0;this.mlk=9;this.lk=0;H.free=true;H.st=100},
 leave(){if(this.mode==='walk'&&!this.out){this.out=1e-6;$('msg').className='';SND.fade(0,.7)}},
 menu(){if(document.pointerLockElement)document.exitPointerLock();H.reset(...START[0]);E.reset(...START[1]);parts.length=0;this.sceneOff();this.X=null;this.mode='menu';S.ents=[H,E];this.phase=1;this.out=0;S.fade=0;S.desat=S.hurt=0;S.cam.b=S.cam.q=null;$('hud').className='';$('menu').classList.add('on');SND.fade(.7,1)},
 look(x,y){if(this.mode!=='walk')return;this.ca-=x;this.cp=clamp(this.cp+y,-.12,.85);this.mlk=0},
 // ------------------------------------------------------------ player
 control(dt){const i=IN.read();if(this.auto&&this.mode==='fight')this.bot(i,dt);if(this.mode==='walk'){this.mlk+=dt;if(i.lx||i.ly)this.look(i.lx*2.4*dt,i.ly*1.6*dt);if(this.mlk>1)this.ca-=i.x*(i.run?.85:.5)*dt}const a=this.ca,f=[Math.cos(a),Math.sin(a)],r=[Math.sin(a),-Math.cos(a)];H.want=[f[0]*i.y+r[0]*i.x,f[1]*i.y+r[1]*i.x];const mv=Math.hypot(i.x,i.y)>.2;H.run=i.run&&mv&&H.s==='move';
  const free=H.s==='move'||H.s==='block',go=(k)=>{const m=MV[k];if(H.st<m.st*.35)return;H.st=Math.max(0,H.st-m.st);H.stW=.55;H.attack(k)};
  const light=()=>go(E.s==='stagger'&&H.dist(E)<2.6&&E.hp>0?'rip':'l1');
  if(i.light){if(free)light();else if(H.s==='atk'&&H.m.next)H.queue=()=>go(E.s==='stagger'&&E.t<E.hl-.3?'rip':H.m.next)}
  if(i.heavy){if(free)go('hv');else if(H.s==='atk')H.queue=()=>go('hv')}
  const roll=()=>{if(H.st<12)return;H.st=Math.max(0,H.st-24);H.stW=.5;const w=mv?H.want:[-f[0],-f[1]];H.set('roll',.06);H.ry=YAW(w[0],w[1]);SND.roll(H.p);FX.dust([...H.p,0],6,.9)};
  if(i.dodge){if(free||(H.s==='atk'&&(H.si>H.m.h[0].s||H.fr>H.m.h[0].b||H.t<.12)))roll();else if(H.s==='atk')H.queue=roll}
  if(i.block&&H.s==='move'&&H.st>3){H.set('block',.06);H.block=true}else if(H.s==='block')H.block=i.block},
 bot(i,dt){const d=H.dist(E),b=this.b||(this.b={c:0,r:0});i.x=i.y=0;i.light=i.heavy=i.dodge=i.block=false;b.c-=dt;if(E.s==='atk'){const h=E.m.h.find((h,n)=>!(E.hitSet>>n&1)),k=h&&h.s>=E.si;if(k){let t=0;for(let s=E.si;s<=h.s;s++){const q=E.m.s[s],a=s===E.si?E.fr:q.a,z=s===h.s?h.a:q.b;t+=Math.max(0,z-a)/30/q.r/(E.speed||1)}if(b.id!==E.mn+E.hitSet+E.t0){b.id=E.mn+E.hitSet+E.t0;b.r=R()}if(E.m.warn===1){if(t<.22&&d<3){i.dodge=true;i.x=1}}else if(b.r<.55){if(t<.12)i.block=true}else if(b.r<.85){if(t<.5)i.block=true}}return}if(E.s==='stagger'||b.c<0){if(d>1.7)i.y=1;else{i.light=true;if(b.c<-1.6)b.c=1}}else{i.x=.6;if(d>3.5)i.y=1}},
 // ------------------------------------------------------------ opponent
 think(dt){const A=this.ai,p2=this.phase===2,d=E.dist(H);E.speed=p2?1.2:1;E.block=false;E.want=[0,0];if(E.s==='block'){A.hold-=dt;E.block=A.hold>0;if(A.blk>=2){A.blk=0;E.block=false;A.plan=['e2'];A.wait=0}return}if(E.s!=='move')return;
  if(E.streak>=4||(E.streak>=3&&R()<.5)){E.streak=0;const v=E.dir(H),a=YAW(-v[0],-v[1])+(R()<.5?.6:-.6);E.set('roll',.07);E.ry=a;A.wait=.35;return}
  A.wait-=dt;A.sideT-=dt;if(A.sideT<0){A.side=R()<.5?-1:1;A.sideT=1+R()*1.8}
  // he watches the blade
  if(H.s==='atk'&&H.si===0&&H.t<.05&&d<2.6&&!A.seen){A.seen=1;if(R()<(p2?.55:.45)&&H.mn!=='rip'){E.set('block',.05);A.hold=.55+R()*.4;return}}if(H.s!=='atk')A.seen=0;
  const v=E.dir(H),l=Math.hypot(...v)||1,n=[v[0]/l,v[1]/l],s=[-n[1]*A.side,n[0]*A.side];
  if(A.wait>0||H.s==='knock'||H.s==='getup'){E.streak=Math.max(0,E.streak-dt*.8);const k=d>3.3?1:d<2.3?-.9:0;E.want=[s[0]*.75+n[0]*k,s[1]*.75+n[1]*k];E.slow=1.75;return}
  if(!A.plan){const q=R();A.plan=d>3.4?(q<.55?['ed']:['e1','e2']):q<.24?['eh']:q<.5?['e1']:q<.8?['e1','e2']:p2?['e1','e2','e3']:['e2'];if(p2&&R()<.25&&A.plan[0]!=='eh')A.plan.push('eh')}
  const k=A.plan[0];if(k!=='ed'&&d>(k==='eh'?2.5:1.95)){E.want=n;E.slow=p2?3.4:2.9;if((A.ch=(A.ch||0)+dt)>2.2){A.ch=0;A.plan=['ed']}return}
  A.ch=0;const next=()=>{const k=A.plan&&A.plan.shift();if(!k)return;E.attack(k,.12);E.t0=S.time;const m=MV[k];if(m.warn){SND.warn();E.warn=.5;E.warnC=m.warn}if(A.plan&&A.plan.length)E.queue=next;else{A.plan=null;A.wait=(p2?.30:.60)+R()*(p2?.55:.95)}};next()},
 // ------------------------------------------------------------ one tick
 tick(dt){if(this.mode==='scene')return this.play(dt);if(this.mode==='fight'){this.control(dt);this.think(dt)}else if(this.mode==='walk'&&!this.out)this.control(dt);else if(this.mode!=='menu'){H.want=[0,0];E.want=[0,0];H.block=E.block=false;H.run=false}
  if(E.warn>0){E.warn-=dt;const b=xf(E.B,BI.handR,E.blade[1]);if(R()<dt*50)FX.sparks(b,1,E.warnC===1?[4,.35,.15]:[3,2.4,1.4],1.2)}
  H.trailC=[1.1,.95,.70];E.trailC=E.m&&E.m.warn===1?[1.7,.22,.12]:[1.0,.82,.66];
  H.update(dt,E.s==='dead'?null:E,this);E.update(dt,H,this);this.perfect-=dt},
 frame(rd){if(this.mode==='pause'){return}
  let dt=rd;S.time+=rd;if(this.stop>0){this.stop-=rd;dt=0}else if(this.slow>0){this.slow-=rd;dt*=.28}
  this.storm=damp(this.storm,this.phase===2&&this.mode!=='menu'&&this.mode!=='walk'?1:0,.5,rd);S.storm=this.storm;FX.wind(this.storm);
  let n=Math.min(12,Math.max(1,Math.round(dt*120)));if(dt>0)for(let i=0;i<n;i++)this.tick(dt/n);FX.step(dt||rd*.15);
  S.hurt=Math.max(0,S.hurt-rd*1.7);this.shake=Math.max(0,this.shake-rd*3);this.cT=(this.cT||0)-rd;if(this.cT<0)this.combo=0;
  // crowd
  this.cheerT=Math.max(0,(this.cheerT||0)-rd);if(this.mode==='walk'){const a=this.wt;this.wt+=rd;if(a<4.6&&this.wt>=4.6){$('fell').className='';$('hud').className='on';this.msg('','WASD walk, Shift run, mouse turns the camera, Enter to leave',6)}if(this.wt>50)this.leave();if(this.out){this.out+=rd;if(this.out>2.6)this.menu()}}
  const cheer=this.mode==='over'?(this.won?1:.25):this.mode==='walk'&&this.wt<5?1:Math.min(1,this.cheerT*1.6)*.8;if(this.lost&&this.mode==='over'&&S.time>this.lost){this.lost=0;this.say('vse',{force:1})}if(this.subT&&S.time>this.subT){this.subT=0;$('sub').className=''}crowd.forEach((c,i)=>{c.t+=rd*(1+cheer*.6);if((i+(this.fc|0))%2&&c.done)return;c.done=1;sample(cP,c.clip,c.t,true);const hop=c.sit?0:Math.max(0,Math.sin(S.time*7+c.ph))*.12*cheer;solve(cP,[c.pos[0],c.pos[1],c.pos[2]+hop],c.yaw,c.s*D.chars[c.ch].scale,c.B);c.sway=[.05+.09*this.storm,0,0]});this.fc=(this.fc|0)+1;
  this.camera(rd);SND.tick(this.mode==='fight'?this.phase:0,this.storm)},
 camera(dt){const c=S.cam,mid=[(H.p[0]+E.p[0])/2,(H.p[1]+E.p[1])/2],t=S.time;let p,q,fov=.80,k=9;S.fade=damp(S.fade,this.out?0:1,this.out?2.2:3,dt);S.desat=0;
  const beh=()=>{const v=H.dir(E),d=Math.hypot(...v),a=Math.atan2(v[1],v[0]);if(d>.6)this.ca+=angd(this.ca,a)*(1-Math.exp(-5.5*dt));const f=[Math.cos(this.ca),Math.sin(this.ca)],r=[f[1],-f[0]],b=3.0+clamp(d-3,0,4)*.12;return[[H.p[0]-f[0]*b+r[0]*.95,H.p[1]-f[1]*b+r[1]*.95,1.72+H.z],[H.p[0]+f[0]*Math.min(d,5)*.55+r[0]*.30,H.p[1]+f[1]*Math.min(d,5)*.55+r[1]*.30,1.08+H.z]]};
  if(this.mode==='menu'){const a=t*.05-1.1;p=[Math.cos(a)*7.5,Math.sin(a)*7.5,1.5+.3*Math.sin(t*.2)];q=[Math.sin(a)*2.1,-Math.cos(a)*2.1,1.7];fov=.85}
  else if(this.mode==='scene'){let ct;[p,q,fov,ct]=this.sceneCam();k=ct?1e3:12}
  else if(this.mode==='intro'){this.it+=dt;const T=this.it;if(T<2.6){const u=ss(0,2.6,T);p=V.lerp([-10.5,-9.5,6.2],[-6,-8.5,2.6],u);q=V.lerp([0,3,3.4],[0,0,1.3],u);fov=.95}else if(T<4.95){if(!this.spoke&&T>2.75){this.spoke=true;this.say('konec',{force:1})}const u=(T-2.6)/2.35,f=FWD(E.yaw);const h=xf(E.B,BI.head,V.add(D.J[BI.head],[0,-.05,.07]));p=[h[0]+f[0]*1.35+.55-u*.35,h[1]+f[1]*1.35,h[2]-.10];q=[h[0]+.14,h[1],h[2]-.03];fov=.55}else{const b=beh();[p,q]=b;if(T>5.55)this.fight()}if(this.cut!==(T<2.6?0:T<4.95?1:2)){this.cut=T<2.6?0:T<4.95?1:2;k=1e3}}
  else if(this.mode==='over'){this.over+=dt;const L=this.won?E:H,W=this.won?H:E,a=this.ca+.9+this.over*.16;p=[mid[0]-Math.cos(a)*3.8,mid[1]-Math.sin(a)*3.8,.9+Math.min(this.over,4)*.22];q=[lerp(L.p[0],W.p[0],.55),lerp(L.p[1],W.p[1],.55),.85];k=2.2;if(this.won){if(this.over>1.3&&!$('fell').className){$('fell').className='on';SND.fallen()}if(this.over>2.6)this.walk()}else if(this.over>3.2&&!$('end').classList.contains('on')){$('et').textContent='YOU FELL';$('es').textContent='The sand will cover you. Try again.';$('end').classList.add('on')}if(!this.won)S.desat=Math.min(1,this.over*.4)}
  else if(this.mode==='walk'){const f=[Math.cos(this.ca),Math.sin(this.ca)],r=[f[1],-f[0]],n=Math.cos(this.cp),d=3.1;p=[H.p[0]-f[0]*n*d+r[0]*.28,H.p[1]-f[1]*n*d+r[1]*.28,1.22+H.z+Math.sin(this.cp)*d];q=[H.p[0]+r[0]*.28,H.p[1]+r[1]*.28,1.18+H.z];k=lerp(2.4,13,ss(0,1.6,this.wt))}
  else{[p,q]=beh();if(this.slow>0)fov=.72}
  const r=Math.hypot(p[0],p[1]);if(r>13.6){p[0]*=13.6/r;p[1]*=13.6/r}p[2]=Math.max(p[2],height(p[0],p[1])+.35);const e=1-Math.exp(-k*dt);c.b=c.b?V.lerp(c.b,p,e):p;c.q=c.q?V.lerp(c.q,q,Math.min(1,e*1.3)):q;c.fov=damp(c.fov,fov,k>100?1e3:6,dt);const s=this.shake**2*.09;c.p=V.add(c.b,[(R()-.5)*s,(R()-.5)*s,(R()-.5)*s]);c.t=V.add(c.q,[(R()-.5)*s,(R()-.5)*s,(R()-.5)*s])}};
const cP=newPose();
// ---------------------------------------------------------------- keys, mouse, pad
const IN={k:{},q:{},pb:[],read(){const k=this.k,q=this.q,o={lx:0,ly:0,x:(k.KeyD||k.ArrowRight?1:0)-(k.KeyA||k.ArrowLeft?1:0),y:(k.KeyW||k.ArrowUp?1:0)-(k.KeyS||k.ArrowDown?1:0),light:q.light,heavy:q.heavy,dodge:q.dodge,block:k.block||k.KeyL,run:k.ShiftLeft||k.ShiftRight};this.q={};const g=this.pad;if(g){const d=x=>Math.abs(x)>.2?x:0;o.x+=d(g.axes[0]);o.y-=d(g.axes[1]);o.lx=d(g.axes[2]||0);o.ly=d(g.axes[3]||0);o.block=o.block||g.buttons[4].pressed;o.run=o.run||g.buttons[6].pressed}return o},
 poll(){const g=[...(navigator.getGamepads?navigator.getGamepads():[])].find(Boolean);this.pad=g;if(!g)return;const e=i=>{const p=g.buttons[i]&&g.buttons[i].pressed,r=p&&!this.pb[i];this.pb[i]=p;return r};if(e(2)||e(5))this.q.light=1;if(e(3)||e(7))this.q.heavy=1;if(e(1))this.q.dodge=1;if(e(0)){if(G.mode==='scene')G.sceneEnd();else if(G.mode==='menu'||(G.mode==='over'&&G.over>3.2))begin();else this.q.dodge=1}if(e(9))G.mode==='walk'?G.leave():G.pause(G.mode==='fight')}};
const begin=()=>{try{SND.init();SND.ctx.resume()}catch(e){}G.mode==='menu'&&!G.auto?G.scene():G.start()};
addEventListener('keydown',e=>{if(e.repeat)return;IN.k[e.code]=1;if(e.code==='KeyJ')IN.q.light=1;if(e.code==='KeyK')IN.q.heavy=1;if(e.code==='Space'){IN.q.dodge=1;e.preventDefault()}if(e.code==='Escape')G.pause(G.mode==='fight');if(G.mode==='walk'){if(e.code==='Enter'){G.leave();return}lock()}if(e.code==='Enter'&&(G.mode==='menu'||(G.mode==='over'&&G.over>3.2)))begin();if(G.mode==='scene'&&G.T>.4&&(e.code==='Space'||e.code==='Enter')){G.sceneEnd();return}if(G.mode==='intro'&&G.it>.4&&(e.code==='Space'||e.code==='Enter'))G.it=Math.max(G.it,4.95)});
addEventListener('keyup',e=>{IN.k[e.code]=0});addEventListener('blur',()=>{IN.k={};if(!G.auto)G.pause(true)});
// the mouse turns the camera on the walk; it is caught on the first key or click so it cannot run off the window
const lock=()=>{if(!document.pointerLockElement&&!G.lk&&cv.requestPointerLock){G.lk=1;try{const r=cv.requestPointerLock();r&&r.catch&&r.catch(()=>{})}catch(e){}}};
addEventListener('mousemove',e=>G.look(clamp(e.movementX,-90,90)*.0026,clamp(e.movementY,-90,90)*.0020));
cv.addEventListener('mousedown',e=>{if(G.mode==='walk')lock();if(e.button===0)IN.q.light=1;if(e.button===1){IN.q.heavy=1;e.preventDefault()}if(e.button===2)IN.k.block=1});addEventListener('mouseup',e=>{if(e.button===2)IN.k.block=0});addEventListener('contextmenu',e=>e.preventDefault());
$('go').onclick=$('again').onclick=begin;$('res').onclick=()=>G.pause(false);
// ---------------------------------------------------------------- start
const b64=s=>Uint8Array.from(atob(s),c=>c.charCodeAt(0)).buffer;
(async()=>{await loadData(JSON.parse($('dj').textContent),b64($('db').textContent.trim()));$('db').textContent='';buildWorld();H=new Fighter('yska',...START[0],100);E=new Fighter('dromar',...START[1],190);E.tint=[.68,.67,.69];H.tint=[.96,.80,.70];S.ents=[H,E];$('load').remove();$('menu').classList.add('on');let last=performance.now(),acc=0,cnt=0;
 const loop=t=>{requestAnimationFrame(loop);const dt=Math.min(.05,(t-last)/1000);last=t;IN.poll();if(!window.__hold){G.frame(dt);render(S);HUD.draw(dt);acc+=dt;if(++cnt===90){if(acc/90>.024&&quality>.55)quality*=.85;cnt=acc=0}}};requestAnimationFrame(loop);
 window.__game={G,S,SND,REC,get H(){return H},get E(){return E},begin,step(n=1,d=1/60){for(let i=0;i<n;i++)G.frame(d);render(S);HUD.draw(d*n)}}})().catch(e=>{$('load').textContent='Error: '+e.message;console.error(e)});
