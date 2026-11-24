// ж drujba — verificador da prova Ryū (arena Criação). Genérico: não depende de como o modelo escreveu o dragão.
// Uso: node verificar.mjs <original.html> <candidato.html> <pasta-saida>
// Notas (0–100): abre sem erro 20 · mundo intacto 20 · dragão visível 20 · em movimento 15 · inteiro no quadro 10 ·
// só cores da paleta 10 · teto de 32 mil voxels 5. Beleza = júri humano, à parte.
import { chromium } from 'playwright';
import fs from 'node:fs';
import path from 'node:path';

const [orig, cand, out] = process.argv.slice(2);
fs.mkdirSync(out, { recursive: true });
const R = { itens: {}, notas: {}, obs: [] };

// ---------- parte estática (sem navegador) ----------
function mundo(src) {
  const a = src.indexOf('/*__WG_START__*/'), b = src.indexOf('/*__WG_END__*/');
  if (a < 0 || b < 0) throw new Error('marcadores __WG_START__/__WG_END__ sumiram');
  const W = new Function('"use strict";' + src.slice(a, b) + '; return buildWorld();')();
  return W;
}
function assinatura(W) {   // o mundo estático: grupos por cor, com os dados dos voxels
  return JSON.stringify((W.groups || []).map(g => [g.hex, g.n, Array.from(g.data || []).slice(0, g.n * 5)]));
}
const so = fs.readFileSync(orig, 'utf8'), sc = fs.readFileSync(cand, 'utf8');
let Wo = mundo(so);
try {
  const Wc = mundo(sc);
  R.itens.mundo_intacto = assinatura(Wo) === assinatura(Wc);
  if (!R.itens.mundo_intacto) R.obs.push('o mundo estático mudou (voxels ou cores do buildWorld)');
} catch (e) { R.itens.mundo_intacto = false; R.obs.push('buildWorld falhou no candidato: ' + e.message); }

