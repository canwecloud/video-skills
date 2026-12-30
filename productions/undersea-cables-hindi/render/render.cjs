// node render.cjs <worker> <nworkers> : renders every frame whose index % nworkers == worker into frames/
const { chromium } = require("playwright"); const fs = require("fs");
(async () => {
  const w = +process.argv[2], n = +process.argv[3]; fs.mkdirSync("frames", { recursive: true });
  const b = await chromium.launch({ args: ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"] });
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 } }); let errs = 0;
  p.on("pageerror", (e) => { errs++; console.log("PAGEERR", e.message); });
  await p.goto("http://127.0.0.1:8123/index.html"); await p.waitForFunction(() => window.READY === true, null, { timeout: 120000 });
  const { fps, dur } = await p.evaluate(() => window.TL); const total = Math.round(dur * fps);
  // contiguous block per worker keeps caption DOM updates cheap
  const a = Math.floor(total * w / n), z = Math.floor(total * (w + 1) / n); const t0 = Date.now();
  for (let i = a; i < z; i++) { await p.evaluate((t) => window.render(t), i / fps); await p.screenshot({ path: `frames/${String(i).padStart(5, "0")}.jpg`, type: "jpeg", quality: 96 }); }
  console.log(`worker ${w}: frames ${a}-${z - 1} of ${total}, ${((Date.now() - t0) / 1000).toFixed(0)} s, errors ${errs}`); await b.close();
})();
