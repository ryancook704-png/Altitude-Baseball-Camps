// Builds 1200x630 link-preview cards for /summer pages: images/og/summer-<slug>.png and images/og/summer.png
// Run from repo root: node tools/build-og-cards.js   (then python3 tools/build-interest-pages.py)
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const root = path.resolve(__dirname, '..');
const towns = fs.readFileSync(path.join(root, 'tools/towns.txt'), 'utf8').split('\n').map(s => s.trim()).filter(Boolean);
const RUNNING = new Set(['South Denver']);   // keep in step with build-interest-pages.py
const slug = t => t.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');
const esc = s => s.replace(/&/g, '&amp;').replace(/</g, '&lt;');
const f = p => 'file://' + path.join(root, p);
const css = `@font-face{font-family:Oswald;font-weight:700;src:url(${f('assets/fonts/oswald-latin-700-normal.woff2')})}
@font-face{font-family:Inter;font-weight:400;src:url(${f('assets/fonts/inter-latin-400-normal.woff2')})}
@font-face{font-family:Inter;font-weight:600;src:url(${f('assets/fonts/inter-latin-600-normal.woff2')})}
*{box-sizing:border-box;margin:0}body{width:1200px;height:630px;display:flex;overflow:hidden;font-family:Inter;background:#14263d;color:#fff}
.l{width:500px;flex:none;background:#f7f2e9;display:flex;align-items:center;justify-content:center}
.l img.logo{width:420px;height:420px;object-fit:contain;mix-blend-mode:multiply}
.grid{display:grid;grid-template-columns:repeat(3,130px);gap:14px}.grid img{width:130px;height:130px;object-fit:contain;mix-blend-mode:multiply}
.r{flex:none;width:700px;min-width:0;padding:46px 56px 0 0;display:flex;flex-direction:column}
.lock{height:54px;align-self:flex-start;margin:0 0 34px 56px}
.k{font:700 30px Oswald;letter-spacing:.12em;text-transform:uppercase;color:#e88a62;margin:0 0 12px 56px}
.rib{background:#b94a22;padding:6px 40px 10px 56px;clip-path:polygon(0 0,100% 0,96% 50%,100% 100%,0 100%);margin-bottom:22px;white-space:nowrap}
.rib h1{font:700 92px/1.05 Oswald;text-transform:uppercase;display:inline-block}
p{font-size:28px;line-height:1.3;margin:0 0 30px 56px;color:#e9edf2}
.b{margin-left:56px;align-self:flex-start;background:#fff;color:#b94a22;font:700 44px/1 Oswald;text-transform:uppercase;letter-spacing:.08em;padding:20px 40px;border-radius:6px;display:flex;align-items:center;gap:16px}
.b:after{content:"";width:0;height:0;border-left:20px solid #b94a22;border-top:13px solid transparent;border-bottom:13px solid transparent}`;
const fit = '';
const lock = `<img class="lock" src="${f('images/brand/altitude-lockup-dark.svg')}">`;
function card(t) {
  const run = RUNNING.has(t);
  const k = run ? 'Summer baseball camps in' : 'Summer baseball camp in';
  const h = run ? esc(t) : esc(t) + '?';
  const p = run ? 'Running now. Get an email when summer 2027 registration opens.' : 'Summer 2027 camps are in the works. Get an email if we launch.';
  return `<html><head><style>${css}</style></head><body><div class="l"><img class="logo" src="${f('images/town-logos/' + slug(t) + '.png')}"></div>
<div class="r">${lock}<div class="k">${k}</div><div class="rib"><h1>${h}</h1></div><p>${p}</p><div class="b">Join the list</div></div>${fit}</body></html>`;
}
function picker() {
  const pick = ['castle-rock', 'fort-collins', 'steamboat-springs', 'colorado-springs', 'grand-junction', 'arvada', 'aspen', 'montrose', 'windsor'];
  return `<html><head><style>${css}</style></head><body><div class="l"><div class="grid">${pick.map(s => `<img src="${f('images/town-logos/' + s + '.png')}">`).join('')}</div></div>
<div class="r">${lock}<div class="k">Summer 2027 · Colorado</div><div class="rib"><h1>Camp near you?</h1></div><p>Pick your town and get an email if we launch there.</p><div class="b">Join the list</div></div>${fit}</body></html>`;
}
(async () => {
  const b = await chromium.launch(); const pg = await b.newPage({ viewport: { width: 1200, height: 630 }, deviceScaleFactor: 1 });
  const jobs = towns.map(t => [card(t), `images/og/summer-${slug(t)}.png`]).concat([[picker(), 'images/og/summer.png']]);
  for (const [html, out] of jobs) {
    const tmp = path.join(require('os').tmpdir(), 'og.html'); fs.writeFileSync(tmp, html);
    await pg.goto('file://' + tmp); await pg.evaluate(async () => { await document.fonts.ready; const h = document.querySelector('.rib h1'), w = document.querySelector('.rib'); let s = 92; while (h.offsetWidth > w.clientWidth - 96 && s > 40) { s -= 2; h.style.fontSize = s + 'px'; } });
    await pg.screenshot({ path: path.join(root, out), type: 'png' });
  }
  await b.close(); console.log(jobs.length, 'cards');
})();
