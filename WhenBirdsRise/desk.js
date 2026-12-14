/* Offline, sample-aligned Web Audio performance. Every part uses the same clock. */
const $=s=>document.getElementById(s);
const f=(n,a,b)=>Math.max(a,Math.min(n,b));
const {tracks,cues,bars,chunk,sr,duration:T}=score, count=Math.ceil(T/chunk);
const timecode=t=>String(Math.floor(t/60)).padStart(2,'0')+':'+String(Math.floor(t%60)).padStart(2,'0');
const sectionAt=t=>Math.max(0,cues.findLastIndex(s=>t>=s.t-.000025));
const tint=['#79e1cf','#79e1cf','#efc477','#f6a790','#fab19a','#fab19a','#fab19a','#fab19a','#ffca71','#efc477','#8acddd','#8acddd','#8acddd','#8acddd','#8acddd','#9cb8b6'];
const groups={all:[],winds:[0,1],bow:[3,4,5,6,7],lights:[2,9],beat:[10,11,12,13,14]};
const order=[0,1,8,2,9,4,5,6,3,7,10,11,12,13,14,15];
const decode=b64=>typeof Uint8Array.fromBase64==='function'?Uint8Array.fromBase64(b64):slowDecode(b64);
function slowDecode(b64){
 const raw=atob(b64),a=new Uint8Array(raw.length);
 for(let i=0;i<a.length;i++)a[i]=raw.charCodeAt(i);
 return a;
}
let context, gains, master, playing=false, loading=false, held=0, epoch=0, anchor=0, blockIndex=0, lastFrame=0;
const cache=new Map(),requests=new Map(),active=new Set();
const solos=new Set(),mutes=new Set();
const audible=i=>!mutes.has(i)&&(!solos.size||solos.has(i));
const position=()=>playing?f(context.currentTime-anchor,held,T):held;
function state(label,error=false){
 $('state').textContent=label;
 $('state').style.display=label?'block':'none';
 $('state').classList.toggle('bad',error);
}
function resume(){
 if(!context){
    context=new AudioContext({sampleRate:sr,latencyHint:'interactive'});
    master=context.createGain();
    master.connect(context.destination);
    if(context.sampleRate!==sr)throw new Error('48 kHz Web Audio unavailable');
    gains=tracks.map((_,i)=>{
       const g=context.createGain();g.gain.value=audible(i)?1:0;g.connect(master);return g;
    });
 }
 return context.resume();
}
function load(i){
 if(i>=count)return Promise.resolve(null);
 if(cache.has(i))return cache.get(i);
 const promise=new Promise((resolve,reject)=>{
    const file=document.createElement('script');
    requests.set(i,{resolve,reject});
    file.src='audio/'+String(i).padStart(2,'0')+'.js';
    file.onerror=()=>{file.remove();requests.delete(i);cache.delete(i);reject(new Error('Audio block missing '+i))};
    file.onload=()=>file.remove();
    document.head.appendChild(file);
 });
 cache.set(i,promise);return promise;
}
window.concertBlock=async(i,packed)=>{
 const p=requests.get(i);
 if(!p)return;
 requests.delete(i);
 try{
   const n=Math.min(sr*chunk,Math.round(T*sr)-i*sr*chunk);
   const parts=await Promise.all(packed.map(async str=>{
     if(str===null)return null;
     const b=await context.decodeAudioData(decode(str).buffer);
     if(b.length!==n||b.numberOfChannels!==2||b.sampleRate!==sr)throw new Error('Unequal track duration '+i);
     return b;
   }));
   p.resolve(parts);
 }catch(e){cache.delete(i);p.reject(e)}
};
function schedule(idx,parts,offset=0){
 if(!parts)return;
 const at=anchor+idx*chunk+offset;
 if(at<context.currentTime-.05)throw new Error('Scheduling deadline missed');
 for(let j=0;j<parts.length;j++){
   if(!parts[j])continue;
   const voice=context.createBufferSource();
   voice.buffer=parts[j];voice.connect(gains[j]);
   active.add(voice);
   voice.onended=()=>{active.delete(voice);voice.disconnect()};
   voice.start(at,offset);
 }
}
function clearVoices(){
 if(!context)return;
 const now=context.currentTime;
 master.gain.cancelScheduledValues(now);master.gain.setValueAtTime(master.gain.value,now);
 master.gain.linearRampToValueAtTime(0,now+.012);
 for(const voice of active){voice.stop(now+.014)}
 active.clear();
}
function showPause(){
 const run=playing||loading;
 $('play').setAttribute('aria-label',run?'暂停':'播放');
 $('symbol').setAttribute('d',run?'M5 4h5v16H5zM14 4h5v16h-5z':'M6 3 21 12 6 21Z');
}
function stop(t=position()){
 held=f(t,0,T);epoch++;loading=playing=false;
 clearVoices();showPause();state('');draw(held);
}
function failed(e){
 stop();console.error(e);
 state('音频未能载入。请确认本页与 audio 文件夹放在一起，并在新版 Chrome 或 Edge 中打开。',true);
}
async function start(at=position()){
 stop(at>=T-.0001?0:at);
 const token=epoch;
 loading=true;showPause();
 const first=Math.floor(held/chunk);
 blockIndex=first;
 const notify=setTimeout(()=>{if(token===epoch&&loading)state('正在读取本地分轨…')},200);
 try{
   await resume();if(token!==epoch)return;
   const a=await load(first);
   if(token!==epoch)return;
   if((first+1)*chunk-held<1&&first+1<count)await load(first+1);
   if(token!==epoch)return;
   const at=Math.ceil((context.currentTime+.084)*sr)/sr;
   anchor=at-held;
   master.gain.setValueAtTime(0,at);
   master.gain.linearRampToValueAtTime(1,at+.012);
   schedule(first,a,held-first*chunk);
   blockIndex=first+1;playing=true;loading=false;showPause();state('');
   queue(token);
 }catch(e){if(token===epoch)failed(e)}
 finally{clearTimeout(notify)}
}
async function queue(token){
 try{
   while(token===epoch&&playing){
     const curr=Math.floor(position()/chunk);
     for(const k of cache.keys())if((k<curr-1||k>curr+3)&&!requests.has(k))cache.delete(k);
     if(blockIndex>=count||blockIndex>curr+2)break;
     const n=blockIndex, data=await load(n);
     if(token!==epoch||!playing)return;
     schedule(n,data);blockIndex++;
   }
   if(playing&&token===epoch&&blockIndex<count)setTimeout(()=>queue(token),280);
 }catch(e){if(token===epoch)failed(e)}
}
function playPause(){if(playing||loading)stop();else start()}
function seek(t){t=f(Math.round(t*sr)/sr,0,T);if((playing||loading)&&t<T)start(t);else stop(t)}
function moveTo(i){
 const idx=f(i,0,cues.length-1);
 seek(idx?cues[idx].t:0);
}
function updateMix(){
 const now=context?context.currentTime:0;
 const n=tracks.filter((_,i)=>audible(i)).length;
 tracks.forEach((row,i)=>{
    const on=audible(i);
    row.ui.solo.setAttribute('aria-pressed',solos.has(i));
    row.ui.mute.setAttribute('aria-pressed',mutes.has(i));
    row.ui.div.classList.toggle('off',!on);
    if(gains){
        const p=gains[i].gain;
        p.cancelScheduledValues(now);p.setValueAtTime(p.value,now);
        p.linearRampToValueAtTime(on?1:0,now+.025);
    }
 });
 $('mixinfo').textContent=n===16?'全部开启':solos.size?'独奏中 · '+n+' 条':'已开启 '+n+' / 16';
 for(const b of $('presets').querySelectorAll('button')){
   if(!b.dataset.group)continue;
   const set=groups[b.dataset.group];
   const press=!mutes.size&&set.length===solos.size&&set.every(i=>solos.has(i));
   b.setAttribute('aria-pressed',press);b.classList.toggle('on',press);
 }
 draw(position());
}
function solo(i){
 if(solos.has(i))solos.delete(i);else{mutes.delete(i);solos.add(i)}
 updateMix();
}
function mute(i){
 if(mutes.has(i))mutes.delete(i);else{solos.delete(i);mutes.add(i)}
 updateMix();
}
function preset(k){
 solos.clear();mutes.clear();
 groups[k].forEach(i=>solos.add(i));updateMix();
}
function markup(){
 for(let i=0;i<cues.length;i++){
    const c=cues[i], t=timecode(i?Math.round(c.t):0);
    const el=document.createElement('button');
    el.innerHTML=c.name+'<span>'+t+'</span>';
    el.title=c.lead;el.onclick=()=>moveTo(i);
    $('chapters').appendChild(el);
    $('mobile').add(new Option(t+'　'+c.name,i));
 }
 $('mobile').onchange=e=>moveTo(Number(e.target.value));
 order.forEach((i,k)=>{
   const track=tracks[i], div=document.createElement('div');
   div.className='row'+(k%2?' bg':'')+([2,3,5,10,15].includes(k)?' group':'');
   div.style.setProperty('--tint',tint[i]);
   div.innerHTML='<button class="name"><i></i>'+track.name+'</button>'+
     '<button class="switch solo">独</button><button class="switch mute">静</button>'+
     '<span class="note"></span><div></div><div class="meter"><b></b></div>';
   $('rows').appendChild(div);
   const [label,sb,mb,detail]=div.children;
   sb.title='独奏 · '+track.name;sb.setAttribute('aria-label',sb.title);
   mb.title='静音 · '+track.name;mb.setAttribute('aria-label',mb.title);
   if(track.notes.length){
     label.title=track.en+' · 跳到下次起音';
     label.onclick=()=>{
       const point=position();
       const ev=track.notes.find(n=>n[0]>point+.23)||track.notes[0];
       seek(ev[0]-.14);
     };
   }else{label.title='所有乐器的共用回声';label.disabled=true}
   sb.onclick=()=>solo(i);mb.onclick=()=>mute(i);
   track.ui={div,label,solo:sb,mute:mb,detail,level:div.querySelector('b')};
   track.amp=decode(track.level);
   const notes=track.notes.map(n=>n[2]);
   track.bottom=notes.length?Math.min(...notes):0;
   track.top=notes.length?Math.max(...notes):0;
 });
 for(const b of $('presets').querySelectorAll('button[data-group]'))b.onclick=()=>preset(b.dataset.group);
 $('reset').onclick=()=>preset('all');
 $('play').onclick=playPause;
 $('prev').onclick=()=>moveTo(sectionAt(position())-1);
 $('next').onclick=()=>moveTo(sectionAt(position())+1);
 $('why').onclick=()=>{
    const visible=$('why').getAttribute('aria-expanded')==='true';
    $('why').setAttribute('aria-expanded',!visible);
    $('meta').style.display=visible?'none':'block';
 };
}

