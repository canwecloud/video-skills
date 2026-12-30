// node motion/render.cjs [frames] [--png dir] [--out file.mov] [--pages 2] [--anchors dir] [--afps 30] [--accents]
//   frames: "0-120", "0,60,300" or omitted = whole film. Default output: motion/overlay.mov (qtrle, argb = lossless with alpha, 60 fps).
const {chromium}=require("playwright"),fs=require("fs"),path=require("path"),zlib=require("zlib"),{spawn,execFileSync}=require("child_process");
const A=process.argv.slice(2),opt=(k,d)=>{const i=A.indexOf(k);if(i<0)return d;const v=A[i+1];A.splice(i,2);return v},flag=k=>{const i=A.indexOf(k);if(i>=0)A.splice(i,1);return i>=0};
const V2=path.join(__dirname,".."),FPS=60,WW=1080,HH=1920;
const pngDir=opt("--png"),out=path.resolve(opt("--out",path.join(__dirname,"overlay.mov"))),PAGES=Math.min(2,+opt("--pages",2)),aDir=opt("--anchors",path.join(V2,"frames")),afps=+opt("--afps",30),onlyAcc=flag("--accents");
const TL=JSON.parse(fs.readFileSync(path.join(V2,"timeline.json"))),N=Math.ceil(TL.dur*FPS-1e-6);
const an={};if(fs.existsSync(aDir))for(const f of fs.readdirSync(aDir).filter(f=>f.endsWith(".json")))try{for(const[i,o]of Object.entries(JSON.parse(fs.readFileSync(path.join(aDir,f)))))for(const[k,p]of Object.entries(o))if(p&&p[2]>0)(an[k]??={})[i]=p}catch(e){console.error("anchors: skipped",f,e.message)}
for(const k of["mumbai","cable","hose","pe","cu","st","fb","rep"])if(!an[k])console.warn("anchors: no data for",k,"(label shown without leader, or hidden)");
const list=(A[0]||`0-${N-1}`).split(",").flatMap(s=>{const[a,b]=s.split("-").map(Number);return b==null?[a]:[...Array(b-a+1).keys()].map(i=>a+i)}).filter(i=>i>=0&&i<N);

function unpng(b){let p=8,w,h,ct,I=[];while(p<b.length){const n=b.readUInt32BE(p),t=b.toString("latin1",p+4,p+8);if(t=="IHDR"){w=b.readUInt32BE(p+8);h=b.readUInt32BE(p+12);ct=b[p+17]}else if(t=="IDAT")I.push(b.subarray(p+8,p+8+n));p+=12+n}
  const r=zlib.inflateSync(I.length==1?I[0]:Buffer.concat(I)),B=ct==6?4:3,S=w*B,o=Buffer.allocUnsafe(S*h);
  for(let y=0,q=0;y<h;y++){const f=r[q++],d=y*S,u=d-S;if(f==0)r.copy(o,d,q,q+S);else if(f==1){for(let i=0;i<S;i++)o[d+i]=r[q+i]+(i<B?0:o[d+i-B])}else if(f==2){for(let i=0;i<S;i++)o[d+i]=r[q+i]+(y?o[u+i]:0)}
    else if(f==3){for(let i=0;i<S;i++)o[d+i]=r[q+i]+(((i<B?0:o[d+i-B])+(y?o[u+i]:0))>>1)}else{for(let i=0;i<S;i++){const a=i<B?0:o[d+i-B],c=y?o[u+i]:0,e=i<B||!y?0:o[u+i-B],z=a+c-e,pa=Math.abs(z-a),pb=Math.abs(z-c),pc=Math.abs(z-e);o[d+i]=r[q+i]+(pa<=pb&&pa<=pc?a:pb<=pc?c:e)}}q+=S}
  return{w,h,B,o}}

