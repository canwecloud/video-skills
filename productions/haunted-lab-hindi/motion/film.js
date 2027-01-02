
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
