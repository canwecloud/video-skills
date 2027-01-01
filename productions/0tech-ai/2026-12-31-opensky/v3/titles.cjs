// node titles.cjs : our own cards in Roboto -> tex/
const { chromium } = require('playwright'), path = require('path')
;(async () => { const b = await chromium.launch(), p = await b.newPage({ viewport: { width: 1400, height: 900 }, deviceScaleFactor: 3 }); await p.goto('file://' + path.join(__dirname, 'pages/titles.html')); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(500)
  for (const n of ['b1', 'b2', 'b3', 'r1', 'r2', 'tag', 'name', 'oswin', 'osmac', 'oslin']) await p.locator('#' + n).screenshot({ path: path.join(__dirname, `tex/${n}.png`), omitBackground: true }); 
  // the Downloads window and the phone pages of ../dan, same layout, Roboto
  const fs = require('fs'), u = f => 'file://' + path.join(__dirname, f), h = fs.readFileSync(path.join(__dirname, '../dan/pages/cards.html'), 'utf8').replace('FONT', u('fonts/Roboto.ttf')).replace('ICON', u('../dan/tex/icon.png')), t = path.join(__dirname, 'pages/.cards.html'); fs.writeFileSync(t, h)
  for (const [n, k] of [['win', 3], ['p1', 1], ['p2', 1], ['p3', 1]]) { const q = await b.newPage({ viewport: { width: 1400, height: 900 }, deviceScaleFactor: k }); await q.goto('file://' + t); await q.evaluate(() => document.fonts.ready); await q.waitForTimeout(400); await q.locator('#' + n).screenshot({ path: path.join(__dirname, `tex/${n}.png`), omitBackground: true }); await q.close() }
  fs.unlinkSync(t); await b.close() })()
