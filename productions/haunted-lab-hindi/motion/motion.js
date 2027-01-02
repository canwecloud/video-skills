/* Haunted lab: one paused master timeline. window.MO = {init, seek, accents}. All times come from timeline.json words. */
const Y="#FFD02E",C="#5FE9FF",R="#FF5A45",G="#59F08C",O="#FF9D5C",ST="#D5E2EE",HOSE="#8BF29A";
const $=(s,r=document)=>r.querySelector(s),$$=(s,r=document)=>[...r.querySelectorAll(s)],clamp=(x,a,b)=>Math.max(a,Math.min(b,x));
gsap.config({force3D:false}); gsap.defaults({ease:"expo.out",overwrite:false});
let TL,AN,AFPS,CUT,tl,ACC=[],LAB=[],METER,live=[];
const seg=i=>TL.segs[i-1],W=(i,w,n=0)=>seg(i).words.filter(x=>x[0].startsWith(w))[n][1];
const acc=(t,type,note)=>ACC.push({t:+t.toFixed(3),type,note});

/* ---------- building blocks ---------- */
function el(html,cls,parent="#hud",css={}){const d=document.createElement("div");d.className="x "+cls;d.innerHTML=html;Object.assign(d.style,css);$(parent).append(d);live.push(d);return d}
const show=(e,a,b)=>{tl.set(e,{display:"block"},a);if(b!=null)tl.set(e,{display:"none"},b);return e};
/* words("ये Reel *पहुँची कैसे?*") : *..* = accent class; splits on spaces only, so Devanagari clusters always stay whole */
/* the space lives inside the word span: GSAP re-inserts hidden nodes while measuring, which would shuffle loose text nodes */
const words=(s,k="y")=>{let on=false;const o=[];s.split(/(\*)/).forEach(p=>{if(p=="*")return on=!on;p.split(/(?<= )/).forEach(w=>{if(w==" "&&o.length)o[o.length-1][0]+=" ";else if(w)o.push([w,on])})});return o.map(([w,c])=>`<span class="w ${c?k:""}">${w}</span>`).join("")};
/* headline: lines=[[text,size,class,accentClass]] ; masked in, masked out */
function head(lines,top,a,b,o={}){
  const h=el(lines.map(([s,z,c="",k])=>`<div class="ln sh ${c}" style="font-size:${z}px">${words(s,k)}</div>`).join(""),"h","#hud",{top:top+"px"});
  h.style.display="block";$$(".ln",h).forEach((l,i)=>{const w=l.offsetWidth;if(w>970)l.style.fontSize=lines[i][1]*970/w+"px"});h.style.display="";
  show(h,a,b);
  $$(".ln",h).forEach((l,i)=>{const w=$$(".w",l),t=a+i*.09+(o.at&&o.at[i]||0);
    if(!o.vis){gsap.set(w,{yPercent:118,rotation:3});tl.to(w,{yPercent:0,rotation:0,duration:.62,stagger:.055},t);tl.to(l,{clipPath:"inset(-60px -80px -60px -80px)",duration:.25,ease:"none"},t+.34)}
    else gsap.set(l,{clipPath:"inset(-60px -80px -60px -80px)"});
    if(b!=null&&!o.stay){tl.to(l,{clipPath:"inset(0px -80px -60px -80px)",duration:.07,ease:"none"},b-.3+i*.03);tl.to(w,{yPercent:-118,duration:.24,ease:"power3.in",stagger:.012},b-.29+i*.03)}});
  return h}
/* rolling digits; returns html, call roll() after insertion */
const odo=s=>`<span class=odo>${[...s].map(ch=>/\d/.test(ch)?`<span class=col data-d=${ch}><b>${ch}</b><span class=reel></span></span>`:`<span class="w sep">${ch}</span>`).join("")}</span>`;
function roll(h,a,d,o={}){const cs=$$(".col",h),od=$$(".odo",h);cs.forEach((c,i)=>{const D=+c.dataset.d,n=(o.turns||1)*10+D+(o.fromRight?(cs.length-1-i):i)*0+(D==0&&i?10*Math.min(i,2):0),r=$(".reel",c);
    r.innerHTML=[...Array(n+1).keys()].map(j=>`<i style="top:${-j*1.1}em">${j%10}</i>`).join("");
    gsap.set(r,{y:0});const H=c.getBoundingClientRect().height||0;c._n=n;
    tl.to(r,{y:()=>n*c.offsetHeight,duration:d+i*.06,ease:o.ease||"expo.out"},a);
    const last=a+d+i*.06-.12;tl.to($$("i",r).slice(0,-1),{opacity:0,duration:.1,ease:"none"},last)});
  gsap.set(od,{"--k":1});tl.to(od,{"--k":0,duration:.25,ease:"none"},a+d+cs.length*.06-.05)}
