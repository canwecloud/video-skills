"""motion.js = building blocks of the undersea-cables text layer + film.js (this reel). Run again after editing film.js."""
import os
D = os.path.dirname(os.path.abspath(__file__)); src = open(D + "/../../undersea-cables-hindi/v2/motion/motion.js", encoding="utf-8").read()
h = src[:src.index("  { /* 1 hook")]; t = src[src.index("/* re-animate a line"):]
i = h.index("const REP="); j = h.index("\n", h.index("const KEY="))
h = h[:i] + '''const REP=[[["उन्नीस","hertz."],"19 Hz"],[["दो","हज़ार","छब्बीस"],"2026"],[["CanWe","dot","space."],"@canwe.space"]];
  const KEY=/अकेला|कोई|सच्ची|Vic|Tandy|पसीना|grey|साया|नहीं|तलवार|काँपने|भूत|पंखा|कान|19|infrasound|गायब|2026|stress|साबित|follow|@canwe|बंद|तो\\?/;''' + h[j:]
h = h.replace("/* Undersea cables:", "/* Haunted lab:")
a = t.index("function frameMeter"); b = t.index("/* seek + report"); t = (t[:a] + t[b:]).replace("frameMeter(t);", "")
t = t.replace("SPLIT=1345", "SPLIT=1412")                      # captions sit lower here, below the objects
h = h.replace("[1,2,3,4,5,6,7,8].forEach(i=>sweep(c[i],i%2?1:-1));", ""); t = t.replace("[1,2,3,4,5,6,7,8].forEach(i=>sweep(c[i],i%2?1:-1));", "")      # hard cuts suit a horror film
open(D + "/motion.js", "w", encoding="utf-8").write(h + open(D + "/film.js", encoding="utf-8").read() + t)
p = D + "/index.html"; s = open(p, encoding="utf-8").read()
if ".v{" not in s: open(p, "w", encoding="utf-8").write(s.replace(".o{color:var(--o)}", ".o{color:var(--o)}.v{color:#D9A5FF}"))
