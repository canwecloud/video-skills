/* Undersea cables: one paused master timeline. window.MO = {init, seek, accents}. All times come from timeline.json words. */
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
const REP=[[["निन्यानवे","percent"],"99%"],[["दो","लाख","किलोमीटर"],"2 लाख km"],[["पचास","से","सौ","किलोमीटर"],"50–100 km"],[["डेढ़","सौ","से","दो","सौ"],"150–200"],[["CanWe","dot","space."],"@canwe.space"]];
const KEY=/satellite|समंदर|99%|undersea|garden|plastic|copper|steel|glass|फ़ाइबर|light|2 लाख|कमज़ोर|50–100|repeater|shark|anchor|150–200|ship|जोड़ता|internet|follow|@canwe/;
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

  { /* 1 hook. Headline is fully on at t=0 and comes back in the last half second, so the loop is seamless */
    const L=[["ये Reel आपके phone तक",74],["*पहुँची कैसे?*",106]],top=182,s=W(1,"satellite"),m=W(1,"समंदर");
    const ul=(a,b,on)=>{const e=el(`<svg width=1080 height=20>${line("M330 6Q540 -6 750 6",Y,8)}</svg>`,"","#hud",{left:0,top:top+248+"px"});show(e,a,b);draw($("path",e),on,.6);return e};
    head(L,top,0,s-.12,{vis:1});const u=ul(0,s-.12,.12);tl.to(u,{opacity:0,duration:.12,ease:"none"},s-.4);acc(.12,"underline","hook underline draws");
    const h=head([["Satellite",128]],222,s-.12,m-.02);strike(h,W(1,"नहीं"));
    head([["समंदर की तली",124,"c"]],214,m-.04,c[1]-.04);acc(m,"reveal","समंदर की तली");
    let d="M250 14";for(let i=0;i<8;i++)d+=`q18.1 ${i%2?16:-16} 36.25 0t36.25 0`;const wv=el(`<svg width=1080 height=30>${line(d,C,6)}</svg>`,"","#hud",{left:0,top:"384px"});show(wv,m+.1,c[1]);draw($("path",wv),m+.12,.75);tl.to(wv,{opacity:0,duration:.18,ease:"none"},c[1]-.26);
    head(L,top,E-.68,null);
  }
  { /* 2 globe */
    const n=W(2,"निन्यानवे"),b=c[2]-.02,h=head([["#",220,"y"],["international data",54,"sub"]],186,n-.55,b,{at:[0,.62]});
    const l=$(".ln",h);l.style.fontSize="220px";l.style.lineHeight=1.1;l.innerHTML=odo("99")+`<span class="w pc" style="font-size:.62em;vertical-align:top;line-height:1.35;margin-left:.04em">%</span>`;
    const pc=$(".pc",l);gsap.set(pc,{scale:0,transformOrigin:"0% 70%"});tl.to(pc,{scale:1,duration:.5,ease:"back.out(2)"},n+.05);
    gsap.set(l,{clipPath:"inset(-60px -80px -60px -80px)",opacity:0});tl.to(l,{opacity:1,duration:.12,ease:"none"},n-.55);h.style.display="block";roll(h,n-.55,.95,{turns:2});h.style.display="";
    tl.to(l,{y:-40,opacity:0,duration:.24,ease:"power3.in"},b-.28);acc(n-.55,"roll","99% digits roll");acc(n+.3,"land","99% lands");
    label("mumbai","Mumbai","",Y,{a:(c[1]+c[2])/2+.7,b:c[2]-.05,side:"l",dy:170,follow:1,vert:1});
  }
  { /* 3 hose */
    const g=W(3,"बस"),b=c[3]-.02;
    head([["सिर्फ़ *~2 cm*",132]],196,g-.08,b);
    const e=el(`<svg width=1080 height=60>${line("M540 28H250",Y,5)}${line("M540 28H830",Y,5)}<g class=e>${[250,830].map(x=>`<path d="M${x} 6V50" stroke="${Y}" stroke-width=6 stroke-linecap=round />`).join("")}</g><g class=k>${[...Array(9)].map((_,i)=>`<path d="M${308+i*58} ${i==4?14:19}V28" stroke="${Y}" stroke-width=4 stroke-linecap=round />`).join("")}</g></svg>`,"","#hud",{left:0,top:"374px"});
    show(e,g+.1,b);draw($$("svg>path",e),g+.12,.5,"expo.out");gsap.set($$(".k path,.e path",e),{scaleY:0,transformOrigin:"50% 100%"});tl.to($$(".k path",e),{scaleY:1,duration:.3,stagger:{each:.025,from:"center"},ease:"back.out(2)"},g+.2);tl.to($$(".e path",e),{scaleY:1,duration:.35,ease:"back.out(2)"},g+.42);tl.to(e,{opacity:0,duration:.18,ease:"none"},b-.26);
    acc(g,"reveal","~2 cm + ruler");
    label("cable","Undersea cable","",C,{a:c[2]+.8,b,side:"r",dx:150,dy:-300,ref:g});label("hose","Garden pipe","",HOSE,{a:W(3,"garden")-.05,b,side:"r",dx:330,dy:40,ref:b-.3});
  }
  { /* 4 layers: column of cards on the free side, active one bright, earlier ones step back */
    const b=c[4]-.02,D=[["pe","Plastic","पानी से बचाव",Y,W(4,"plastic")-.12],["cu","Copper","repeaters की बिजली",O,W(4,"copper")-.08],["st","Steel","मज़बूती",ST,W(4,"steel")-.08]],fa=W(4,"बाल")+.3;
    head([["Cable के अंदर *क्या है?*",82]],226,W(4,"खोलो")-.15,D[0][4]-.02);
    const av=D.map(d=>anchor(d[0],d[4]+1)).filter(Boolean),mx=av.length?av.reduce((s,p)=>s+p[0],0)/av.length:300,right=mx<560;
    const L=D.map(([k,n,s,col,a],i)=>({a,l:label(k,n,s,col,{a,b:Math.min(b,21.35),side:right?"r":"l",x:right?596:484,y:275+i*158,minY:200,ref:20.9,def:[0,0]})}));
    const fp=anchor("fb",20.9)||[750,1070],fl=fp[0]>500;L.push({a:fa,l:label("fb","Glass फ़ाइबर","यहीं दौड़ता है data",C,{a:fa,b:Math.min(b,21.4),side:fl?"l":"r",x:fl?Math.min(540,fp[0]-90):Math.max(420,fp[0]+90),y:clamp(fp[1]-40,1120,1255),def:fp})});
    L.forEach(({l},i)=>{const n=L[i+1];if(!l||!n)return;tl.to(l.card,{opacity:.62,duration:.35,ease:"power2.out"},n.a);tl.to(l.s,{o:.45,duration:.35,ease:"power2.out"},n.a)});
  }
  { /* 5 fibre */
    const m=W(5,"message"),l=W(5,"light"),e1=W(5,"जो")+.02,d=W(5,"दो"),b=c[5]-.02;
    const h=head([["Message → *Light*",98,"","c"]],226,m-.1,e1),w=$$(".w",h);
    w[1].innerHTML=`<svg width=110 height=60 style="position:static;vertical-align:-.02em;display:inline-block;margin-right:.26em">${line("M8 30H98",C,9)}${line("M72 8L100 30L72 52",C,9,"stroke-linejoin=round")}</svg>`;
    draw($("path",w[1]),m+.35,.45);draw($$("path",w[1])[1],m+.68,.22,"power2.out");
    tl.killTweensOf(w[2]);gsap.set(w[2],{yPercent:0,rotation:0,scale:.6,opacity:0,transformOrigin:"50% 60%"});tl.to(w[2],{scale:1,opacity:1,duration:.55,ease:"back.out(2.2)"},l-.06);tl.fromTo(w[2],{textShadow:"0 0 0px #5fe9ff,0 0 60px #5fe9ff"},{textShadow:"0 0 0px #5fe9ff00,0 4px 24px #000a",duration:.9,ease:"power2.out",immediateRender:false},l-.06);tl.to(w[2],{yPercent:-118,duration:.24,ease:"power3.in"},e1-.27);
    acc(l-.06,"glow","Message becomes Light");
    const a=W(5,"एक")-.1,s=head([["#",158,"y"],["km / second",56,"sub"],["#",54,"sub c"]],186,a,b,{at:[0,.15,d+.1-a-.18]}),n=$(".ln",s);n.innerHTML=odo("2,00,000");n.style.lineHeight=1.1;n.style.fontSize="158px";
    gsap.set(n,{clipPath:"inset(-60px -80px -60px -80px)",opacity:0});tl.to(n,{opacity:1,duration:.12,ease:"none"},a);s.style.display="block";roll(s,a,d-a-.25,{turns:2,ease:"power3.out"});s.style.display="";tl.to(n,{y:-40,opacity:0,duration:.24,ease:"power3.in"},b-.28);
    const q=$$(".ln",s)[2];q.style.marginTop="10px";q.innerHTML=words("= पृथ्वी के करीब *5 चक्कर,* 1 second में","y");reline(q,d+.1,b);
    acc(a,"roll","2,00,000 rolls");acc(d,"land","2,00,000 lands");acc(d+.1,"reveal","5 चक्कर");
  }
  { /* 6 repeater: live meter */
    const w=W(6,"कमज़ोर"),r=W(6,"repeater"),z=W(6,"चमका"),a=c[5]+.12,b=c[6]-.02,N=18;
    const e=el(`<div style="position:relative;width:600px;padding:14px 28px 22px;border-radius:22px;background:#04142ccc;box-shadow:0 8px 26px #0006"><div style="display:flex;justify-content:space-between;font:600 40px/1.35 Pp,Mk"><span>Signal</span><span class=v style="font-weight:800"></span></div><div class=m style="display:flex;gap:6px;margin-top:6px">${"<i style='flex:1;height:30px;border-radius:6px'></i>".repeat(N)}</div></div>`,"","#hud",{left:"240px",top:"200px"});
    show(e,a,b);gsap.set(e,{y:-46,opacity:0,transformOrigin:"50% 50%"});tl.to(e,{y:0,opacity:1,duration:.5},a);tl.to(e,{y:-30,opacity:0,duration:.22,ease:"power3.in"},b-.24);
    METER={e,v:1,glow:0,segs:$$(".m i",e),val:$(".v",e),N};tl.to(METER,{v:.16,duration:w+.35-(a+.35),ease:"power2.in"},a+.35);tl.to(METER,{v:1,duration:.7,ease:"power3.out"},z-.03);tl.to(METER,{glow:1,duration:.1,ease:"none"},z);tl.to(METER,{glow:0,duration:.8,ease:"power2.out"},z+.12);tl.to(e,{scale:1.07,duration:.12,ease:"power2.out"},z);tl.to(e,{scale:1,duration:.5,ease:"elastic.out(1,.5)"},z+.12);
    acc(a+.35,"power-down","signal falls to red, bottom "+(w+.35).toFixed(2));acc(z-.03,"power-up","signal refills green");
    head([["हर *50–100 km* पर",88]],352,W(6,"हर")-.05,W(6,"जो")+.05);acc(W(6,"पचास"),"reveal","50–100 km");
    label("rep","Repeater","light को फिर तेज़ करता है",C,{a:r-.05,b,dx:60,dy:-230,ref:r+1.2,def:null});
  }
  { /* 7 anchor */
    const s=W(7,"shark"),q=W(7,"जहाज़"),k=W(7,"anchor"),d=W(7,"डेढ़"),b=c[7]-.02;
    strike(head([["Shark",138]],216,s-.1,q-.02),W(7,"नहीं"));
    head([["*Anchor*",124,"","r"],["+ मछली के जाल",78]],190,k-.14,d-.32,{at:[0,.22]});acc(k-.1,"impact","Anchor headline");
    const h=head([["#",168,"r"],["बार cables खराब, हर साल",56,"sub"]],192,d-.34,b,{at:[0,.4]}),n=$(".ln",h);n.innerHTML=odo("150–200");n.style.lineHeight=1.1;n.style.fontSize="168px";gsap.set(n,{clipPath:"inset(-60px -80px -60px -80px)",opacity:0});tl.to(n,{opacity:1,duration:.12,ease:"none"},d-.34);h.style.display="block";roll(h,d-.34,.95);h.style.display="";tl.to(n,{y:-40,opacity:0,duration:.24,ease:"power3.in"},b-.28);acc(d-.34,"roll","150–200 rolls");acc(d+.55,"land","150–200 lands");
  }
  { /* 8 repair tracker */
    const S=[W(8,"ऊपर")-.12,W(8,"जोड़ता")-.08,W(8,"internet")-.08],T=["ऊपर खींचो","जोड़ो","Internet चालू!"],b=c[8]-.02,X=[300,540,780],a=S[0]-.42;
    head([["Special *repair ship*",92]],226,W(8,"special")-.12,a+.05);
    const e=el(`<svg width=1080 height=110 style="overflow:visible"><rect x=150 y=-22 width=780 height=262 rx=38 fill="#04142c" fill-opacity=.66 /><path d="M${X[0]} 52H${X[2]}" stroke="#04142c" stroke-opacity=.75 stroke-width=16 stroke-linecap=round /><path d="M${X[0]} 52H${X[2]}" stroke="#ffffff" stroke-opacity=.35 stroke-width=6 />${line(`M${X[0]} 52H${X[1]}`,Y,8)}${line(`M${X[1]} 52H${X[2]}`,G,8)}${X.map((x,i)=>`<g class=n><circle cx=${x} cy=52 r=40 fill="#04142c" stroke="#ffffff" stroke-opacity=.55 stroke-width=5 /><circle class=f cx=${x} cy=52 r=42 fill="${i==2?G:Y}" />${i==2?`<path class=ck d="M${x-17} 53L${x-4} 66L${x+19} 39" pathLength=1 stroke-dasharray="1 1.1" stroke-dashoffset=1.02 fill=none stroke="#04142c" stroke-width=9 stroke-linecap=round stroke-linejoin=round />`:""}<text x=${x} y=68 text-anchor=middle fill="#fff" font-size=44 font-weight=800>${i+1}</text><circle class=p cx=${x} cy=52 r=42 fill=none stroke="${i==2?G:Y}" stroke-width=5 opacity=0 /></g>`).join("")}</svg>`,"","#hud",{left:0,top:"196px"});
    show(e,a,b);gsap.set(e,{opacity:0});tl.to(e,{opacity:1,duration:.2,ease:"none"},a);const N=$$(".n",e),P=$$("svg>path",e).slice(2);gsap.set(N,{scale:0,transformOrigin:"50% 50%"});gsap.set($$(".f",e),{scale:0,transformOrigin:"50% 50%"});
    tl.to(N,{scale:1,duration:.42,stagger:.07,ease:"back.out(1.8)"},a);tl.to(e,{y:-30,opacity:0,duration:.22,ease:"power3.in"},b-.24);
    S.forEach((t,i)=>{if(i)draw(P[i-1],t-.3,.34,"power2.inOut");const n=N[i];tl.to($(".f",n),{scale:1,duration:.4,ease:"back.out(2.2)"},t);tl.to($("text",n),{attr:{fill:"#04142c"},opacity:i==2?0:1,duration:.1,ease:"none"},t);tl.set($(".p",n),{opacity:.9},t+.02);tl.to($(".p",n),{attr:{r:84},opacity:0,duration:.7,ease:"power2.out"},t+.03);if(i==2)draw($(".ck",n),t+.12,.3,"power2.out");
      head([[T[i],i==2?96:104,i==2?"g":""]],306,t,i<2?S[i+1]+.02:b);acc(t,i==2?"success":"step",T[i])});
  }
  { /* 9 end */
    const q=W(9,"ये"),f=W(9,"follow"),b=E-.62;
    head([["पहले पता था?",108],["*Comment में बताओ*",66]],190,q-.12,f-.24,{at:[0,.5]});acc(q-.12,"reveal","पहले पता था?");
    const e=el(`<div style="display:flex;align-items:center;gap:26px;width:max-content"><div class=btn style="position:relative;background:#fff;color:#04142C;font-size:52px;line-height:92px;padding:0 40px;border-radius:50px;box-shadow:0 8px 26px #0007"><span class=rp style="position:absolute;inset:0;border-radius:50px;border:5px solid ${Y}"></span>Follow</div><div class="ln sh y" style="font-size:74px;margin:0"><span class=w>@canwe.space</span></div></div>`,"","#hud",{top:"240px",left:0});
    e.style.display="block";e.style.left=(1080-e.offsetWidth)/2+"px";e.style.display="";show(e,f-.18,b+.02);const bt=$(".btn",e),rp=$(".rp",e),w=$(".w",e),ln=$(".ln",e);
    gsap.set(bt,{scale:0});gsap.set(rp,{opacity:0});gsap.set(w,{yPercent:118});tl.to(bt,{scale:1,duration:.55,ease:"back.out(1.7)"},f-.18);tl.to(w,{yPercent:0,duration:.6},f-.1);tl.to(ln,{clipPath:"inset(-60px -80px -60px -80px)",duration:.25,ease:"none"},f+.24);
    [W(9,"करो")+.12,W(9,"space")+.1].forEach(t=>{tl.to(bt,{scale:.9,duration:.09,ease:"power2.in"},t);tl.to(bt,{scale:1,duration:.5,ease:"elastic.out(1,.45)"},t+.09);tl.to(bt,{backgroundColor:Y,duration:.1,ease:"none"},t+.08);tl.to(bt,{backgroundColor:"#fff",duration:.5,ease:"none"},t+.5);tl.set(rp,{opacity:1,scaleX:1,scaleY:1},t+.09);tl.to(rp,{scaleX:1.28,scaleY:1.7,opacity:0,duration:.6,ease:"power2.out"},t+.1);acc(t+.09,"tap","Follow button press")});
    tl.to(e,{y:-46,opacity:0,duration:.26,ease:"power3.in"},b-.24);acc(f-.18,"pop","Follow button");acc(E-.68,"reveal","hook headline returns for the loop");
  }
  tl.set({},{},E+.1);
  for(let t=0;t<E+.1;t+=.25)tl.seek(t,true);tl.seek(0,true);ACC.sort((a,b)=>a.t-b.t)}