const cores = s => new Set((s.match(/#[0-9a-fA-F]{6}\b|0x[0-9a-fA-F]{6}\b/g) || []).map(x => x.toLowerCase().replace('0x', '#')));
const novas = [...cores(sc)].filter(c => !cores(so).has(c));
R.itens.paleta = novas.length === 0;
if (novas.length) R.obs.push('cores fora da paleta: ' + novas.slice(0, 8).join(' '));

// ---------- parte no navegador (tempo congelado, mesma câmera) ----------
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
async function render(f, rot) {
  const p = await b.newPage({ viewport: { width: 1280, height: 800 } });
  const erros = [];
  p.on('pageerror', e => erros.push('pageerror: ' + e.message));
  p.on('console', m => { if (m.type() === 'error') erros.push('console: ' + m.text()); });
  await p.addInitScript(() => {   // tempo simulado: 1/60 s por quadro, igual no original e no candidato
    window.__T = 0; window.__STOP = 0;
    const raf = window.requestAnimationFrame.bind(window);
    window.requestAnimationFrame = cb => raf(() => { if (window.__T < window.__STOP) window.__T += 1000 / 60; cb(window.__T); });
    performance.now = () => window.__T; Date.now = () => 1795999200000 + window.__T;
    let s = 12345; Math.random = () => { s = (Math.imul(s, 1103515245) + 12345) >>> 0; return s / 4294967296; };
  });
  await p.goto('file://' + path.resolve(f));
  await p.waitForFunction(() => document.getElementById('vc') && document.getElementById('vc').textContent !== '0', null, { timeout: 60000 }).catch(() => {});
  const vc = await p.$eval('#vc', e => e.textContent).catch(() => '');
  await p.addStyleTag({ content: '.ui,#hud,#hint,#loading,#warn{visibility:hidden!important}' });
  const shots = [];
  for (const t of [3000, 4500]) {
    await p.evaluate(t => { window.__STOP = t; }, t);
    await p.waitForFunction(t => window.__T >= t - 1, t, { timeout: 120000, polling: 100 });
    await p.waitForTimeout(400);
    const buf = await p.screenshot({ timeout: 60000 });
    fs.writeFileSync(path.join(out, `${rot}-${t}.png`), buf);
    shots.push(buf.toString('base64'));
  }
  await p.close();
  return { erros, vc: parseInt((vc || '').replace(/[^0-9]/g, '') || '0'), shots };
}
const O = await render(orig, 'original'), C = await render(cand, 'candidato');
R.itens.abre_sem_erro = C.erros.length === 0;
if (C.erros.length) R.obs.push(...C.erros.slice(0, 5));
R.voxels = { original: O.vc, candidato: C.vc, dragao: C.vc - O.vc };
R.itens.teto_32k = C.vc > 0 && C.vc <= 32000;

// diferença por pixel, calculada num canvas (sem dependência de PNG no Node)
const p = await b.newPage();
const D = await p.evaluate(async ({ o, c }) => {
  const load = s => new Promise(r => { const i = new Image(); i.onload = () => r(i); i.src = 'data:image/png;base64,' + s; });
  const px = async s => { const i = await load(s); const cv = new OffscreenCanvas(i.width, i.height); const x = cv.getContext('2d'); x.drawImage(i, 0, 0); return x.getImageData(0, 0, i.width, i.height); };
  const res = [];
  for (let k = 0; k < o.length; k++) {
    const A = await px(o[k]), B = await px(c[k]); const W = A.width, H = A.height;
    let n = 0, x0 = W, y0 = H, x1 = -1, y1 = -1, sx = 0, sy = 0; const mask = new Uint8Array(W * H);
    for (let i = 0; i < W * H; i++) {
      const d = Math.max(Math.abs(A.data[i * 4] - B.data[i * 4]), Math.abs(A.data[i * 4 + 1] - B.data[i * 4 + 1]), Math.abs(A.data[i * 4 + 2] - B.data[i * 4 + 2]));
      if (d > 30) { mask[i] = 1; n++; const x = i % W, y = (i / W) | 0; sx += x; sy += y; if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (y > y1) y1 = y; }
    }
    res.push({ n, bbox: [x0, y0, x1, y1], cx: n ? sx / n : 0, cy: n ? sy / n : 0, W, H, mask: Array.from(mask) });
  }
  let xor = 0, uni = 0; for (let i = 0; i < res[0].mask.length; i++) { const a = res[0].mask[i], b2 = res[1].mask[i]; if (a || b2) uni++; if (a !== b2) xor++; }
  return { f: res.map(r => ({ n: r.n, bbox: r.bbox, cx: Math.round(r.cx), cy: Math.round(r.cy), W: r.W, H: r.H })), xor, uni };
}, { o: O.shots, c: C.shots });
await b.close();
R.diff = D.f; R.diff_movimento = { xor: D.xor, uniao: D.uni };
R.itens.dragao_visivel = D.f.every(f => f.n >= 1500);
R.itens.em_movimento = R.itens.dragao_visivel && D.xor >= 0.2 * D.uni;
R.itens.inteiro_no_quadro = R.itens.dragao_visivel && D.f.every(f => f.bbox[0] > 2 && f.bbox[1] > 2 && f.bbox[2] < f.W - 3 && f.bbox[3] < f.H - 3);

const PESO = { abre_sem_erro: 20, mundo_intacto: 20, dragao_visivel: 20, em_movimento: 15, inteiro_no_quadro: 10, paleta: 10, teto_32k: 5 };
for (const [k, w] of Object.entries(PESO)) R.notas[k] = R.itens[k] ? w : 0;
R.nota = Object.values(R.notas).reduce((a, b2) => a + b2, 0);
fs.writeFileSync(path.join(out, 'verificacao.json'), JSON.stringify(R, null, 1));
console.log(JSON.stringify({ nota: R.nota, itens: R.itens, voxels: R.voxels, obs: R.obs }, null, 1));
