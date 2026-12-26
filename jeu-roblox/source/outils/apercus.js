// node apercus.js <map.json> <dossier de sortie> <vues.json> [dpr]
// Aperçu hors Studio : géométrie et couleurs exactes, lumière et tenons approchés.
const http = require('http'), fs = require('fs'), path = require('path');
const { chromium } = require('playwright');
const [, , carte, sortie, vuesF, dpr = '1'] = process.argv;
const modules = process.env.THREE_DIR || path.join(__dirname, 'node_modules');
const types = { '.js': 'text/javascript', '.html': 'text/html', '.json': 'application/json' };
const srv = http.createServer((q, r) => {
  const u = q.url.split('?')[0];
  const f = u === '/' ? path.join(__dirname, 'apercu.html') : u === '/map.json' ? carte : path.join(modules, u.replace('/node_modules/', ''));
  if (!fs.existsSync(f)) { r.writeHead(404); return r.end(); }
  r.writeHead(200, { 'content-type': types[path.extname(f)] || 'text/plain' }); fs.createReadStream(f).pipe(r);
}).listen(0, async () => {
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const p = await b.newPage({ viewport: { width: 1280, height: 720 } });
  p.on('pageerror', e => console.log('ERREUR', e.message)); p.on('console', m => m.type() === 'error' && console.log('console', m.text()));
  await p.goto(`http://localhost:${srv.address().port}/`); await p.waitForFunction('window.pret');
  console.log(await p.evaluate(() => window.charger('/map.json')), 'pièces');
  for (const v of JSON.parse(fs.readFileSync(vuesF))) {
    const t0 = Date.now();
    const url = await p.evaluate(([v, d]) => { (v.joueurs || []).forEach(j => window.joueur(...j)); window.vue(v.w || 1280, v.h || 720, d, v.p, v.t, v.fov, v.ortho); return document.querySelector('canvas').toDataURL('image/jpeg', 0.88); }, [v, +dpr]);
    fs.writeFileSync(path.join(sortie, v.nom + '.jpg'), Buffer.from(url.split(',')[1], 'base64')); console.log(v.nom, Date.now() - t0, 'ms');
  }
  await b.close(); srv.close();
});