const line=(d,col,w=6,extra="")=>`<path d="${d}" pathLength=1 fill=none stroke="${col}" stroke-width=${w} stroke-linecap=round stroke-dasharray="1 1.1" stroke-dashoffset=1.02 ${extra} />`;
const draw=(p,a,d=.5,e="power3.inOut")=>tl.to(p,{attr:{"stroke-dashoffset":0},duration:d,ease:e},a);
function strike(h,t){const w=$(".w",h),s=document.createElement("span");s.style.cssText=`position:absolute;left:-.16em;right:-.16em;top:50%;height:.105em;border-radius:1em;background:${R};transform-origin:0 50%;box-shadow:0 2px 12px #0008`;w.style.position="relative";w.append(s);
  gsap.set(s,{scaleX:0,rotation:-2.5});tl.to(s,{scaleX:1,duration:.26,ease:"power4.inOut"},t);
  tl.to(w,{color:"#aebccb",duration:.2,ease:"none"},t+.1);tl.to(w,{keyframes:[{x:-9,duration:.05},{x:7,duration:.06},{x:-3,duration:.06},{x:0,duration:.08}],ease:"power1.inOut"},t+.16);acc(t+.05,"strike",w.textContent)}

/* ---------- anchored labels ---------- */
function anchor(key,t){const A=AN[key];if(!A)return null;const f=t*AFPS,i=Math.floor(f),p=A[i]||A[i+1]||A[i-1],q=A[i+1]||p;if(!p)return null;const u=A[i]&&A[i+1]?f-i:0;return[(p[0]+(q[0]-p[0])*u)*1080,(1-(p[1]+(q[1]-p[1])*u))*1920]}
/* o: a,b window · side "l"/"r" = which side of the anchor the card sits · dx,dy offset, or x,y fixed slot (x = inner edge) · follow = card moves with the anchor */
function label(key,title,sub,col,o){
  const p=anchor(key,clamp(o.ref??o.a+1,o.a,o.b-.05))||o.def,has=!!anchor(key,o.a+.1); if(!p)return;
  const side=o.side||(p[0]<540?"r":"l"),card=el(`<div class=ln style="clip-path:none;margin:0"><div class=t>${title}</div>${sub?`<div class=s>${sub}</div>`:""}</div>`,"card "+(o.vert?"vt":side=="l"?"rt":""),"#hud",{});card.style.setProperty("--a",col);
  card.style.display="block";const w=card.offsetWidth,h=card.offsetHeight;card.style.display="";
  const place=q=>{let x=o.x??q[0]+(side=="r"?1:-1)*(o.dx??120),y=o.y??q[1]+(o.dy??-120);let L=o.vert?q[0]-w/2:side=="r"?x:x-w,T=y-h/2;T=clamp(T,o.minY??500,1335-h);L=clamp(L,60,(T+h>1100?960:1020)-w);return[L,T]};
  const [L,T]=place(p);Object.assign(card.style,{left:L+"px",top:T+"px"});
  const g=document.createElementNS("http://www.w3.org/2000/svg","g");g.style.display="none";g.innerHTML=line("",'#021022',9,'class=l1 stroke-opacity=.5')+line("",col,4,"class=l2")+`<circle class=ring r=12 fill=none stroke="${col}" stroke-width=3 /><circle class=dot r=10 fill="${col}" stroke="#021022" stroke-opacity=.65 stroke-width=4 />`;$("#lead").append(g);
  const s={k:0,d:0,o:1};LAB.push({key,s,g,card,side,w,h,L,T,place,o});
  tl.set(g,{display:has?"inline":"none"},o.a);tl.set(g,{display:"none"},o.b);show(card,o.a,o.b);
  tl.to(s,{d:1,duration:.4,ease:"back.out(2.4)"},o.a);tl.to(s,{k:1,duration:.42,ease:"power3.inOut"},o.a+.04);
  const hid=o.vert?"inset(-10px -40px 100% -40px)":side=="r"?"inset(-40px 100% -40px -10px)":"inset(-40px -10px -40px 100%)";gsap.set(card,{clipPath:hid});tl.to(card,{clipPath:"inset(-40px -40px -40px -40px)",duration:.55},o.a+.3);
  const tx=$$(".t,.s",card);gsap.set(tx,{x:o.vert?0:side=="r"?-34:34,opacity:0});tl.to(tx,{x:0,opacity:1,duration:.5,stagger:.07},o.a+.34);
  tl.to(card,{opacity:0,duration:.2,ease:"power2.in"},o.b-.22);tl.to(s,{o:0,duration:.2,ease:"power2.in"},o.b-.22);
  acc(o.a+.05,"label",title.replace(/<.*?>/g,""));return{card,s}}
