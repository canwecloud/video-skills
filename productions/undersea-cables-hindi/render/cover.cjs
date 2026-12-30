const { chromium } = require("playwright");
(async () => {
  const b = await chromium.launch({ args: ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"] });
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  await p.goto("http://127.0.0.1:8123/index.html"); await p.waitForFunction(() => window.READY === true, null, { timeout: 120000 });
  await p.evaluate(() => { window.render(11.9); for (const s of [".cap", ".capen", ".chip"]) document.querySelectorAll(s).forEach((e) => (e.style.visibility = "hidden"));
    const d = document.createElement("div"); d.style.cssText = "position:absolute;left:50px;width:980px;top:1210px;text-align:center;font:800 92px/1.15 Mukta,Poppins;color:#fff;opacity:1;text-shadow:0 6px 30px #000814,0 0 6px #000814";
    d.innerHTML = 'Internet <span style="color:#ffc83d">समंदर के नीचे</span><br>से आता है!'; document.getElementById("hud").appendChild(d); });
  await p.screenshot({ path: "../cover.jpg", type: "jpeg", quality: 93 }); await b.close();
})();
