// node still.cjs out.jpg t1 t2 ...  -> contact sheet inputs: writes still_<t>.jpg into ./stills
const { chromium } = require("playwright"); const fs = require("fs");
(async () => {
  const ts = process.argv.slice(2).map(Number); fs.mkdirSync("stills", { recursive: true });
  const b = await chromium.launch({ args: ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"] });
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  p.on("console", (m) => { if (m.type() === "error") console.log("ERR", m.text()); }); p.on("pageerror", (e) => console.log("PAGEERR", e.message));
  await p.goto("http://127.0.0.1:8123/index.html"); await p.waitForFunction(() => window.READY === true, null, { timeout: 120000 });
  for (const t of ts) { const t0 = Date.now(); await p.evaluate((t) => window.render(t), t); await p.screenshot({ path: `stills/s_${t.toFixed(2)}.jpg`, type: "jpeg", quality: 85 }); console.log(t, Date.now() - t0, "ms"); }
  await b.close();
})();