function frameLabels(t){for(const l of LAB){if(l.g.style.display=="none")continue;const p=anchor(l.key,t);if(!p){l.g.style.opacity=0;continue}
  let{L,T}=l;if(l.o.follow){[L,T]=l.place(p);l.card.style.left=L.toFixed(2)+"px";l.card.style.top=T.toFixed(2)+"px"}
  const m=Math.min(p[0],1080-p[0],p[1],1340-p[1]);l.g.style.opacity=(l.s.o*clamp((m+4)/26,0,1)).toFixed(3);
  const ex=l.side=="r"?L-3:L+l.w+3,ey=T+l.h/2,dir=ex>p[0]?1:-1,run=Math.min(46,Math.abs(ex-p[0])*.4),d=l.o.vert?`M${p[0].toFixed(1)} ${p[1].toFixed(1)}V${(ey>p[1]?T-1:T+l.h+1).toFixed(1)}`:`M${p[0].toFixed(1)} ${p[1].toFixed(1)}L${(ex-dir*run).toFixed(1)} ${ey.toFixed(1)}H${ex.toFixed(1)}`;
  for(const q of $$("path",l.g)){q.setAttribute("d",d);q.setAttribute("stroke-dashoffset",(1.02*(1-l.s.k)).toFixed(4))}
  const ph=((t-l.o.a)/1.5)%1,ring=$(".ring",l.g),dot=$(".dot",l.g);for(const c of[ring,dot]){c.setAttribute("cx",p[0].toFixed(1));c.setAttribute("cy",p[1].toFixed(1))}
  dot.setAttribute("r",(10*Math.max(0,l.s.d)).toFixed(2));ring.setAttribute("r",(10+26*(1-(1-ph)**3)).toFixed(1));ring.setAttribute("opacity",((1-ph)*.85*Math.min(1,l.s.k)).toFixed(3))}}

/* ---------- captions ---------- */
const REP=[[["उन्नीस","hertz."],"19 Hz"],[["दो","हज़ार","छब्बीस"],"2026"],[["CanWe","dot","space."],"@canwe.space"]];
  const KEY=/अकेला|कोई|सच्ची|Vic|Tandy|पसीना|grey|साया|नहीं|तलवार|काँपने|भूत|पंखा|कान|19|infrasound|गायब|2026|stress|साबित|follow|@canwe|बंद|तो\?/;
