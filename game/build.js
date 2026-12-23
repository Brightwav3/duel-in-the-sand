// node game/build.js   -> game/index.html, one file that opens with a double-click
const fs=require('fs'),p=require('path'),d=__dirname,r=f=>fs.readFileSync(p.join(d,f),'utf8');
const js=['engine','world','fight','hud','main'].map(f=>r(`src/${f}.js`).replace('"use strict";\n','')).join('\n');new Function(js.replace(/^/,'return;'));
const put=(s,k,v)=>s.split(k).join(v);let h=r('src/page.html');const J=JSON.parse(r('build/data.json')),B=[fs.readFileSync(p.join(d,'build/data.bin'))];let at=B[0].length;J.env={};
// photographic surfaces (Poly Haven, CC0): cliff, carved stone, ground, big cracks
for(const m of'dn')J.env[m]=['cliff_side','sandstone_blocks_04','gravelly_sand','marble_cliff_03','sandstone_cracks'].map(n=>{const f=fs.readFileSync(p.join(d,`build/env/${n}_${m}.jpg`)),pad=Buffer.alloc((4-at%4)%4);B.push(pad,f);at+=pad.length;const o=[at,f.length];at+=f.length;return o});
// recorded sounds: five lines of the opponent, the cheering crowd, the rest from ElevenLabs Sound Effects
J.snd={};for(const n of fs.readdirSync(p.join(d,'build/snd')).filter(f=>f.endsWith('.mp3')).map(f=>f.slice(0,-4)).sort()){const f=fs.readFileSync(p.join(d,`build/snd/${n}.mp3`));B.push(f);J.snd[n]=[at,f.length];at+=f.length}
h=put(h,'/*JSON*/',JSON.stringify(J));h=put(h,'/*BIN*/',Buffer.concat(B).toString('base64'));h=put(h,'/*JS*/','"use strict";\n'+js);
fs.writeFileSync(p.join(d,'index.html'),h);console.log('game/index.html',Math.round(h.length/1024),'kB');
