// ==UserScript==
// @name         Bare Altyazı
// @namespace    bare-altyazi
// @version      0.1
// @description  Videolarda altyazı: sitenin sunduğunu seç ya da dosya yükle; boyut, konum, zaman ayarı
// @match        *://*/*
// @grant        none
// ==/UserScript==
(() => {
  'use strict';
  const cfg = Object.assign({ size: 18, bottom: 8, shift: 0, on: true },
    JSON.parse(localStorage.getItem('bareSub') || '{}'));
  const save = () => { try { localStorage.setItem('bareSub', JSON.stringify(cfg)); } catch {} };
  let cues = [], video = null, btn, panel, line;

  const secs = t => t.trim().split(/\s+/)[0].replace(',', '.').split(':').reduce((a, v) => a * 60 + +v, 0);
  const parse = text => text.replace(/\r/g, '').split(/\n\n+/).map(block => {
    const rows = block.split('\n');
    const i = rows.findIndex(r => r.includes('-->'));
    if (i < 0) return null;
    const [a, b] = rows[i].split('-->');
    return { a: secs(a), b: secs(b), text: rows.slice(i + 1).join('\n').replace(/<[^>]+>|\{[^}]+\}/g, '') };
  }).filter(Boolean);

  // Turkish subtitle files are often windows-1254 rather than UTF-8.
  const decode = buf => {
    try { return new TextDecoder('utf-8', { fatal: true }).decode(buf); }
    catch { return new TextDecoder('windows-1254').decode(buf); }
  };

  const sources = () => {
    const list = [];
    video.querySelectorAll('track[src]').forEach(t => list.push([t.label || t.srclang || t.src, t.src]));
    performance.getEntriesByType('resource').forEach(e => {
      if (/\.(vtt|srt)(\?|$)/i.test(e.name) && !list.some(s => s[1] === e.name)) {
        list.push([decodeURIComponent(e.name.split('?')[0].split('/').pop()), e.name]);
      }
    });
    return list;
  };

  const el = (tag, css, text) => {
    const n = document.createElement(tag);
    n.style.cssText = css || '';
    if (text) n.textContent = text;
    return n;
  };
  const button = (text, fn) => {
    const b = el('button', 'background:#000;color:#eee;border:1px solid #444;border-radius:8px;padding:8px 12px;margin:3px;font:14px sans-serif', text);
    b.onclick = e => { e.stopPropagation(); fn(); };
    return b;
  };

  const note = msg => { line.textContent = msg; line.hidden = false; setTimeout(draw, 2500); };

  async function load(url) {
    try {
      const res = await fetch(url);
      if (!res.ok) throw 0;
      cues = parse(decode(await res.arrayBuffer()));
      note(cues.length + ' satır yüklendi');
    } catch { note('Bu altyazı indirilemedi, dosyadan yükle'); }
  }

  function menu() {
    if (panel) { panel.remove(); panel = null; return; }
    panel = el('div', 'position:fixed;z-index:2147483647;left:8px;right:8px;top:48px;max-height:60vh;overflow:auto;background:#000;border:1px solid #444;border-radius:12px;padding:8px;color:#eee;font:14px sans-serif');
    sources().forEach(([name, url]) => panel.append(button(name, () => load(url))));
    const file = el('input', 'display:block;margin:8px 3px;color:#eee');
    file.type = 'file';
    file.accept = '.srt,.vtt';
    file.onchange = async () => { cues = parse(decode(await file.files[0].arrayBuffer())); note(cues.length + ' satır yüklendi'); };
    panel.append(file,
      button('Yazı −', () => { cfg.size = Math.max(10, cfg.size - 2); save(); }),
      button('Yazı +', () => { cfg.size = Math.min(48, cfg.size + 2); save(); }),
      button('Aşağı', () => { cfg.bottom = Math.max(0, cfg.bottom - 4); save(); }),
      button('Yukarı', () => { cfg.bottom = Math.min(80, cfg.bottom + 4); save(); }),
      button('−0,5 sn', () => { cfg.shift -= 0.5; note('Kayma ' + cfg.shift + ' sn'); save(); }),
      button('+0,5 sn', () => { cfg.shift += 0.5; note('Kayma ' + cfg.shift + ' sn'); save(); }),
      button('Aç/Kapat', () => { cfg.on = !cfg.on; save(); }),
      button('Kapat ✕', menu));
    host().append(panel);
  }

  const host = () => document.fullscreenElement && document.fullscreenElement !== video
    ? document.fullscreenElement : document.documentElement;

  function draw() {
    if (!video || !line) return;
    const r = video.getBoundingClientRect();
    const t = video.currentTime - cfg.shift;
    const cue = cfg.on && cues.find(c => t >= c.a && t <= c.b);
    line.hidden = !cue;
    if (!cue) return;
    line.textContent = cue.text;
    Object.assign(line.style, {
      left: r.left + 'px', width: r.width + 'px', fontSize: cfg.size + 'px',
      bottom: (innerHeight - r.bottom + r.height * cfg.bottom / 100) + 'px',
    });
  }

  setInterval(() => {
    const found = [...document.querySelectorAll('video')].find(v => v.getBoundingClientRect().width > 150);
    if (!found) { if (btn) btn.hidden = true; return; }
    video = found;
    if (!btn) {
      btn = button('CC', menu);
      btn.style.cssText += ';position:fixed;z-index:2147483647;right:8px;top:8px;opacity:.7';
      line = el('div', 'position:fixed;z-index:2147483646;text-align:center;color:#fff;white-space:pre-line;pointer-events:none;font-family:sans-serif;text-shadow:0 0 3px #000,0 0 3px #000,1px 1px 2px #000');
    }
    btn.hidden = false;
    if (btn.parentNode !== host()) host().append(btn, line);
    draw();
  }, 250);
})();
