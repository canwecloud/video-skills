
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
