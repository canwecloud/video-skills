/* Private website: one paused master timeline. window.MO = {init, seek, accents}. All times come from timeline.json words. */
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
const REP=[[["सौ","percent"],"100%"],[["CanWe","dot","space."],"@canwe.space"]];
const KEY=/नाम|phone|पता|^Private|चार|domain|WHOIS|server|CDN|IP|trackers|analytics|ID|photos|location|metadata|onion|Tor|100%|हक़|license|follow|@canwe/;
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
  [1,2,3,4,5,6,7,8].forEach(i=>sweep(c[i],i%2?1:-1));


  /* numbered step header: badge + word */
  const step=(n,s,a,b)=>{const e=el(`<div style="display:flex;align-items:center;gap:28px;width:max-content"><div class=bd style="width:116px;height:116px;border-radius:50%;background:${Y};color:#04142C;font-size:76px;line-height:120px;text-align:center;box-shadow:0 8px 26px #0007">${n}</div><div class="ln sh" style="font-size:112px;margin:0"><span class=w>${s}</span></div></div>`,"","#hud",{top:"186px",left:0});
    e.style.display="block";e.style.left=(1080-e.offsetWidth)/2+"px";e.style.display="";show(e,a,b);const d=$(".bd",e),w=$(".w",e),l=$(".ln",e);gsap.set(d,{scale:0,rotation:-90});gsap.set(w,{yPercent:118});
    tl.to(d,{scale:1,rotation:0,duration:.55,ease:"back.out(1.9)"},a);tl.to(w,{yPercent:0,duration:.6},a+.08);tl.to(l,{clipPath:"inset(-60px -80px -60px -80px)",duration:.25,ease:"none"},a+.4);tl.to(e,{y:-46,opacity:0,duration:.22,ease:"power3.in"},b-.24);acc(a,"step","step "+n)};
  const say=(s,z,a,b,k="y",o={})=>{const h=head([[s,z,"",k]],o.top??196,a,b,o);acc(a,k=="g"?"success":"reveal",s);return h};
  const cross=(e,t)=>strike({querySelector:()=>e},t);
  { /* 1 hook: headline is on from the first frame */
    const s=W(1,"सब");
    head([["आपकी Website",96],["*किसकी है, सबको पता है?*",66]],196,0,s-.1,{vis:1});acc(W(1,"आपका")-.3,"flip","slab turns");["नाम","phone","पता"].forEach(w=>acc(W(1,w)-.06,"card",w));
    head([["सब बता",104],["*सकती है!*",124,"","r"]],176,s-.08,c[1]-.02);acc(s-.08,"warn","सब बता सकती है");
  }
  { /* 2 four things */
    const b=c[2]-.02,a=W(2,"चार");head([["Private Website?",92]],196,c[1]+.12,a-.08);head([["बस *4 काम* करो",116]],190,a-.1,b);acc(a-.1,"reveal","4");
    ["Domain","Server","Trackers","Photos"].forEach((s,i)=>{const p=anchor("q"+i,(c[1]+c[2])/2+.4)||[300,900],t=c[1]+.32+i*.2,e=el(`<div style="background:#04142ce0;border:3px solid ${C};border-radius:40px;padding:4px 26px;font-size:40px;line-height:1.4"><span class=y>${i+1}</span> ${s}</div>`,"","#hud",{});e.style.display="block";e.style.left=p[0]-e.offsetWidth/2+"px";e.style.top=p[1]+18+"px";e.style.display="";show(e,t,b);gsap.set(e,{scale:0,transformOrigin:"50% 0%"});tl.to(e,{scale:1,duration:.45,ease:"back.out(2)"},t);tl.to(e,{opacity:0,duration:.15,ease:"none"},b-.18);acc(t,"pop",s)});
  }
  { /* 3 domain */
    const o=W(3,"on"),b=c[3]-.02;step(1,"Domain",W(3,"पहला")-.3,W(3,"WHOIS")-.08);
    head([["WHOIS Privacy",96]],204,W(3,"WHOIS")-.1,o-.02);say("Privacy *ON*",118,o-.04,b,"g",{top:186});acc(o,"tap","toggle");[0,1,2].forEach(i=>acc(o+.16+i*.17,"bar","redacted"));
  }
  { /* 4 server */
    const d=W(4,"CDN"),h=W(4,"छुपा"),b=c[4]-.02;step(2,"Server",W(4,"दूसरा")-.1,W(4,"Website")-.02);
    head([["Server का *IP* दिखता है",76,"","r"]],222,W(4,"Website")-.04,d-.1);
    say("*CDN* के पीछे रखो",98,d-.12,h-.1,"c");acc(d-.05,"shield","shield rises");say("असली IP *छुपा*",110,h-.12,b,"g");
  }
  { /* 5 trackers */
    const j=W(5,"सारी"),x=W(5,"हटाओ"),b=c[5]-.02;step(3,"Trackers",W(5,"तीसरा")+.02,W(5,"एक")-.02);
    say("एक ही *Analytics ID*",84,W(5,"एक")-.04,j-.22,"y",{top:206});say("सब *आपस में जुड़े!*",96,j-.24,x-.1,"r");[0,1,2].forEach(i=>acc(j-.25+i*.22,"zap","link"));say("ID *हटाओ!*",118,x-.12,b,"g");acc(x-.12,"cut","threads snap");
  }
  { /* 6 photos */
    const l=W(6,"location"),u=W(6,"Upload"),m=W(6,"metadata"),b=c[6]-.02;step(4,"Photos",W(6,"चौथा")-.08,W(6,"इनमें")-.02);
    head([["Photo के अंदर",84],["*क्या छुपा है?*",96]],190,W(6,"इनमें")-.04,l-.1);head([["आपकी",70],["*Location!*",122,"","r"]],184,l-.1,u-.06);acc(l-.05,"pin","GPS pin lands");
    head([["Upload से पहले",92]],206,u-.08,m-.06);say("Metadata *साफ़!*",110,m-.08,b,"g");acc(m,"scan","scan bar");
  }
  { /* 7 onion */
    const o=W(7,"onion"),n=W(7,"ना"),n2=W(7,"ना",1),z=W(7,"बस"),b=c[7]-.02;
    head([["और ज़्यादा",80],["*Privacy?*",118]],186,W(7,"और")-.1,o-.06);head([["*.onion* site",128,"","v"]],196,o-.08,n-.1);acc(o-.05,"open","onion opens");
    const e=el(["Domain खरीदना नहीं","Server IP दिखता नहीं"].map(q=>`<div class=ro style="display:flex;align-items:center;gap:22px;margin-bottom:14px"><svg width=64 height=64 style="position:static"><circle cx=32 cy=32 r=30 fill="${G}" />${line("M18 33L28 43L47 22","#04142C",8,"stroke-linejoin=round")}</svg><span class=sh style="font-size:68px;line-height:1.2">${q}</span></div>`).join(""),"","#hud",{top:"196px",left:"0"});
    e.style.display="block";e.style.left=(1080-e.offsetWidth)/2+"px";e.style.display="";show(e,n-.1,z);$$(".ro",e).forEach((r,i)=>{const t=(i?n2:n)-.08;gsap.set(r,{x:-60,opacity:0});tl.to(r,{x:0,opacity:1,duration:.45},t);draw($("path",r),t+.15,.3,"power2.out");acc(t,"step","check")});tl.to(e,{y:-40,opacity:0,duration:.22,ease:"power3.in"},z-.24);
    head([["सिर्फ़ *Tor Browser*",88,"","y"],["में खुलती है",70]],190,z-.04,b);acc(z,"reveal","tor");
  }
  { /* 8 the honest part */
    const s=W(8,"सौ"),p=W(8,"privacy"),g=W(8,"गलत"),b=c[8]-.02;head([["याद रखो...",96]],204,W(8,"पर")-.02,s-.08);
    const h=head([["100% Anonymous?",96]],200,s-.1,p-.3),t=W(8,"नहीं"),w=$$(".w",h);cross(w[0],t);cross(w[1],t+.06);acc(t,"unlock","lock opens");
    say("Privacy = *आपका हक़*",92,p-.1,g-.08,"g",{top:206});acc(W(8,"हक़")-.04,"lock","lock closes");const q=head([["गलत काम का *License*",80,"","r"]],212,g-.1,b),v=$$(".w",q);cross(v[v.length-1],W(8,"नहीं",1)-.06);
  }
  { /* 9 end */
    const f=W(9,"follow");head([["सबसे पहले",80],["*क्या ठीक करोगे?*",98]],180,W(9,"सबसे")-.1,W(9,"Comment")-.06);head([["*Comment* में बताओ",92]],206,W(9,"Comment")-.08,f-.2);acc(W(9,"Comment"),"reveal","comment");
    const e=el(`<div style="display:flex;align-items:center;gap:26px;width:max-content"><div class=btn style="position:relative;background:#fff;color:#04142C;font-size:52px;line-height:92px;padding:0 40px;border-radius:50px;box-shadow:0 8px 26px #0007"><span class=rp style="position:absolute;inset:0;border-radius:50px;border:5px solid ${Y}"></span>Follow</div><div class="ln sh y" style="font-size:74px;margin:0"><span class=w>@canwe.space</span></div></div>`,"","#hud",{top:"216px",left:0});
    e.style.display="block";e.style.left=(1080-e.offsetWidth)/2+"px";e.style.display="";show(e,f-.18,null);const bt=$(".btn",e),rp=$(".rp",e),w=$(".w",e),ln=$(".ln",e);
    gsap.set(bt,{scale:0});gsap.set(rp,{opacity:0});gsap.set(w,{yPercent:118});tl.to(bt,{scale:1,duration:.55,ease:"back.out(1.7)"},f-.18);tl.to(w,{yPercent:0,duration:.6},f-.1);tl.to(ln,{clipPath:"inset(-60px -80px -60px -80px)",duration:.25,ease:"none"},f+.24);
    [W(9,"करो",1)+.12,W(9,"space")+.1].forEach(t=>{tl.to(bt,{scale:.9,duration:.09,ease:"power2.in"},t);tl.to(bt,{scale:1,duration:.5,ease:"elastic.out(1,.45)"},t+.09);tl.to(bt,{backgroundColor:Y,duration:.1,ease:"none"},t+.08);tl.to(bt,{backgroundColor:"#fff",duration:.5,ease:"none"},t+.5);tl.set(rp,{opacity:1,scaleX:1,scaleY:1},t+.09);tl.to(rp,{scaleX:1.28,scaleY:1.7,opacity:0,duration:.6,ease:"power2.out"},t+.1);acc(t+.09,"tap","Follow")});acc(f-.18,"pop","Follow button");
  }
  tl.set({},{},E+.1);
  for(let t=0;t<E+.1;t+=.25)tl.seek(t,true);tl.seek(0,true);ACC.sort((a,b)=>a.t-b.t)}