function captions(){const CH=[];
  for(const s of TL.segs){let ws=[];for(let i=0;i<s.words.length;){const hit=REP.find(([k])=>k.every((w,j)=>s.words[i+j]&&s.words[i+j][0].startsWith(w)));if(hit){const e=s.words[i+hit[0].length-1];ws.push([hit[1]+(/[,.।!?]$/.test(e[0])&&!e[0].startsWith("space")?e[0].slice(-1):""),s.words[i][1],e[2]]);i+=hit[0].length}else ws.push(s.words[i++])}
    let cur=[],L=[];for(const w of ws){cur.push(w);const n=cur.map(x=>x[0]).join(" ").length;if(/[,.।!?…]$/.test(w[0])||n>=17||cur.length>=4){L.push(cur);cur=[]}}if(cur.length)L.push(cur);
    for(let i=L.length-1;i>0;i--)if(L[i].length==1&&L[i-1].length<4&&!/[।!?…]$/.test(L[i-1].at(-1)[0])){L[i-1].push(...L[i]);L.splice(i,1)}
    L.forEach((c,i)=>CH.push({w:c,a:c[0][1]-.07,b:L[i+1]?Math.min(L[i+1][0][1]-.07,c.at(-1)[2]+.45):s.end+.15}))}
  for(const c of CH){const e=el(`<div class=in>${c.w.map(w=>`<span class=w>${w[0].replace(/\.\.\.$/,"").replace(/[,.]$/,"")}</span>`).join("")}</div>`,"cap","#cap"),n=$(".in",e);
    e.style.display="block";for(let z=74;z>62&&n.offsetHeight>z*1.6;z-=2)n.style.fontSize=z-2+"px";if(n.offsetHeight>62*1.6)n.style.fontSize="70px";e.style.display="";show(e,c.a,c.b);
    gsap.set(n,{xPercent:-50,yPercent:-50,x:0,y:16,opacity:0});tl.to(n,{y:0,opacity:1,duration:.2,ease:"power3.out"},c.a);tl.to(n,{opacity:0,duration:.07,ease:"none"},c.b-.07);
    $$(".w",n).forEach((w,i)=>{const k=KEY.test(c.w[i][0]),t=c.w[i][1]-.05;gsap.set(w,{opacity:.58});
      tl.to(w,{opacity:1,color:k?Y:"#fff",duration:.06,ease:"none"},t);tl.to(w,{scale:k?1.1:1.07,y:-4,duration:.11,ease:"back.out(2)"},t);tl.to(w,{scale:1,y:0,duration:.26,ease:"power2.out"},t+.12)})}}

/* ---------- transitions: soft light band + hairline across the cut ---------- */
function sweep(t,dir=1){const e=el(`<div style="position:absolute;inset:0;background:linear-gradient(90deg,#5fe9ff00,#5fe9ff2e 45%,#ffffff66 50%,#5fe9ff2e 55%,#5fe9ff00)"></div><div style="position:absolute;left:50%;top:0;bottom:0;width:3px;margin-left:-1px;background:linear-gradient(#fff0,#fff 25%,#fff 75%,#fff0)"></div>`,"","#fx",{left:"-260px",top:"-100px",width:"520px",height:"2120px"});
  show(e,t-.2,t+.24);gsap.set(e,{x:dir>0?-240:1320,skewX:-9,opacity:1});tl.to(e,{x:dir>0?1320:-240,duration:.44,ease:"power2.inOut"},t-.2);acc(t-.2,"sweep","shot change, peak "+t.toFixed(2))}

