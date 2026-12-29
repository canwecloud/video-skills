import json,sys,subprocess,base64,re
text=open("cart.txt").read().strip()
model=sys.argv[1]; voice=sys.argv[2]
body={"model_id":model,"transcript":text,"voice":{"mode":"id","id":voice},"language":"en",
      "output_format":{"container":"raw","encoding":"pcm_s16le","sample_rate":44100},"add_timestamps":True}
json.dump(body,open("cart_body.json","w"))
r=subprocess.run(["curl","-sS","-N","--max-time","120","-X","POST","https://api.cartesia.ai/tts/sse","-H","X-API-Key: proxy-injected","-H","Cartesia-Version: 2025-04-16","-H","Content-Type: application/json","-d","@cart_body.json"],capture_output=True)
out=r.stdout.decode("utf-8","replace"); pcm=b""; words=[]
for line in out.splitlines():
    if not line.startswith("data:"): continue
    try: d=json.loads(line[5:].strip())
    except Exception: continue
    if d.get("type")=="chunk" and d.get("data"): pcm+=base64.b64decode(d["data"])
    elif d.get("type")=="timestamps":
        w=d["word_timestamps"]; words+=list(zip(w["words"],w["start"],w["end"]))
    elif d.get("type")=="error" or d.get("error"): print("ERR",str(d)[:300])
if not pcm: print("NO AUDIO",out[:500]); sys.exit(1)
open("cart.pcm","wb").write(pcm); json.dump(words,open("cart_words.json","w"))
print(len(pcm)/2/44100,"s",len(words),"words"); print(" ".join(f"{w}@{s:.2f}" for w,s,e in words))