function surface(id){
 const cv=$(id),r=cv.getBoundingClientRect();
 const dpr=Math.min(2,window.devicePixelRatio||1);
 const w=Math.round(r.width*dpr),h=Math.round(r.height*dpr);
 if(cv.width!==w||cv.height!==h){cv.width=w;cv.height=h}
 const g=cv.getContext('2d');g.setTransform(dpr,0,0,dpr,0,0);
 g.clearRect(0,0,r.width,r.height);
 return [g,r.width,r.height];
}
function overview(t){
 const [g,w,h]=surface('wave');
 const k=f(t/T,0,1),peak=score.env;
 const m=Math.ceil(w/2.7);
 for(let j=0;j<m;j++){
   const i=Math.floor(j*peak.length/m);
   let a=0;
   for(let p=i;p<Math.ceil((j+1)*peak.length/m);p++)a=Math.max(a,peak[p]||0);
   const height=1.3+h*.89*a;
   g.fillStyle=j/m<=k?'#ffcb77':'#87b8abbb';
   g.fillRect(j*w/m,h/2-height/2,Math.max(1,w/m-1.2),height);
 }
 g.fillStyle='#f4dcaac9';
 for(const c of cues)g.fillRect(w*c.t/T,0,1,4);
 g.fillStyle='#ffe8ac';g.fillRect(f(w*k,0,w-1.5),1,1.5,h-2);
}
function roll(t){
 const [g,w,h]=surface('staff'),rh=h/16;
 const px=Math.min(110,Math.max(30,w/10.8)),cursor=Math.round(w*.27)+.5;
 const left=t-cursor/px,right=left+w/px;
 const pos=sec=>cursor+(sec-t)*px;
 g.fillStyle='#020f132b';g.fillRect(0,0,cursor,h);
 for(let i=0;i<bars.length;i++){
   const x=pos(bars[i]);
   if(x<0||x>w)continue;
   g.fillStyle='rgba(163,218,192,.18)';g.fillRect(x,0,1,h);
 }
 order.forEach((i,row)=>{
    const q=tracks[i],ui=q.ui,y=(row+.5)*rh, open=audible(i);
    const level=open?(q.amp[Math.floor(t*30)]||0)/255:0;
    ui.level.style.transform='scaleX('+level+')';
    g.globalAlpha=open?1:.20;
    g.fillStyle=tint[i];
    let pitch='',live=false;
    if(i===15){
        for(let j=Math.max(0,Math.ceil(left*30));j<Math.min(q.amp.length,Math.ceil(right*30));j++){
           const v=q.amp[j]/255*rh*.9;
           g.globalAlpha=(open?.58:.14)*(j/30<t?.64:1);
           g.fillRect(pos(j/30),y-v/2,px/30+.35,v);
        }
    }else{
        for(const [on,gate,m,v,txt] of q.notes){
           if(on>right)break;
           if(on+gate<left)continue;
           const dy=txt&&q.top!==q.bottom?rh*.51*(.5-(m-q.bottom)/(q.top-q.bottom)):0;
           const hot=t>=on&&t<on+gate;
           if(hot){live=true;pitch=txt}
           const b=Math.max(2,f(gate*px-1,1,600));
           const a=f((v-15)*.0047+.34,.32,.88);
           const hh=hot?Math.min(rh*.28,8):Math.min(rh*.22,6);
           const x=pos(on);
           g.globalAlpha=(open?1:.25)*(hot?1:on<t?a*.49:a);
           g.fillStyle=hot?'#fff0cb':tint[i];
           g.beginPath();g.roundRect(x,y+dy-hh/2,b,hh,Math.min(hh*.4,b*.48));g.fill();
           if(hot&&open){
              g.globalAlpha=.22;g.fillStyle=tint[i];
              g.beginPath();g.roundRect(x-2,y+dy-hh*.5-2,b+4,hh+4,3);g.fill();
           }
        }
    }
    ui.label.classList.toggle('active',open&&(live||level>.25));
    if(ui.detail.textContent!==pitch)ui.detail.textContent=pitch;
    g.globalAlpha=1;
 });
 const gr=g.createLinearGradient(cursor-10,0,cursor+10,0);
 gr.addColorStop(0,'#feca7c00');gr.addColorStop(.5,'#fecd842a');gr.addColorStop(1,'#fecd8400');
 g.fillStyle=gr;g.fillRect(cursor-10,0,20,h);
 g.fillStyle='#ffd492e8';g.fillRect(cursor-.5,0,1.1,h);
 g.beginPath();g.moveTo(cursor-4,0);g.lineTo(cursor+4,0);g.lineTo(cursor,5);g.fill();
}
let last=-1,drag=false;
function checkEntrance(t){
 const skip=$('entrance');
 if(!solos.size||solos.has(15)){skip.hidden=true;return}
 let next=Infinity, first=Infinity;
 for(const i of solos){
   const row=tracks[i];
   if(row.amp[Math.floor(t*30)]>15){skip.hidden=true;return}
   first=Math.min(first,row.notes[0][0]);
   const e=row.notes.find(n=>n[0]+n[1]>=t);
   if(e)next=Math.min(next,e[0]);
 }
 if(next-t<1.75){skip.hidden=true;return}
 const when=isFinite(next)?next:first;
 skip.textContent=(isFinite(next)?'跳到入场 ':'返回首句 ')+timecode(when);
 skip.onclick=()=>seek(when-.16);
 skip.hidden=false;
}
function draw(t){
 checkEntrance(t);
 const ix=sectionAt(t),c=cues[ix];
 if(ix!==last){
   if(last>=0)$('chapters').children[last].classList.remove('active');
   $('chapters').children[ix].classList.add('active');
   $('mobile').value=ix;last=ix;
   $('caption').textContent=c.idea;$('section').textContent=c.name;
 }
 const bar=Math.max(1,bars.findLastIndex(s=>s<=t+.000025)+1);
 $('metric').textContent='第 '+bar+' 小节　'+c.signature;
 $('pos').textContent=timecode(t);
 if(!drag)$('scrub').value=t;
 overview(t);roll(t);
}
function loop(now){
 if(playing&&!drag&&now-lastFrame>21){
   const t=position();
   if(t>=T)stop(T);else draw(t);
   lastFrame=now;
 }
 requestAnimationFrame(loop);
}
const scrub=$('scrub');
scrub.max=T;
scrub.oninput=()=>{drag=true;draw(+scrub.value)};
scrub.onchange=()=>{drag=false;seek(+scrub.value)};
scrub.onblur=()=>{if(drag){drag=false;seek(+scrub.value)}};
scrub.onpointercancel=()=>{drag=false;draw(position())};
window.addEventListener('resize',()=>draw(position()));
window.addEventListener('keydown',ev=>{
 if(ev.altKey||ev.metaKey||ev.ctrlKey||ev.target.tagName==='SELECT')return;
 if(ev.code==='Space'){ev.preventDefault();if(!ev.repeat)playPause()}
 else if(ev.key==='ArrowLeft'||ev.key==='ArrowRight'){ev.preventDefault();seek(position()+(ev.key==='ArrowLeft'?-5:5))}
 else if(ev.key==='Escape')preset('all');
 else if(ev.key==='Home'){ev.preventDefault();seek(0)}
});
markup();updateMix();requestAnimationFrame(loop);