/* ---------- the film ---------- */
function init(timeline,anchors,afps){TL=timeline;AN=anchors||{};AFPS=afps||30;CUT=[0,...TL.segs.slice(1).map(s=>s.start-.12),TL.dur];
  tl=gsap.timeline({paused:true});const c=CUT,E=TL.dur;
  captions();
  


  const say=(s,z,a,b,k="y",o={})=>{const h=head([[s,z,"",k]],o.top??196,a,b,o);acc(a,o.type||"reveal",s);return h};
  /* security-camera dressing: corner marks, blinking dot, running clock */
  const cctv=(a,b,cam,h0)=>{const e=el(`<div style="position:absolute;inset:0;font:700 34px 'DejaVu Sans Mono',monospace;color:#e9fff2;text-shadow:0 2px 6px #000"><div style="position:absolute;left:64px;top:118px"><span class=rd style="display:inline-block;width:24px;height:24px;border-radius:50%;background:#ff3b30;margin-right:14px"></span>REC</div><div style="position:absolute;right:64px;top:118px">${cam}</div><div class=ck style="position:absolute;left:64px;top:1290px"></div>${[[44,98,"0 0"],[1036,98,"1 0"],[44,1350,"0 1"],[1036,1350,"1 1"]].map(([x,y,q])=>{const[u,v]=q.split(" ").map(Number);return`<div style="position:absolute;left:${u?x-54:x}px;top:${v?y-54:y}px;width:54px;height:54px;border:4px solid #e9fff2b0;border-${u?"left":"right"}:0;border-${v?"top":"bottom"}:0"></div>`}).join("")}</div>`,"","#hud",{left:"0",top:"0",width:"1080px",height:"1400px"});
    show(e,a,b);const d=$(".rd",e),k=$(".ck",e);for(let t=a;t<(b??E);t+=1){tl.set(d,{opacity:1},t);tl.set(d,{opacity:.12},t+.55);const s=h0+Math.round(t-a);tl.set(k,{textContent:`02:${String(47+Math.floor(s/60)).padStart(2,"0")}:${String(s%60).padStart(2,"0")}`},t)}return e};
  /* picture tear: thin bright bars for a few frames */
  const glitch=(t,n=5)=>{const r=(i,m)=>((Math.sin(i*91.7+t*13)*43758.5)%1+1)%1*m;for(let j=0;j<n;j++){const e=el(Array.from({length:7},(_,i)=>`<div style="position:absolute;left:${-60+r(i+j*9,90)}px;top:${r(i*3+j*5,1380)}px;width:1200px;height:${4+r(i+j,46)}px;background:${["#9ffbff26","#ffffff30","#ff3b3026","#00000080"][i%4]}"></div>`).join(""),"","#hud",{left:"0",top:"0",width:"1080px",height:"1410px",overflow:"hidden"});show(e,t+j*.034,t+(j+1)*.034)}acc(t,"glitch","tear")};
  { /* 1 hook : readable from the first frame */
    const k=W(1,"कोई"),b=c[1]-.02;cctv(0,b,"CAM 01",0);head([["देर रात...",120,"","r"],["वो lab में *अकेला* था",80]],200,0,W(1,"फिर")-.1,{vis:1});
    head([["फिर भी...",104]],210,W(1,"फिर")-.06,k-.1);glitch(k-.14,6);head([["*कोई* देख रहा था!",96,"","r"]],206,k-.02,b);acc(k-.05,"scare","figure appears");
    const e=el(`<div class=bx style="width:270px;height:640px;border:6px solid #ff3b30;box-shadow:0 0 26px #ff3b3080"></div>`,"","#hud",{});const p=anchor("gt",b-.4),q=anchor("gb",b-.4);if(p&&q){const h=q[1]-p[1]+70,w=h*.44;e.firstElementChild.style.cssText+=`;width:${w}px;height:${h}px`;e.style.left=(p[0]+q[0])/2-w/2+"px";e.style.top=p[1]-40+"px";show(e,W(1,"देख")+.05,b);for(let i=0;i<3;i++){tl.set(e,{opacity:0},W(1,"देख")+.18+i*.2);tl.set(e,{opacity:1},W(1,"देख")+.26+i*.2)}acc(W(1,"देख")+.05,"lockon","target box")}
  }
  { /* 2 case file */
    const b=c[2]-.02;acc(c[1]+.28,"stamp","TRUE STORY");head([["*सच्ची* कहानी",112,"","y"]],190,c[1]+.06,b);{const e=el(`<div style="background:#14100ae8;border-radius:34px;padding:8px 34px;font-size:46px;line-height:1.4">नाट्य रूपांतरण</div>`,"","#hud",{top:"1010px"});e.style.display="block";e.style.left=(1080-e.offsetWidth)/2+"px";e.style.display="";show(e,c[1]+.5,b)}
  }
  { /* 3 the shape */
    const t=W(3,"ठंडा"),o=W(3,"आँख"),s=W(3,"grey"),b=c[3]-.02;say("ठंडा *पसीना*...",108,t-.1,o-.1,"c");acc(t,"cold","cold sweat");head([["आँख के *कोने* में...",92]],206,o-.06,s-.12);acc(o,"dread","something there");head([["एक *grey साया!*",108,"","r"]],200,s-.1,b);acc(s-.05,"scare","grey shape");
  }
  { /* 4 nobody */
    const m=W(4,"मुड़कर"),n=W(4,"कोई"),b=c[4]-.02;head([["उसने *मुड़कर* देखा",94]],206,c[3]+.1,n-.16);acc(m,"whip","he turns");head([["वहाँ *कोई नहीं!*",112,"","r"]],198,n-.1,b);acc(n,"silence","nobody");acc(n+.15,"creak","door");
  }
  { /* 5 blade */
    const u=W(5,"कसी"),a=W(5,"अपने"),b=c[5]-.02;say("अगला दिन",104,c[4]+.06,u-.1,"y");head([["कसी हुई तलवार...",88]],210,u-.06,a-.1);head([["*अपने आप* काँपी!",104,"","r"]],200,a-.08,b);acc(a-.05,"shake","blade shivers");
  }
  { /* 6 the cause */
    const n=W(6,"नहीं"),w=W(6,"असली"),p=W(6,"पंखा"),v=W(6,"आवाज़"),k=W(6,"कान"),b=c[6]-.02;head([["भूत?",170,"r"]],180,W(6,"भूत")-.06,n-.1);acc(W(6,"भूत"),"dread","ghost?");
    head([["नहीं!",170,"g"]],180,n-.06,w-.1);acc(n-.04,"reveal2","light");head([["असली वजह:",76],["*नया पंखा*",124]],178,w-.06,v-.14);head([["इतनी *गहरी* आवाज़",92,"","c"]],206,v-.08,k-.12);acc(v,"pulse","waves");head([["कान सुन ही",88],["*नहीं सकते*",112,"","r"]],180,k-.08,b);
  }
  { /* 7 infrasound */
    const a=W(7,"करीब"),i=W(7,"इसे"),n=W(7,"infrasound"),f=W(7,"पंखे"),x=W(7,"बदली"),g=W(7,"और"),z=W(7,"गायब"),b=c[7]-.02;
    head([["लगभग *19 Hz*",126]],188,a-.08,i-.06);acc(a,"pulse","19 Hz");head([["इसे कहते हैं",66],["*Infrasound*",124,"","c"]],176,i-.02,f-.1);acc(n,"reveal","infrasound");head([["Fan की *fitting* बदली",88,"","g"]],208,f-.06,g-.1);acc(x,"fix","fixed");head([["और साया *गायब!*",104,"","g"]],200,g-.06,b);acc(z-.05,"vanish","gone");
    const pk=anchor("peak",i+.3);if(pk){const e=el(`<div style="background:#1a0505e0;border:3px solid ${R};border-radius:36px;padding:4px 26px;font-size:40px;line-height:1.4">सबसे तेज़: desk पर</div>`,"","#hud",{});e.style.display="block";e.style.left=clamp(pk[0]-e.offsetWidth/2,60,1020-e.offsetWidth)+"px";e.style.top=clamp(pk[1]-170,560,900)+"px";e.style.display="";show(e,a+.9,f-.1);gsap.set(e,{scale:0,transformOrigin:"50% 100%"});tl.to(e,{scale:1,duration:.45,ease:"back.out(2)"},a+.9);tl.to(e,{opacity:0,duration:.15,ease:"none"},f-.28);acc(a+.9,"pop","peak at desk")}
  }
  { /* 8 the honest part */
    const s=W(8,"stress"),p=W(8,"पर"),z=W(8,"साबित"),b=c[8]-.02;head([["2026 experiment",92],["36 लोग · 18 Hz",64,"","y"]],180,W(8,"दो")-.1,W(8,"लोगों")-.1);head([["Stress *बढ़ा*",120,"","r"]],190,W(8,"लोगों")-.06,p-.06);acc(s,"pulse","stress up");
    const g=el(`<svg width=1080 height=300 style="position:static"><path d="M150 210L260 200L350 214L440 190L530 196L620 150L710 120L800 70L900 34" pathLength=1 fill=none stroke="${R}" stroke-width=12 stroke-linecap=round stroke-linejoin=round stroke-dasharray="1 1.1" stroke-dashoffset=1.02 style="filter:drop-shadow(0 0 12px #ff3b30)"/></svg>`,"","#hud",{left:"0",top:"330px"});show(g,s-.25,p-.06);draw($("path",g),s-.25,.9,"power2.out");tl.to(g,{opacity:0,duration:.16,ease:"none"},p-.24);
    head([["साया दिखता है?",88],["*अभी साबित नहीं*",104,"","y"]],180,p-.02,b);acc(p,"dread","not proven");
  }
  { /* 9 the end, and the twist */
    const f=W(9,"follow"),h=W(9,"हाँ"),d=W(9,"डर"),k=W(9,"पंखा"),p=W(9,"पर"),x=W(9,"बंद"),t=W(9,"तो?");cctv(c[8]+.02,E-.34,"CAM 01",13);glitch(c[8]+.02,4);
    const e=el(`<div style="display:flex;align-items:center;gap:26px;width:max-content"><div class=btn style="position:relative;background:#fff;color:#0b0b0b;font-size:52px;line-height:92px;padding:0 40px;border-radius:50px;box-shadow:0 8px 26px #0007">Follow</div><div class="ln sh y" style="font-size:74px;margin:0"><span class=w>@canwe.space</span></div></div>`,"","#hud",{top:"216px",left:0});
    e.style.display="block";e.style.left=(1080-e.offsetWidth)/2+"px";e.style.display="";show(e,f-.18,h-.1);const bt=$(".btn",e),w=$(".w",e);gsap.set(bt,{scale:0});gsap.set(w,{yPercent:118});gsap.set($(".ln",e),{clipPath:"inset(-60px -80px -60px -80px)"});gsap.set(w,{yPercent:0,opacity:0,x:-40});tl.to(bt,{scale:1,duration:.55,ease:"back.out(1.7)"},f-.18);tl.to(w,{opacity:1,x:0,duration:.5},f-.06);tl.to(bt,{scale:.9,duration:.09},W(9,"करो")+.12);tl.to(bt,{scale:1,backgroundColor:Y,duration:.4,ease:"back.out(2)"},W(9,"करो")+.21);tl.to(e,{opacity:0,duration:.18,ease:"none"},h-.29);acc(W(9,"करो")+.2,"tap","Follow");head([["ऐसी और *कहानियाँ?*",92]],206,c[8]+.16,f-.24);
    head([["और हाँ...",104]],204,h-.06,d-.1);head([["डर लगे, तो",76],["*पंखा check करना*",98]],184,d-.06,p-.1);head([["पर पंखा *बंद* हो...",98,"","r"]],204,p-.04,t-.36);acc(x-.1,"fanstop","fan dies");acc(t-.34,"dark","lights out");glitch(t-.05,5);head([["तो?",230,"r"]],150,t,E-.34);acc(t-.02,"jump","it is here");
    const n=el(`<div style="width:1080px;height:1920px;background:#050607"></div>`,"","#fx",{left:"0",top:"0"});show(n,E-.34,null);acc(E-.34,"off","cut to black");
  }
  tl.set({},{},E+.1);
  for(let t=0;t<E+.1;t+=.25)tl.seek(t,true);tl.seek(0,true);ACC.sort((a,b)=>a.t-b.t)}