async function worker(id,L,file){
  const br=await chromium.launch(),p=await br.newPage({viewport:{width:WW,height:HH},deviceScaleFactor:1});let bad;p.on("pageerror",e=>{bad=e;console.error("page:",String(e))});
  await p.goto("file://"+__dirname+"/index.html");await p.evaluate(()=>Promise.all([...document.fonts].map(f=>f.load())));await p.evaluate(([t,a,f])=>MO.init(t,a,f),[TL,an,afps]);if(bad)throw bad;
  if(id==0){const acc=await p.evaluate(()=>MO.accents());fs.writeFileSync(path.join(__dirname,"accents.json"),"[\n"+acc.map(a=>"  "+JSON.stringify(a)).join(",\n")+"\n]\n");if(onlyAcc){await br.close();return{}}}
  const cdp=await p.context().newCDPSession(p);await cdp.send("Emulation.setDefaultBackgroundColorOverride",{color:{r:0,g:0,b:0,a:0}});
  let ff,done;if(!pngDir){ff=spawn("ffmpeg",["-y","-v","error","-f","rawvideo","-pix_fmt","rgba","-s",`${WW}x${HH}`,"-r",""+FPS,"-i","-","-c:v","qtrle","-pix_fmt","argb","-g","120",file],{stdio:["pipe","inherit","inherit"]});done=new Promise((r,j)=>ff.on("close",c=>c?j(Error("ffmpeg "+c)):r()))}
  let buf=Buffer.alloc(WW*HH*4);const last=[{},{}],st={shots:0,same:0,n:0};
  for(const f of L){const R=await p.evaluate(t=>MO.seek(t),f/FPS);if(bad)throw bad;let ch=false;
    for(let k=0;k<2;k++){const r=R[k],l=last[k];if(r.sig===l.sig)continue;ch||(ch=true,buf=Buffer.from(buf)); // new buffer: the previous one may still be queued in the pipe
      if(l.box)for(let y=l.box[1];y<l.box[1]+l.box[3];y++)buf.fill(0,(y*WW+l.box[0])*4,(y*WW+l.box[0]+l.box[2])*4);
      if(r.box){const[x,y,w,h]=r.box,s=await cdp.send("Page.captureScreenshot",{format:"png",optimizeForSpeed:true,captureBeyondViewport:false,clip:{x,y,width:w,height:h,scale:1}});st.shots++;
        const g=unpng(Buffer.from(s.data,"base64"));for(let j=0;j<g.h;j++){const d=((y+j)*WW+x)*4;if(g.B==4)g.o.copy(buf,d,j*g.w*4,(j+1)*g.w*4);else for(let i=0;i<g.w;i++){buf[d+i*4]=g.o[(j*g.w+i)*3];buf[d+i*4+1]=g.o[(j*g.w+i)*3+1];buf[d+i*4+2]=g.o[(j*g.w+i)*3+2];buf[d+i*4+3]=255}}}
      last[k]=r}
    if(!ch)st.same++;st.n++;
    if(ff){if(!ff.stdin.write(buf))await new Promise(r=>ff.stdin.once("drain",r))}
    else execFileSync("ffmpeg",["-y","-v","error","-f","rawvideo","-pix_fmt","rgba","-s",`${WW}x${HH}`,"-i","-","-frames:v","1",path.join(pngDir,String(f).padStart(5,"0")+".png")],{input:buf});
    if(st.n%300==0)console.log(`page ${id}: ${st.n}/${L.length}`)}
  if(ff){ff.stdin.end();await done}await br.close();return st}

(async()=>{const t0=Date.now();if(onlyAcc){await worker(0,[]);return}if(pngDir)fs.mkdirSync(pngDir,{recursive:true});
  const K=list.length<60?1:PAGES,n=Math.ceil(list.length/K),parts=[...Array(K).keys()].map(k=>K==1?out:out.replace(/\.mov$/,`.part${k}.mov`));
  const S=await Promise.all(parts.map((f,k)=>worker(k,list.slice(k*n,(k+1)*n),f)));
  if(!pngDir&&K>1){const l=out+".txt";fs.writeFileSync(l,parts.map(f=>`file '${f}'`).join("\n"));execFileSync("ffmpeg",["-y","-v","error","-f","concat","-safe","0","-i",l,"-c","copy",out]);[l,...parts].forEach(f=>fs.unlinkSync(f))}
  const ms=Date.now()-t0,s=k=>S.reduce((a,b)=>a+b[k],0);console.log(`${pngDir||out}: ${list.length} frames, ${s("same")} identical, ${s("shots")} captures, ${(ms/1000).toFixed(1)} s, ${(ms/list.length).toFixed(1)} ms/frame`)})().catch(e=>{console.error(e);process.exit(1)});