/* re-animate a line whose words were replaced after head() */
function reline(l,a,b){const w=$$(".w",l);gsap.set(w,{yPercent:118});tl.to(w,{yPercent:0,duration:.6,stagger:.03},a);tl.to(w,{yPercent:-118,duration:.24,ease:"power3.in"},b-.26)}

function frameMeter(t){const M=METER;if(M.e.style.display!="block")return;let v=M.v;if(v<.97)v+=.018*Math.sin(t*23)*Math.sin(t*9.1);v=clamp(v,0,1);const col=v<.36?R:v<.7?Y:G,n=v*M.N;
  M.segs.forEach((s,i)=>{const k=clamp(n-i,0,1);s.style.background=k>.02?col:"#ffffff26";s.style.opacity=k>.02?(.35+.65*k).toFixed(2):1});M.val.textContent=Math.round(v*100)+"%";M.val.style.color=col;M.e.firstChild.style.boxShadow=`0 8px 26px #0006,0 0 ${(60*M.glow).toFixed(1)}px rgba(89,240,140,${(.9*M.glow).toFixed(3)})`}

/* seek + report what must be captured: per region a signature and a pixel box */
const SPLIT=1345,PAD=64;
function box(els,y0,y1){let a=1e9,b=1e9,c=-1e9,d=-1e9;for(const e of els){const q=e.getBoundingClientRect();if(!q.width&&!q.height)continue;a=Math.min(a,q.left);b=Math.min(b,q.top);c=Math.max(c,q.right);d=Math.max(d,q.bottom)}
  a=Math.floor(clamp(a-PAD,0,1080));c=Math.ceil(clamp(c+PAD,0,1080));b=Math.floor(clamp(b-PAD,y0,y1));d=Math.ceil(clamp(d+PAD,y0,y1));return c>a&&d>b?[a,b,c-a,d-b]:null}
function seek(t){tl.seek(t,true);frameLabels(t);frameMeter(t);
  const on=id=>[...$(id).children].filter(e=>e.tagName=="DIV"&&e.style.display=="block"),H=on("#hud"),P=on("#cap"),F=on("#fx"),g=$$("#lead>g").filter(e=>e.style.display!="none"),
    leaf=H.flatMap(e=>e.classList.contains("h")?$$(".ln",e):e.firstElementChild&&e.firstElementChild.tagName=="svg"?[$("svg",e)]:[e]),fx=F.map(e=>e.outerHTML).join("");
  return[{sig:H.map(e=>e.outerHTML).join("")+g.map(e=>e.outerHTML).join("")+fx,box:box([...leaf,...g.flatMap(e=>[...e.children]),...F],0,SPLIT)},
         {sig:P.map(e=>e.outerHTML).join("")+fx,box:box([...P.map(e=>$(".in",e)),...F],SPLIT,1920)}]}
window.MO={init,seek,accents:()=>ACC};