/* re-animate a line whose words were replaced after head() */
function reline(l,a,b){const w=$$(".w",l);gsap.set(w,{yPercent:118});tl.to(w,{yPercent:0,duration:.6,stagger:.03},a);tl.to(w,{yPercent:-118,duration:.24,ease:"power3.in"},b-.26)}

/* seek + report what must be captured: per region a signature and a pixel box */
const SPLIT=1412,PAD=64;
function box(els,y0,y1){let a=1e9,b=1e9,c=-1e9,d=-1e9;for(const e of els){const q=e.getBoundingClientRect();if(!q.width&&!q.height)continue;a=Math.min(a,q.left);b=Math.min(b,q.top);c=Math.max(c,q.right);d=Math.max(d,q.bottom)}
  a=Math.floor(clamp(a-PAD,0,1080));c=Math.ceil(clamp(c+PAD,0,1080));b=Math.floor(clamp(b-PAD,y0,y1));d=Math.ceil(clamp(d+PAD,y0,y1));return c>a&&d>b?[a,b,c-a,d-b]:null}
function seek(t){tl.seek(t,true);frameLabels(t);
  const on=id=>[...$(id).children].filter(e=>e.tagName=="DIV"&&e.style.display=="block"),H=on("#hud"),P=on("#cap"),F=on("#fx"),g=$$("#lead>g").filter(e=>e.style.display!="none"),
    leaf=H.flatMap(e=>e.classList.contains("h")?$$(".ln",e):e.firstElementChild&&e.firstElementChild.tagName=="svg"?[$("svg",e)]:[e]),fx=F.map(e=>e.outerHTML).join("");
  return[{sig:H.map(e=>e.outerHTML).join("")+g.map(e=>e.outerHTML).join("")+fx,box:box([...leaf,...g.flatMap(e=>[...e.children]),...F],0,SPLIT)},
         {sig:P.map(e=>e.outerHTML).join("")+fx,box:box([...P.map(e=>$(".in",e)),...F],SPLIT,1920)}]}
window.MO={init,seek,accents:()=>ACC};