/* re-animate a line whose words were replaced after head() */
function reline(l,a,b){const w=$$(".w",l);gsap.set(w,{yPercent:118});tl.to(w,{yPercent:0,duration:.6,stagger:.03},a);tl.to(w,{yPercent:-118,duration:.24,ease:"power3.in"},b-.26)}

/* seek + report what must be captured: per region a signature and a pixel box */
const SPLIT=1345,PAD=64;
function box(els,y0,y1){let a=1e9,b=1e9,c=-1e9,d=-1e9;for(const e of els){const q=e.getBoundingClientRect();if(!q.width&&!q.height)continue;a=Math.min(a,q.left);b=Math.min(b,q.top);c=Math.max(c,q.right);d=Math.max(d,q.bottom)}
  a=Math.floor(clamp(a-PAD,0,1080));c=Math.ceil(clamp(c+PAD,0,1080));b=Math.floor(clamp(b-PAD,y0,y1));d=Math.ceil(clamp(d+PAD,y0,y1));return c>a&&d>b?[a,b,c-a,d-b]:null}
function seek(t){tl.seek(t,true);frameLabels(t);
  const on=id=>[...$(id).children].filter(e=>e.tagName=="DIV"&&e.style.display=="block"),H=on("#hud"),P=on("#cap"),F=on("#fx"),g=$$("#lead>g").filter(e=>e.style.display!="none"),
    leaf=H.flatMap(e=>e.classList.contains("h")?$$(".ln",e):e.firstElementChild&&e.firstElementChild.tagName=="svg"?[$("svg",e)]:[e]),fx=F.map(e=>e.outerHTML).join("");
  return[{sig:H.map(e=>e.outerHTML).join("")+g.map(e=>e.outerHTML).join("")+fx,box:box([...leaf,...g.flatMap(e=>[...e.children]),...F],0,SPLIT)},
         {sig:P.map(e=>e.outerHTML).join("")+fx,box:box([...P.map(e=>$(".in",e)),...F],SPLIT,1920)}]}
window.MO={init,seek,accents:()=>ACC};
