// node photo.js dossier : photographie chaque page et signale les textes qui dépassent
const { chromium } = require('playwright'), fs = require('fs'), out = process.argv[2];
(async () => { const b = await chromium.launch(), p = await b.newPage({ viewport: { width: 1920, height: 1080 } });
  for (const f of fs.readdirSync(__dirname).filter(f => f.endsWith('.html'))) { await p.goto('file://' + __dirname + '/' + f); await p.evaluate(() => document.fonts.ready);
    console.log(f, JSON.stringify(await p.evaluate(() => verifier()))); await p.screenshot({ path: out + '/' + f.replace('.html', '.png') }); } await b.close(); })();
