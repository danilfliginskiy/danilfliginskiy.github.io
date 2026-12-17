// Quick headless sanity check: node tools/check.mjs   (needs Chrome/Edge, Node 22+)
import { spawn } from 'node:child_process';
import { existsSync, readdirSync } from 'node:fs';
import { createServer } from 'node:http';
import { readFile } from 'node:fs/promises';
import { extname, join, normalize } from 'node:path';
import { tmpdir } from 'node:os';

const root = process.cwd();
const chrome = ['C:/Program Files/Google/Chrome/Application/chrome.exe', 'C:/Program Files (x86)/Google/Chrome/Application/chrome.exe', 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe', 'C:/Program Files/Microsoft/Edge/Application/msedge.exe'].find(existsSync);
if (!chrome) throw new Error('no chrome');
const types = { '.html': 'text/html;charset=utf-8', '.css': 'text/css', '.js': 'text/javascript', '.jpg': 'image/jpeg', '.woff2': 'font/woff2' };
const srv = createServer(async (q, s) => {
  try { const p = normalize(decodeURIComponent(q.url.split('?')[0])); const b = await readFile(join(root, p.endsWith('/') ? p + 'index.html' : p)); s.writeHead(200, { 'content-type': types[extname(p)] || 'application/octet-stream' }); s.end(b); }
  catch { s.writeHead(404); s.end(); }
}).listen(0);
const port = srv.address().port;
const pages = (process.argv[2]||'').split(',').filter(Boolean).length ? process.argv[2].split(',') : ['index.html', 'rooms.html', 'about.html', 'gallery.html', 'contacts.html', ...readdirSync('rooms').map(f => 'rooms/' + f)];
const dbg = 9300 + Math.floor(Math.random() * 500);
const proc = spawn(chrome, ['--headless=new', `--remote-debugging-port=${dbg}`, `--user-data-dir=${join(tmpdir(), 'budjak-chk')}`, '--no-first-run', '--disable-gpu', 'about:blank'], { stdio: 'ignore' });
let list; for (let i = 0; i < 50; i++) { try { list = await (await fetch(`http://127.0.0.1:${dbg}/json`)).json(); break; } catch { await new Promise(r => setTimeout(r, 200)); } }
const ws = new WebSocket(list.find(t => t.type === 'page').webSocketDebuggerUrl);
await new Promise(r => ws.onopen = r);
let id = 0; const pend = new Map(); const events = [];
ws.onmessage = e => { const m = JSON.parse(e.data); if (m.id && pend.has(m.id)) { pend.get(m.id)(m.result ?? m); pend.delete(m.id); } else events.push(m); };
const send = (method, params = {}) => new Promise(r => { const i = ++id; pend.set(i, r); ws.send(JSON.stringify({ id: i, method, params })); });
await send('Runtime.enable'); await send('Page.enable');
const expr = `(async()=>{
  await new Promise(r=>setTimeout(r,1200));
  document.querySelectorAll('img[loading=lazy]').forEach(i=>i.loading='eager');
  await new Promise(r=>setTimeout(r,1500));
  const W=document.documentElement.clientWidth;
  const bad=[...document.images].filter(i=>!i.complete||!i.naturalWidth).map(i=>i.src.split('/').slice(-2).join('/'));
  const over=[...document.querySelectorAll('body *')].filter(e=>{const r=e.getBoundingClientRect();return r.width>0&&(r.right>W+1)&&getComputedStyle(e).position!=='fixed'&&!e.closest('.nav')&&!e.closest('.hero__img')&&!e.closest('.clip')&&!e.closest('.marq')&&!e.closest('.rev')&&!e.closest('[class*=img]')&&!e.closest('.wall')&&!e.closest('.lb')}).slice(0,5).map(e=>e.tagName+'.'+e.className);
  const noalt=[...document.images].filter(i=>!i.hasAttribute('alt')).length;
  return JSON.stringify({sw:document.documentElement.scrollWidth,W,bad,over,noalt,h1:document.querySelectorAll('h1').length,fonts:[...document.fonts].filter(f=>f.status==='loaded').map(f=>f.family+f.weight).slice(0,4)});
})()`;
for (const w of [1440, 390]) {
  await send('Emulation.setDeviceMetricsOverride', { width: w, height: 900, deviceScaleFactor: 1, mobile: w < 500 });
  for (const p of pages) {
    events.length = 0;
    await send('Page.navigate', { url: `http://127.0.0.1:${port}/${p}` });
    await new Promise(r => setTimeout(r, 800));
    const r = await send('Runtime.evaluate', { expression: expr, awaitPromise: true, returnByValue: true });
    const v = JSON.parse(r.result.value);
    const errs = events.filter(e => e.method === 'Runtime.exceptionThrown').map(e => e.params.exceptionDetails.text);
    const flag = (v.sw > v.W + 1 || v.bad.length || v.over.length || v.noalt || v.h1 !== 1 || errs.length) ? 'PROBLEM' : 'ok';
    console.log(w, flag, p, flag === 'ok' ? '' : JSON.stringify({ ...v, errs }));
  }
}
ws.close(); proc.kill(); srv.close(); process.exit(0);
